"""The `classify` command: arguments, checks at the start, and composition."""

import argparse
import os
import signal
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import date, datetime, timezone
from pathlib import Path

from classifier import __version__
from classifier.adapters.claude_cli_answerer import ClaudeCliAnswerer, start_claude
from classifier.adapters.config_resolver import OF_LANGFUSE, langfuse_connection
from classifier.adapters.files import create_file, refuse_folder, write_files
from classifier.adapters.finished_run import (
    FinishedRun,
    every_description,
    read_run,
    used_frameworks,
)
from classifier.adapters.framework_files import load_frameworks, shipped_ids
from classifier.adapters.gold_file import read_gold
from classifier.adapters.langfuse_upload import MAY_HAVE_ARRIVED, UploadFailedError, upload_run
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.plain_text import one_line, say, shell_word, show
from classifier.adapters.recorded_answerer import RecordedAnswerer, RecordedTreeAnswerer
from classifier.adapters.report import report_texts, tree_report_texts, with_descriptions
from classifier.adapters.run_record import RUN_NAME, RunRecord, default_folder, refuse_taken
from classifier.adapters.scores_report import SCORES_NAME, comparison_text, scores_text
from classifier.adapters.scripted_answerer import (
    SCRIPTED_ANSWERERS,
    ScriptedAnswerer,
    ScriptedTreeAnswerer,
)
from classifier.adapters.settings_file import (
    CALIBRATED_FROM,
    DESCRIBE,
    RESCORE_NAMES,
    RUN_NAMES,
    SECOND_LOOK_NAMES,
    checked_settings,
    read_settings,
)
from classifier.adapters.unfinished_run import read_unfinished
from classifier.adapters.worksheet_file import worksheet_text
from classifier.domain.framework import Framework
from classifier.domain.results import ResultLine
from classifier.domain.settings import (
    CLAUDE,
    DEFAULT_JOBS,
    DEFAULT_MODEL,
    DEFAULT_SECOND_MODEL,
    PROMPTS,
    QUESTION,
    SCALES,
    SCRIPTED,
    TREE,
    WALK,
    ClassInfo,
    FrameworkInfo,
    ModelInfo,
    RunInfo,
    TreeSettings,
    WalkSettings,
)
from classifier.domain.types import (
    AnswererDownError,
    BudgetExhaustedError,
    ClassContext,
    ClassifierError,
    FatalAnswererError,
)
from classifier.services.calls import Budget, EndRequestedError, Pool
from classifier.services.compare import compare
from classifier.services.constraints import check_constraints
from classifier.services.count import CallCount, count_run
from classifier.services.describe import describe_classes, described, undescribed
from classifier.services.gold import GoldError, GoldSet, Scores, judge, score
from classifier.services.replay import replay
from classifier.services.run import (
    BudgetedAnswerer,
    BudgetedTreeAnswerer,
    ask_walks,
    result_lines,
    select,
)
from classifier.services.second_look import final_results, weak_pairs
from classifier.services.tree_run import ask_pairs, ask_trees
from classifier.services.worksheet import draw

DEFAULT_NAME = "run"
DEFAULT_MAX_CALLS = 2000
DEFAULT_SIZE = 30
REFUSED = 2
# Of what ended early and can be given again; the cap is one the user has set, so no failure.
EXIT_CODES = {
    BudgetExhaustedError: 0,
    AnswererDownError: 3,
    UploadFailedError: 3,
    EndRequestedError: 130,
}
UPLOAD_DESCRIPTION = f"""\
Send a finished run, scored against a gold file, to the Langfuse server named in LANGFUSE_BASE_URL,
and only there. No other command sends results anywhere, and this one starts at once.
Sent, for each gold entry of a framework that the run used: the class names, the framework and the
tag, your labels, the result of the tool and its band, whether asking failed, the state of the
second look, and right or wrong, or for a "none fits" label whether the tool showed doubt; also the
name and version of the model as the gold file gives them, the name of the run folder, the start of
the run, and whether its bands are calibrated.
Not sent: definitions, slots, parents, reasons, descriptions, paths, and the names of the persons
who labelled or checked.
Needs these variables in the environment: {", ".join(OF_LANGFUSE)}.
"""
SCRIPT = Path(__file__).resolve().parents[2] / "classify.py"
TREE_OPTIONS = ("scale", "runs", "seed", DESCRIBE, *SECOND_LOOK_NAMES)
SETTINGS = {"tree": TreeSettings, "question": TreeSettings, "walk": WalkSettings}
# The arguments of `run` that may stand beside --resume, and those not named as they are kept.
BESIDE_RESUME = ("resume", "max_calls", "yes", "handler", "wrong_usage")
OPTION_NAMES = {
    "model": "the model's files",
    "model_name": "--model",
    "classes": "--class",
    "second_look": "--no-second-look",
    "second_look_model": "--second-look-model",
}


class OutputError(ClassifierError):
    """The place given with --out cannot take the output."""


class OptionError(ClassifierError):
    """An option is given that the mode makes no use of."""


class StoppedError(ClassifierError):
    """The run ended before its last call."""

    def __init__(self, message: str, code: int, resume: str = "") -> None:
        super().__init__(message)
        self.code = code  # that the command exits with
        self.resume = resume  # the command to go on with, to be shown as it is


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        args.handler(args)
    except (ClassifierError, OSError) as error:
        message = " ".join(one_line(str(error)).split())
        if not isinstance(error, StoppedError):
            say(message)
            return EXIT_CODES.get(type(error), REFUSED)
        say(f"{message}; continue with: {error.resume}" if error.resume else message)
        return error.code
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="classify", description="Classify the classes of a LinkML model under a framework."
    )
    commands = parser.add_subparsers(metavar="command", required=True)
    command = commands.add_parser(
        "run", help="classify a model into a new run folder, or go on with a run"
    )
    # no defaults here, but in `_fill_in`: beside --resume an option is refused when it is given
    add = command.add_argument
    add(
        "model",
        nargs="*",
        type=Path,
        help="a LinkML schema file, or a folder of them; it is only read; needed without --resume",
    )
    add(
        "--resume",
        type=Path,
        metavar="RUN",
        help="go on with the run in this folder, with its own model and settings; only "
        "--max-calls and --yes may stand beside it",
    )
    add(
        "--framework",
        action="append",
        metavar="ID",
        help=f"repeatable; needed without --resume; one of: {', '.join(shipped_ids())}",
    )
    add(
        "--mode",
        choices=list(SETTINGS),
        help="tree: every question in one call, several runs (default); question: the same, in "
        "a call for each question; walk: one question at a time, each chosen by the last answer",
    )
    _add_settings(command)
    add(
        "--answerer",
        choices=[SCRIPTED, CLAUDE],
        help="scripted: the answers come from the file given with --answers (default); "
        "claude: a model is asked through the `claude` command",
    )
    add("--answers", type=Path, metavar="FILE", help="scripted: the YAML file of answers")
    add(
        "--model",
        dest="model_name",
        metavar="NAME",
        help=f"claude: the model, as the command names it (default: {DEFAULT_MODEL})",
    )
    add(
        "--jobs",
        type=_positive,
        metavar="N",
        help=f"the calls at once (default: {DEFAULT_JOBS})",
    )
    add(
        "--yes",
        action="store_true",
        help="claude: start the calls; without it the run is announced only",
    )
    place = command.add_mutually_exclusive_group()
    place.add_argument(
        "--out",
        type=Path,
        metavar="DIR",
        help="the run folder, a new one (default: classification/runs/<date>-<name> by the model)",
    )
    place.add_argument(
        "--name", help=f"the name in the default run folder (default: {DEFAULT_NAME})"
    )
    add(
        "--class",
        dest="classes",
        action="append",
        metavar="NAME",
        help="a class to classify; repeatable; default: all",
    )
    add(
        "--max-calls",
        type=int,
        default=DEFAULT_MAX_CALLS,
        metavar="N",
        help="the cap on the calls of this start: for each class, in the mode tree one per "
        "framework and run, in question one per question and run, in walk one per question; with "
        "claude the descriptions, the second look and the repeats count too (default: %(default)s)",
    )
    command.set_defaults(handler=_run, wrong_usage=command.error)
    _add_worksheet(commands)
    _add_on_finished_runs(commands)
    return parser


def _add_settings(command: argparse.ArgumentParser) -> None:
    """The settings that a walk has not; without a default here, to see which are given."""
    add = command.add_argument
    add(
        "--settings",
        type=Path,
        metavar="FILE",
        help=f"no walk: a YAML file with any of: {', '.join(RUN_NAMES)}; an option wins over it",
    )
    add("--scale", choices=list(SCALES), help="no walk: how many words an answer may use")
    add("--runs", type=_positive, metavar="N", help="no walk: how often each class is asked")
    add("--seed", type=int, metavar="N", help="no walk: the order the questions are asked in")
    add(
        "--describe",
        action="store_const",
        const=True,
        help="claude, no walk: first have the model describe each class, in one call more per "
        "class, and ask every question with that description",
    )
    again = command.add_mutually_exclusive_group()
    again.add_argument(
        "--second-look-model",
        metavar="NAME",
        help="claude, no walk: the model asked again about each weak result "
        f"(default: {DEFAULT_SECOND_MODEL})",
    )
    again.add_argument(
        "--no-second-look",
        dest="second_look",
        action="store_const",
        const=False,
        help="no walk: ask nothing again about a weak result",
    )


def _add_worksheet(commands: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
    command = commands.add_parser("worksheet", help="draw classes at random, to label by hand")
    add = command.add_argument
    add("model", nargs="+", type=Path, help="as for run; it is only read")
    add("--framework", required=True, metavar="ID", help=f"one of: {', '.join(shipped_ids())}")
    add(
        "--size",
        type=_positive,
        default=DEFAULT_SIZE,
        metavar="N",
        help="the number of classes to draw (default: %(default)s)",
    )
    add(
        "--seed",
        type=int,
        default=0,
        metavar="N",
        help="the same seed draws the same classes (default: %(default)s)",
    )
    add("--out", type=Path, required=True, metavar="FILE", help="the sheet, a new Markdown file")
    command.set_defaults(handler=_worksheet)


def _add_on_finished_runs(
    commands: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    command = commands.add_parser("score", help="score a finished run against a gold file")
    add = command.add_argument
    add("run", type=Path, help=f"the run folder; {SCORES_NAME} is written in it")
    add("--gold", type=Path, required=True, metavar="FILE", help="the YAML file of labels")
    command.set_defaults(handler=_score)

    command = commands.add_parser(
        "rescore", help="work out the results of a run again from its recorded answers"
    )
    add = command.add_argument
    add("run", type=Path, help=f"the run folder; its {SCORES_NAME} is removed")
    add(
        "--settings",
        type=Path,
        metavar="FILE",
        help=f"a YAML file with new values, which the run records: {', '.join(RESCORE_NAMES)}",
    )
    command.set_defaults(handler=_rescore)

    command = commands.add_parser("compare", help="put finished runs in one table")
    add = command.add_argument
    add("runs", nargs="+", type=Path, metavar="run", help="a run folder; give two or more")
    add("--gold", type=Path, metavar="FILE", help="adds the figures that need a gold file")
    add("--out", type=Path, required=True, metavar="FILE", help="the table, a new Markdown file")
    command.set_defaults(handler=_compare)

    command = commands.add_parser(
        "upload", help="send a scored run to a Langfuse server", description=UPLOAD_DESCRIPTION
    )
    add = command.add_argument
    add("run", type=Path, help="the run folder; it is only read")
    add("--gold", type=Path, required=True, metavar="FILE", help="the YAML file of labels")
    command.set_defaults(handler=_upload)


def _positive(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError(f"{text} is less than 1")
    return number


def _worksheet(args: argparse.Namespace) -> None:
    [framework] = load_frameworks([args.framework])
    drawn = draw(read_model(args.model).classes, args.size, args.seed)
    _create(args.out, worksheet_text(drawn, framework))


def _score(args: argparse.Namespace) -> None:
    gold = read_gold(args.gold)
    finished = read_run(args.run)
    scores = _against(args.gold, gold, finished)
    text = scores_text(finished.facts.name, scores, gold, calibrated=finished.calibrated)
    write_files(args.run, {SCORES_NAME: text})
    print(args.run / SCORES_NAME)


def _compare(args: argparse.Namespace) -> None:
    gold = read_gold(args.gold) if args.gold else None
    runs = [read_run(folder) for folder in args.runs]
    first = runs[0].facts
    scored = [
        # a gold file fits one set of classes, so a run on another is not scored against it
        (r.facts, _against(args.gold, gold if r.facts.comparable_with(first) else None, r))
        for r in runs
    ]
    calibrated = all(r.calibrated for r in runs)
    _create(args.out, comparison_text(compare(scored), calibrated=calibrated))
    print(args.out)


def _upload(args: argparse.Namespace) -> None:
    connection = langfuse_connection()  # first: without it no file matters
    gold = read_gold(args.gold)
    finished = read_run(args.run)
    try:
        judged = judge(finished.lines, finished.frameworks(), gold)
    except GoldError as error:
        raise GoldError(f"{args.gold}: {error}") from error
    try:
        show(upload_run(connection, gold, finished, judged))
    except KeyboardInterrupt as error:
        code = EXIT_CODES[EndRequestedError]
        raise StoppedError(f"stopped on request; {MAY_HAVE_ARRIVED}", code) from error


def _against(path: Path | None, gold: GoldSet | None, finished: FinishedRun) -> Scores:
    # without a gold set, only the count of lines without a category needs them, for lines of tags
    is_needed = gold or any(line.tags for line in finished.lines)
    frameworks = finished.frameworks() if is_needed else []
    choices = finished.choices(frameworks) if gold else {}
    try:
        return score(finished.lines, choices, frameworks, gold, finished.calls)
    except GoldError as error:
        raise GoldError(f"{path}: {error}") from error


def _create(out: Path, text: str) -> None:
    try:
        create_file(out, text)
    except FileExistsError as error:
        raise OutputError(f"--out {out} exists; it is never overwritten") from error
    except FileNotFoundError as error:
        raise OutputError(f"--out {out}: no such folder: {out.parent}") from error


def _rescore(args: argparse.Namespace) -> None:
    record = RunRecord(args.run)
    with record.locked():
        info = record.read_info()
        frameworks = used_frameworks(args.run, info)
        refuse_folder(args.run / SCORES_NAME)  # it is removed after the results are written
        if isinstance(info.settings, WalkSettings):
            if args.settings:
                raise OptionError("--settings: a run in the mode walk has no setting to change")
            read_run(args.run)  # refuses a stopped run: its record lacks the classes left out
            record.write_results(*_results(record, info, frameworks))
        else:
            _rescore_tree(args, record, info, frameworks)
        _remove_scores(args.run)
    print(args.run)


def _rescore_tree(
    args: argparse.Namespace, record: RunRecord, info: RunInfo, frameworks: Sequence[Framework]
) -> None:
    settings = info.settings
    if args.settings:
        changed = read_settings(args.settings, RESCORE_NAMES)
        recorded = settings.model_dump()
        if changed.keys() - {CALIBRATED_FROM}:  # the gold file set the old values, not these
            recorded[CALIBRATED_FROM] = None
        settings = checked_settings(TreeSettings, args.settings, {**recorded, **changed})
    calls = record.count_answers() if info.calls is None else info.calls
    is_changed = args.settings or info.calls is None
    info = info.model_copy(update={"settings": settings, "calls": calls})
    lines, reports = _results(record, info, frameworks)
    record.write_results(lines, reports, info if is_changed else None)


def _remove_scores(run: Path) -> None:
    """The scores of a run whose results are written again no longer hold."""
    scores = run / SCORES_NAME
    if scores.exists():
        scores.unlink()
        say(f"{one_line(str(scores))} is removed: score the run again")


def _results(
    record: RunRecord, info: RunInfo, frameworks: Sequence[Framework]
) -> tuple[list[ResultLine], dict[str, str]]:
    """The result lines and the reports, worked out from the record alone, for every command."""
    if isinstance(info.settings, WalkSettings):
        runs = replay(record.read_answers(), info.classes, frameworks)
        return result_lines(runs), report_texts(runs, frameworks)
    calls = record.read_tree_answers()
    lines = final_results(calls, info.classes, frameworks, info.settings)
    checks = check_constraints(lines, info.classes, frameworks)
    texts = tree_report_texts(lines, calls, frameworks, info.settings, checks)
    if info.settings.describe:
        texts = with_descriptions(texts, every_description(record, info))
    return lines, texts


@dataclass(frozen=True)
class _Start:
    """One start of a run, new or not, with all read and checked that can be before its calls."""

    info: RunInfo
    classes: Sequence[ClassContext]
    frameworks: Sequence[Framework]
    scripted: ScriptedAnswerer | ScriptedTreeAnswerer | None  # None when a model is asked
    budget: Budget


def _make(record: RunRecord, start: _Start, pool: Pool) -> None:
    """Make the calls that the record does not hold, and write the results of all of them."""
    info, budget = start.info, start.budget
    claude = _claude(info.settings, budget)
    # An earlier start may have written both: they would be wrong if this one is killed
    record.write_info(info.model_copy(update={"ended": None, "calls": None}))
    try:
        start = _describe(record, start, claude, pool)
        _ask(record, start, claude, pool)
        try:
            _ask_again(record, start, claude, pool)
        finally:  # the first look is whole: what the second lacks is in the results as pending
            record.write_results(*_results(record, info, start.frameworks))
            _remove_scores(record.folder)
    except (FatalAnswererError, EndRequestedError, OSError) as error:
        raise _stopped(error, record, budget.max_calls) from error
    finally:
        update = {"ended": _now(), "calls": record.count_answers()}
        if claude:
            names = (*(info.models_reported or ()), *claude.models)
            update["models_reported"] = tuple(dict.fromkeys(names))
        record.write_info(info.model_copy(update=update))
        if claude:
            starts = _counted(budget.spent, "time", "times")
            say(f"`claude` was started {starts}, {claude.repeats} of them repeats")


def _describe(
    record: RunRecord, start: _Start, claude: ClaudeCliAnswerer | None, pool: Pool
) -> _Start:
    """The start with its classes described, if the run asks for it: they are asked with that."""
    settings, about = start.info.settings, start.info.classes
    if claude is None or isinstance(settings, WalkSettings) or not settings.describe:
        return start
    waiting = undescribed(start.classes, record.read_descriptions(about))
    describe_classes(waiting, start.info.answered_by, claude, record.append_description, pool)
    return replace(start, classes=described(start.classes, record.read_descriptions(about)))


def _ask(record: RunRecord, start: _Start, claude: ClaudeCliAnswerer | None, pool: Pool) -> None:
    settings = start.info.settings
    if isinstance(settings, TreeSettings):
        inner = claude or BudgetedTreeAnswerer(start.scripted, start.budget)
        recorded = RecordedTreeAnswerer(inner, record, start.info)
        ask_trees(start.classes, start.frameworks, settings, recorded, pool)
    else:
        inner = claude or BudgetedAnswerer(start.scripted, start.budget)
        recorded = RecordedAnswerer(inner, record, start.info)
        ask_walks(start.classes, start.frameworks, recorded, pool)


def _ask_again(
    record: RunRecord, start: _Start, claude: ClaudeCliAnswerer | None, pool: Pool
) -> None:
    """The second look at what the first left weak, if the run has one: it needs a model."""
    settings = start.info.settings
    if claude is None or isinstance(settings, WalkSettings):
        return
    weak = weak_pairs(record.read_tree_answers(), start.classes, start.frameworks, settings)
    ask_pairs(weak, settings, RecordedTreeAnswerer(claude, record, start.info), pool, look=2)


def _values(
    args: argparse.Namespace, scripted: ScriptedAnswerer | ScriptedTreeAnswerer | None
) -> dict[str, object]:
    """The settings of a run: an option wins over the settings file, and that over a default."""
    given = {name: getattr(args, name) for name in (*TREE_OPTIONS, "model_name", "jobs")}
    given["model"] = given.pop("model_name")
    values = {
        "jobs": DEFAULT_JOBS,
        **({} if scripted else _model_defaults(args)),
        **(read_settings(args.settings, RUN_NAMES) if args.settings else {}),
        **{name: value for name, value in given.items() if value is not None},
        "mode": args.mode,
        "answerer": args.answerer,
    }
    if scripted:
        values |= {"answers": str(args.answers.absolute()), "answers_sha256": scripted.sha256}
    elif values.get("second_look") is False and args.second_look_model is None:
        values.pop("second_look_model")  # of the file or the default: it is not asked
    return values


def _model_defaults(args: argparse.Namespace) -> dict[str, object]:
    """The defaults of a run that asks a model."""
    second = {"second_look": True, "second_look_model": DEFAULT_SECOND_MODEL}
    return {"model": DEFAULT_MODEL, **({} if args.mode == WALK else second)}


def _claude(settings: WalkSettings | TreeSettings, budget: Budget) -> ClaudeCliAnswerer | None:
    """The answerer that asks a model, if one is to; each start of the command is counted."""
    if settings.model is None:
        return None
    return ClaudeCliAnswerer(settings.model, budget.capped(start_claude), budget.pause)


def _fill_in(args: argparse.Namespace) -> None:
    """What `run` needs for a new run, and its defaults."""
    needed = {"model": args.model, "--framework": args.framework}
    missing = [name for name, given in needed.items() if not given]
    if missing:
        args.wrong_usage(f"the following arguments are required: {', '.join(missing)}")
    args.mode = args.mode or TREE
    args.answerer = args.answerer or SCRIPTED
    args.classes = args.classes or []


def _option(name: str) -> str:
    """How the user writes the argument of this name."""
    return OPTION_NAMES.get(name, f"--{name}")


def _check_options(args: argparse.Namespace) -> None:
    for name in ("settings", *TREE_OPTIONS) if args.mode == WALK else ():
        if getattr(args, name) is not None:
            raise OptionError(f"{_option(name)}: the mode walk makes no use of it")
    if args.answerer == CLAUDE and args.answers:
        raise OptionError("--answers: the answerer claude makes no use of it")
    for name in ("model_name", DESCRIBE, "second_look_model") if args.answerer == SCRIPTED else ():
        if getattr(args, name) is not None:
            raise OptionError(f"{_option(name)}: the answerer scripted makes no use of it")
    if args.answerer == SCRIPTED and args.answers is None:
        args.wrong_usage("the answerer scripted needs --answers")


def _announcement(
    settings: WalkSettings | TreeSettings,
    count: CallCount,
    max_calls: int,
    progress: Sequence[str] = (),
) -> str:
    """What the run will do; `progress` is the lines on what an earlier start has done."""
    classes = _counted(count.classes, "class", "classes")
    asks = f"{count.per_class} questions or tags"
    runs = _counted(count.runs, "run", "runs")
    parts = {
        TREE: [classes, _counted(count.per_class, "framework", "frameworks"), runs],
        QUESTION: [classes, asks, runs],
        WALK: [f"at most {classes} with a definition", asks],
    }[settings.mode]
    return "\n".join(
        [
            f"This run asks the model {settings.model} through the `claude` command.",
            f"Calls: {' x '.join(parts)} = {count.first_look}",
            *_announced_extra(settings, count),
            *progress,
            f"Calls at once: at most {settings.jobs or DEFAULT_JOBS}",
            "A call whose reply cannot be read is made once more, one that fails at most twice "
            "more.",
            f"These repeats come on top. They count towards --max-calls {max_calls}, which this "
            "start never passes.",
            "If the calls are more than that, the run stops there and can be resumed.",
            "The login that `claude` has now pays for them: a subscription, or, with a login to "
            "the Anthropic Console, an account billed for each use. This tool cannot see which.",
            "Nothing was asked. Add --yes to start.",
        ]
    )


def _announced_extra(settings: WalkSettings | TreeSettings, count: CallCount) -> list[str]:
    """The lines on the calls beside the first look, if the run has any, and on all of them."""
    lines = []
    if isinstance(settings, TreeSettings) and settings.describe:
        lines.append(
            f"Descriptions: one for each class, before the other calls: {count.descriptions}"
        )
    if isinstance(settings, TreeSettings) and settings.second_look:
        due = "at the weak results only," if count.exact else "at most as many again"
        lines.append(f"Second look: {due} with {settings.second_look_model}: {count.second_look}")
    if lines:
        lines.append(f"Calls in all: {'' if count.exact else 'at most '}{count.total}")
    return lines


def _counted(number: int, one: str, more: str) -> str:
    return f"{number} {one if number == 1 else more}"


def _run(args: argparse.Namespace) -> None:
    if args.resume is not None:
        _resume(args)
        return
    _fill_in(args)
    _check_options(args)
    frameworks = load_frameworks(args.framework)
    model = read_model(args.model)
    classes = select(model.classes, args.classes)
    scripted = SCRIPTED_ANSWERERS[args.mode](args.answers) if args.answers else None
    settings = checked_settings(SETTINGS[args.mode], args.settings, _values(args, scripted))
    started = _now()
    folder = _run_folder(args, started.date())
    if settings.model and not args.yes:
        refuse_taken(folder)
        count = count_run(settings, classes, frameworks)
        print(_announcement(settings, count, args.max_calls))
        return
    info = RunInfo(
        tool_version=__version__,
        prompt_version=PROMPTS[args.mode],
        settings=settings,
        model=ModelInfo(files=tuple(map(str, model.files)), sha256=model.sha256),
        frameworks=tuple(FrameworkInfo(id=f.id, version=f.version) for f in frameworks),
        classes=tuple(map(ClassInfo.of, classes)),
        answered_by=settings.model or SCRIPTED,
        started=started,
    )
    start = _Start(info, classes, frameworks, scripted, Budget(args.max_calls))
    with _pool(start) as pool:
        # A new folder, and only now: nothing of the model is written over, a refusal leaves nothing
        record = RunRecord.create(folder)
        with record.locked():
            _make(record, start, pool)
    print(record.folder)


def _resume(args: argparse.Namespace) -> None:
    """Go on with a run; until every check is passed nothing is written."""
    for name, given in vars(args).items():
        if name not in BESIDE_RESUME and given is not None and given != []:
            raise OptionError(
                f"{_option(name)}: a resumed run takes it from its own {RUN_NAME}; only "
                "--max-calls and --yes may stand beside --resume"
            )
    record = RunRecord(Path(os.path.abspath(args.resume)))
    with record.locked():
        refuse_folder(record.folder / SCORES_NAME)  # it is removed after the results are written
        run = read_unfinished(record)
        settings = run.info.settings
        if run.left and settings.model and not args.yes:
            most = "" if run.count.exact else "at most "
            progress = [f"Recorded already: {run.recorded}", f"Still to make: {most}{run.left}"]
            print(_announcement(settings, run.count, args.max_calls, progress))
            return
        if not run.left:
            say("every call is recorded already: none is made")
        budget = Budget(args.max_calls)
        start = _Start(run.info, run.classes, run.frameworks, run.scripted, budget)
        with _pool(start) as pool:
            _make(record, start, pool)
    print(record.folder)


def _say_ending() -> None:
    say(
        "ending: the calls in progress are awaited, because they are paid for; "
        "a second Ctrl-C gives up on them"
    )


@contextmanager
def _pool(start: _Start) -> Iterator[Pool]:
    """The pool of a start; Ctrl-C and SIGTERM end its work in order, in place of the process."""
    pool = Pool(start.info.settings.jobs or DEFAULT_JOBS, start.budget, _say_ending)

    def request(number: int, _frame: object) -> None:
        pool.request_end(gives_up=number == signal.SIGINT)

    before = {number: signal.signal(number, request) for number in (signal.SIGINT, signal.SIGTERM)}
    try:
        yield pool
    finally:
        for number, handler in before.items():
            signal.signal(number, handler)


def _stopped(error: Exception, record: RunRecord, max_calls: int) -> StoppedError:
    """The error that tells why a run ended early, what is kept, and how to go on."""
    code = EXIT_CODES.get(type(error), REFUSED)
    if code == REFUSED and not isinstance(error, OSError):  # the set-up must be mended first
        kept = f"{record.folder} keeps the answers given so far, without results or reports"
        return StoppedError(f"{error}; {kept}", code)
    is_cap = isinstance(error, BudgetExhaustedError)
    why = f"stopped at the cap --max-calls {max_calls}" if is_cap else error
    kept = _counted(record.count_answers(), "answer is", "answers are")
    descriptions = record.count_descriptions()
    if descriptions:
        answers = _counted(record.count_answers(), "answer", "answers")
        kept = f"{answers} and {_counted(descriptions, 'description', 'descriptions')} are"
    words = ["uv", "run", str(SCRIPT), "run", "--resume", str(record.folder)]
    return StoppedError(f"{why}; {kept} kept", code, " ".join(map(shell_word, words)))


def _run_folder(args: argparse.Namespace, day: date) -> Path:
    if args.out:
        return Path(os.path.abspath(args.out))  # takes `..` away and follows no link
    name = DEFAULT_NAME if args.name is None else args.name
    return default_folder(args.model[0].absolute(), name, day)


def _now() -> datetime:
    return datetime.now(timezone.utc).astimezone()
