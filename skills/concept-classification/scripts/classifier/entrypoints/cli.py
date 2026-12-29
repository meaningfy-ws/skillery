"""The `classify` command: arguments, checks at the start, and composition."""

import argparse
import os
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

from classifier import __version__
from classifier.adapters.files import create_file, refuse_folder, write_files
from classifier.adapters.finished_run import FinishedRun, read_run, used_frameworks
from classifier.adapters.framework_files import load_frameworks, shipped_ids
from classifier.adapters.gold_file import read_gold
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.recorded_answerer import RecordedAnswerer, RecordedTreeAnswerer
from classifier.adapters.report import report_texts, tree_report_texts
from classifier.adapters.run_record import RunRecord, default_folder
from classifier.adapters.scores_report import SCORES_NAME, comparison_text, scores_text
from classifier.adapters.scripted_answerer import ScriptedAnswerer, ScriptedTreeAnswerer
from classifier.adapters.settings_file import (
    CALIBRATED_FROM,
    RESCORE_NAMES,
    RUN_NAMES,
    read_settings,
    tree_settings,
)
from classifier.adapters.worksheet_file import worksheet_text
from classifier.domain.framework import Framework
from classifier.domain.results import ResultLine
from classifier.domain.settings import (
    SCALES,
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
    BudgetExhaustedError,
    ClassContext,
    ClassifierError,
    ClassRun,
    FatalAnswererError,
)
from classifier.services.compare import compare
from classifier.services.constraints import check_constraints
from classifier.services.gold import GoldError, GoldSet, Scores, score
from classifier.services.replay import replay
from classifier.services.run import (
    ERROR_LIMIT,
    BudgetedAnswerer,
    BudgetedTreeAnswerer,
    result_lines,
    run,
    select,
)
from classifier.services.tree_run import ask_trees, tree_results
from classifier.services.worksheet import draw

DEFAULT_NAME = "run"
DEFAULT_MAX_CALLS = 2000
DEFAULT_SIZE = 30
REFUSED = 2


class OutputError(ClassifierError):
    """The place given with --out cannot take the output."""


class OptionError(ClassifierError):
    """An option is given that the mode makes no use of."""


class StoppedError(ClassifierError):
    """The run ended before its last class."""


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        args.handler(args)
    except (ClassifierError, OSError) as error:
        print(f"classify: {' '.join(str(error).split())}", file=sys.stderr)
        return REFUSED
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
        choices=["scripted"],
        default="scripted",
        help="scripted: the answers come from the file given with --answers",
    )
    add("--answers", type=Path, required=True, metavar="FILE", help="the YAML file of answers")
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
        "walk one per question (default: %(default)s)",
    )
    command.set_defaults(handler=_run)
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
        runs = replay(record.read_answers(), info.classes, frameworks)
        record.write_results(result_lines(runs), report_texts(runs, frameworks))
    else:
        settings = info.settings
        if args.settings:
            changed = read_settings(args.settings, RESCORE_NAMES)
            recorded = settings.model_dump()
            if changed.keys() - {CALIBRATED_FROM}:  # the gold file set the old values, not these
                recorded[CALIBRATED_FROM] = None
            settings = tree_settings(args.settings, {**recorded, **changed})
        calls = record.read_tree_answers()
        lines = tree_results(calls, info.classes, frameworks, settings)
        checks = check_constraints(lines, info.classes, frameworks)
        reports = tree_report_texts(lines, calls, frameworks, settings, checks)
        update = {"settings": settings, "calls": len(calls) if info.calls is None else info.calls}
        is_changed = args.settings or info.calls is None
        record.write_results(lines, reports, info.model_copy(update=update) if is_changed else None)
    if scores.exists():
        scores.unlink()
        print(f"classify: {scores} is removed: score the run again", file=sys.stderr)
    print(args.run)


@dataclass(frozen=True)
class _Plan:
    """What one mode does in a run, with everything checked that can be before it starts."""

    prompt: str
    settings: WalkSettings | TreeSettings
    work: Callable[[RunRecord, RunInfo], tuple[list[ResultLine], dict[str, str]]]


def _walk_plan(
    args: argparse.Namespace, classes: Sequence[ClassContext], frameworks: Sequence[Framework]
) -> _Plan:
    for name in ("settings", "scale", "runs", "seed"):
        if getattr(args, name) is not None:
            raise OptionError(f"--{name}: the mode walk makes no use of it")
    scripted = ScriptedAnswerer(args.answers)

    def work(record: RunRecord, info: RunInfo) -> tuple[list[ResultLine], dict[str, str]]:
        answerer = RecordedAnswerer(BudgetedAnswerer(scripted, args.max_calls), record, info)
        runs = _classify(classes, frameworks, answerer, args.max_calls)
        return result_lines(runs), report_texts(runs, frameworks)

    settings = WalkSettings(
        mode="walk",
        answerer=args.answerer,
        answers=str(args.answers.absolute()),
        answers_sha256=scripted.sha256,
    )
    return _Plan(WALK_PROMPT, settings, work)


def _tree_plan(
    args: argparse.Namespace, classes: Sequence[ClassContext], frameworks: Sequence[Framework]
) -> _Plan:
    scripted = ScriptedTreeAnswerer(args.answers)
    given = {name: getattr(args, name) for name in ("scale", "runs", "seed")}
    settings = tree_settings(
        args.settings,
        {
            **(read_settings(args.settings, RUN_NAMES) if args.settings else {}),
            **{name: value for name, value in given.items() if value is not None},
            "mode": "tree",
            "answerer": args.answerer,
            "answers": str(args.answers.absolute()),
            "answers_sha256": scripted.sha256,
        },
    )

    def work(record: RunRecord, info: RunInfo) -> tuple[list[ResultLine], dict[str, str]]:
        budgeted = BudgetedTreeAnswerer(scripted, args.max_calls)
        try:
            ask_trees(classes, frameworks, settings, RecordedTreeAnswerer(budgeted, record, info))
        except BudgetExhaustedError as error:
            raise StoppedError(_cap_reached(args.max_calls)) from error
        calls = record.read_tree_answers()
        lines = tree_results(calls, info.classes, frameworks, settings)
        checks = check_constraints(lines, info.classes, frameworks)
        return lines, tree_report_texts(lines, calls, frameworks, settings, checks)

    return _Plan(TREE_PROMPT, settings, work)


PLANS = {"tree": _tree_plan, "walk": _walk_plan}


def _run(args: argparse.Namespace) -> None:
    frameworks = load_frameworks(args.framework)
    model = read_model(args.model)
    classes = select(model.classes, args.classes)
    plan = PLANS[args.mode](args, classes, frameworks)
    started = _now()
    info = RunInfo(
        tool_version=__version__,
        prompt_version=plan.prompt,
        settings=plan.settings,
        model=ModelInfo(files=tuple(map(str, model.files)), sha256=model.sha256),
        frameworks=tuple(FrameworkInfo(id=f.id, version=f.version) for f in frameworks),
        classes=tuple(ClassInfo(name=c.label, module=c.module, parents=c.parents) for c in classes),
        answered_by=args.answerer,
        started=started,
    )
    # A new folder, and only now: nothing of the model is written over, a refusal leaves nothing.
    record = RunRecord.create(_run_folder(args, started.date()))
    record.write_info(info)
    try:
        record.write_results(*plan.work(record, info))
    except (StoppedError, FatalAnswererError) as error:
        raise StoppedError(
            f"{error}; {record.folder} keeps the answers given so far, without results or reports"
        ) from error
    finally:
        update = {"ended": _now(), "calls": record.count_answers()}
        record.write_info(info.model_copy(update=update))
    print(record.folder)


def _run_folder(args: argparse.Namespace, day: date) -> Path:
    if args.out:
        return Path(os.path.abspath(args.out))  # takes `..` away and follows no link
    name = DEFAULT_NAME if args.name is None else args.name
    return default_folder(args.model[0].absolute(), name, day)


def _classify(
    classes: Sequence[ClassContext],
    frameworks: Sequence[Framework],
    answerer: RecordedAnswerer,
    max_calls: int,
) -> tuple[ClassRun, ...]:
    outcome = run(classes, frameworks, answerer)
    if outcome.stop_reason:
        causes = {
            "budget": _cap_reached(max_calls),
            "api-down": f"{ERROR_LIMIT} classes in a row got no valid answer",
        }
        raise StoppedError(causes[outcome.stop_reason])
    return outcome.runs


def _cap_reached(max_calls: int) -> str:
    return f"the cap --max-calls {max_calls} is reached"


def _now() -> datetime:
    return datetime.now(timezone.utc).astimezone()
