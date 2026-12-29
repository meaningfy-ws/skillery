"""The `classify` command: arguments, checks at the start, and composition."""

import argparse
import os
import shlex
import signal
import sys
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

from classifier import __version__
from classifier.adapters.claude_cli_answerer import ClaudeCliAnswerer, start_claude
from classifier.adapters.files import create_file, refuse_folder, write_files
from classifier.adapters.finished_run import FinishedRun, read_run, used_frameworks
from classifier.adapters.framework_files import load_frameworks, shipped_ids
from classifier.adapters.gold_file import read_gold
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.recorded_answerer import RecordedAnswerer, RecordedTreeAnswerer
from classifier.adapters.report import report_texts, tree_report_texts
from classifier.adapters.run_record import RunRecord, default_folder, refuse_taken
from classifier.adapters.scores_report import SCORES_NAME, comparison_text, scores_text
from classifier.adapters.scripted_answerer import ScriptedAnswerer, ScriptedTreeAnswerer
from classifier.adapters.settings_file import (
    CALIBRATED_FROM,
    RESCORE_NAMES,
    RUN_NAMES,
    checked_settings,
    read_settings,
)
from classifier.adapters.worksheet_file import worksheet_text
from classifier.domain.framework import Framework
from classifier.domain.results import ResultLine
from classifier.domain.settings import (
    CLAUDE,
    DEFAULT_JOBS,
    DEFAULT_MODEL,
    SCALES,
    SCRIPTED,
    TREE,
    TREE_PROMPT,
    WALK_PROMPT,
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
from classifier.services.calls import (
    Budget,
    CallCount,
    EndRequestedError,
    Pool,
    count_calls,
)
from classifier.services.compare import compare
from classifier.services.constraints import check_constraints
from classifier.services.gold import GoldError, GoldSet, Scores, score
from classifier.services.replay import replay
from classifier.services.run import (
    BudgetedAnswerer,
    BudgetedTreeAnswerer,
    ask_walks,
    result_lines,
    select,
)
from classifier.services.tree_run import ask_trees, tree_results
from classifier.services.worksheet import draw

DEFAULT_NAME = "run"
DEFAULT_MAX_CALLS = 2000
DEFAULT_SIZE = 30
REFUSED = 2
# Of a run that ended early and can go on; the cap is one the user has set, so no failure.
EXIT_CODES = {BudgetExhaustedError: 0, AnswererDownError: 3, EndRequestedError: 130}
SCRIPT = Path(__file__).resolve().parents[2] / "classify.py"
TREE_OPTIONS = ("scale", "runs", "seed")


class OutputError(ClassifierError):
    """The place given with --out cannot take the output."""


class OptionError(ClassifierError):
    """An option is given that the mode makes no use of."""


class StoppedError(ClassifierError):
    """The run ended before its last call."""

    def __init__(self, message: str, code: int) -> None:
        super().__init__(message)
        self.code = code  # that the command exits with


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        args.handler(args)
    except (ClassifierError, OSError) as error:
        print(f"classify: {' '.join(str(error).split())}", file=sys.stderr)
        return error.code if isinstance(error, StoppedError) else REFUSED
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="classify", description="Classify the classes of a LinkML model under a framework."
    )
    commands = parser.add_subparsers(metavar="command", required=True)
    command = commands.add_parser("run", help="classify a model into a new run folder")
    add = command.add_argument
    add(
        "model",
        nargs="+",
        type=Path,
        help="a LinkML schema file, or a folder of them; it is only read",
    )
    add(
        "--framework",
        action="append",
        required=True,
        metavar="ID",
        help=f"repeatable; one of: {', '.join(shipped_ids())}",
    )
    add(
        "--mode",
        choices=["tree", "walk"],
        default="tree",
        help="tree: every question in one call, several runs (default); "
        "walk: one question at a time",
    )
    _add_settings(command)
    add(
        "--answerer",
        choices=[SCRIPTED, CLAUDE],
        default=SCRIPTED,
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
    # no default here: argparse would let `--name run` pass beside --out
    place.add_argument(
        "--name", help=f"the name in the default run folder (default: {DEFAULT_NAME})"
    )
    add(
        "--class",
        dest="classes",
        action="append",
        default=[],
        metavar="NAME",
        help="a class to classify; repeatable; default: all",
    )
    add(
        "--max-calls",
        type=int,
        default=DEFAULT_MAX_CALLS,
        metavar="N",
        help="the cap on calls: in the mode tree one per class, framework and run, in the mode "
        "walk one per question; with claude its repeats count too (default: %(default)s)",
    )
    command.set_defaults(handler=_run, wrong_usage=command.error)
    _add_worksheet(commands)
    _add_on_finished_runs(commands)
    return parser


def _add_settings(command: argparse.ArgumentParser) -> None:
    """The settings of the mode `tree`; without a default here, to see which are given."""
    add = command.add_argument
    add(
        "--settings",
        type=Path,
        metavar="FILE",
        help=f"mode tree: a YAML file with any of: {', '.join(RUN_NAMES)}; an option wins over it",
    )
    add("--scale", choices=list(SCALES), help="mode tree: how many words an answer may use")
    add("--runs", type=_positive, metavar="N", help="mode tree: how often each class is asked")
    add("--seed", type=int, metavar="N", help="mode tree: the order the questions are asked in")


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
    info = record.read_info()
    frameworks = used_frameworks(args.run, info)
    scores = args.run / SCORES_NAME
    refuse_folder(scores)  # it is removed at the end, after the results are written
    if isinstance(info.settings, WalkSettings):
        if args.settings:
            raise OptionError("--settings: a run in the mode walk has no setting to change")
        read_run(args.run)  # refuses a stopped run: its record does not show the classes left out
        record.write_results(*_results(record, info, frameworks))
    else:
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
    if scores.exists():
        scores.unlink()
        print(f"classify: {scores} is removed: score the run again", file=sys.stderr)
    print(args.run)


def _results(
    record: RunRecord, info: RunInfo, frameworks: Sequence[Framework]
) -> tuple[list[ResultLine], dict[str, str]]:
    """The result lines and the reports, worked out from the record alone, for every command."""
    if isinstance(info.settings, WalkSettings):
        runs = replay(record.read_answers(), info.classes, frameworks)
        return result_lines(runs), report_texts(runs, frameworks)
    calls = record.read_tree_answers()
    lines = tree_results(calls, info.classes, frameworks, info.settings)
    checks = check_constraints(lines, info.classes, frameworks)
    return lines, tree_report_texts(lines, calls, frameworks, info.settings, checks)


@dataclass(frozen=True)
class _Plan:
    """What one mode does in a run, with everything checked that can be before it starts."""

    prompt: str
    settings: WalkSettings | TreeSettings
    claude: ClaudeCliAnswerer | None  # None when a file gives the answers
    ask: Callable[[RunRecord, RunInfo, Pool], None]  # records an answer to every question


def _walk_plan(
    args: argparse.Namespace,
    classes: Sequence[ClassContext],
    frameworks: Sequence[Framework],
    budget: Budget,
) -> _Plan:
    for name in ("settings", *TREE_OPTIONS):
        if getattr(args, name) is not None:
            raise OptionError(f"--{name}: the mode walk makes no use of it")
    scripted = ScriptedAnswerer(args.answers) if args.answers else None
    settings = checked_settings(WalkSettings, None, _values(args, scripted))
    claude = _claude(settings, budget)
    inner = claude or BudgetedAnswerer(scripted, budget)

    def ask(record: RunRecord, info: RunInfo, pool: Pool) -> None:
        ask_walks(classes, frameworks, RecordedAnswerer(inner, record, info), pool)

    return _Plan(WALK_PROMPT, settings, claude, ask)


def _tree_plan(
    args: argparse.Namespace,
    classes: Sequence[ClassContext],
    frameworks: Sequence[Framework],
    budget: Budget,
) -> _Plan:
    scripted = ScriptedTreeAnswerer(args.answers) if args.answers else None
    settings = checked_settings(TreeSettings, args.settings, _values(args, scripted))
    claude = _claude(settings, budget)
    inner = claude or BudgetedTreeAnswerer(scripted, budget)

    def ask(record: RunRecord, info: RunInfo, pool: Pool) -> None:
        recorded = RecordedTreeAnswerer(inner, record, info)
        ask_trees(classes, frameworks, settings, recorded, pool)

    return _Plan(TREE_PROMPT, settings, claude, ask)


PLANS = {"tree": _tree_plan, "walk": _walk_plan}


def _values(
    args: argparse.Namespace, scripted: ScriptedAnswerer | ScriptedTreeAnswerer | None
) -> dict[str, object]:
    """The settings of a run: an option wins over the settings file, and that over a default."""
    given = {name: getattr(args, name) for name in (*TREE_OPTIONS, "model_name", "jobs")}
    given["model"] = given.pop("model_name")
    values = {
        "jobs": DEFAULT_JOBS,
        **({} if scripted else {"model": DEFAULT_MODEL}),
        **(read_settings(args.settings, RUN_NAMES) if args.settings else {}),
        **{name: value for name, value in given.items() if value is not None},
        "mode": args.mode,
        "answerer": args.answerer,
    }
    if scripted:
        values |= {"answers": str(args.answers.absolute()), "answers_sha256": scripted.sha256}
    return values


def _claude(settings: WalkSettings | TreeSettings, budget: Budget) -> ClaudeCliAnswerer | None:
    """The answerer that asks a model, if one is to; each start of the command is counted."""
    if settings.model is None:
        return None
    return ClaudeCliAnswerer(settings.model, budget.capped(start_claude), budget.pause)


def _check_answerer(args: argparse.Namespace) -> None:
    if args.answerer == CLAUDE and args.answers:
        raise OptionError("--answers: the answerer claude makes no use of it")
    if args.answerer == SCRIPTED and args.model_name is not None:
        raise OptionError("--model: the answerer scripted makes no use of it")
    if args.answerer == SCRIPTED and args.answers is None:
        args.wrong_usage("the answerer scripted needs --answers")


def _announcement(settings: WalkSettings | TreeSettings, count: CallCount, max_calls: int) -> str:
    if settings.mode == TREE:
        parts = [
            _counted(count.classes, "class", "classes"),
            _counted(count.per_class, "framework", "frameworks"),
            _counted(count.runs, "run", "runs"),
        ]
    else:
        parts = [
            f"at most {_counted(count.classes, 'class', 'classes')} with a definition",
            f"{count.per_class} questions or tags",
        ]
    return "\n".join(
        [
            f"This run asks the model {settings.model} through the `claude` command.",
            f"Calls: {' x '.join(parts)} = {count.total}",
            f"Calls at once: at most {settings.jobs}",
            "A call whose reply cannot be read is made once more, one that fails at most twice "
            "more.",
            f"These repeats come on top. They count towards --max-calls {max_calls}, which this "
            "start never passes.",
            "If the calls are more than that, the run stops there and can be resumed.",
            "Nothing was asked. Add --yes to start.",
        ]
    )


def _counted(number: int, one: str, more: str) -> str:
    return f"{number} {one if number == 1 else more}"


def _run(args: argparse.Namespace) -> None:
    _check_answerer(args)
    frameworks = load_frameworks(args.framework)
    model = read_model(args.model)
    classes = select(model.classes, args.classes)
    budget = Budget(args.max_calls)
    plan = PLANS[args.mode](args, classes, frameworks, budget)
    started = _now()
    folder = _run_folder(args, started.date())
    if plan.claude and not args.yes:
        refuse_taken(folder)
        count = count_calls(args.mode, classes, frameworks, plan.settings.runs)
        print(_announcement(plan.settings, count, args.max_calls))
        return
    info = RunInfo(
        tool_version=__version__,
        prompt_version=plan.prompt,
        settings=plan.settings,
        model=ModelInfo(files=tuple(map(str, model.files)), sha256=model.sha256),
        frameworks=tuple(FrameworkInfo(id=f.id, version=f.version) for f in frameworks),
        classes=tuple(ClassInfo(name=c.label, module=c.module, parents=c.parents) for c in classes),
        answered_by=plan.settings.model or SCRIPTED,
        started=started,
    )
    pool = Pool(plan.settings.jobs, budget)
    with _signals_end(pool):
        # A new folder, and only now: nothing of the model is written over, a refusal leaves nothing
        record = RunRecord.create(folder)
        record.write_info(info)
        try:
            plan.ask(record, info, pool)
            record.write_results(*_results(record, info, frameworks))
        except (FatalAnswererError, EndRequestedError, OSError) as error:
            raise _stopped(error, record, args.max_calls) from error
        finally:
            update = {"ended": _now(), "calls": record.count_answers()}
            if plan.claude:
                update["models_reported"] = plan.claude.models
                print(
                    f"classify: `claude` was started {_counted(budget.spent, 'time', 'times')}, "
                    f"{plan.claude.repeats} of them repeats",
                    file=sys.stderr,
                )
            record.write_info(info.model_copy(update=update))
    print(record.folder)


@contextmanager
def _signals_end(pool: Pool) -> Iterator[None]:
    """Let Ctrl-C and SIGTERM end the work of the pool in order, in place of the process."""

    def request(number: int, _frame: object) -> None:
        pool.request_end(gives_up=number == signal.SIGINT)

    before = {number: signal.signal(number, request) for number in (signal.SIGINT, signal.SIGTERM)}
    try:
        yield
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
    resume = shlex.join(["uv", "run", str(SCRIPT), "run", "--resume", str(record.folder)])
    return StoppedError(f"{why}; {kept} kept; continue with: {resume}", code)


def _run_folder(args: argparse.Namespace, day: date) -> Path:
    if args.out:
        return Path(os.path.abspath(args.out))  # takes `..` away and follows no link
    name = DEFAULT_NAME if args.name is None else args.name
    return default_folder(args.model[0].absolute(), name, day)


def _now() -> datetime:
    return datetime.now(timezone.utc).astimezone()
