"""The `classify` command: arguments, checks at the start, and composition."""

import argparse
import os
import sys
from collections.abc import Sequence
from datetime import date, datetime, timezone
from pathlib import Path

from classifier import __version__
from classifier.adapters.files import create_file, write_files
from classifier.adapters.finished_run import FinishedRun, read_run
from classifier.adapters.framework_files import load_frameworks, shipped_ids
from classifier.adapters.gold_file import read_gold
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.recorded_answerer import RecordedAnswerer
from classifier.adapters.report import report_texts
from classifier.adapters.run_record import RunRecord, default_folder
from classifier.adapters.scores_report import SCORES_NAME, comparison_text, scores_text
from classifier.adapters.scripted_answerer import ScriptedAnswerer
from classifier.adapters.worksheet_file import worksheet_text
from classifier.domain.framework import Framework
from classifier.domain.settings import (
    WALK_PROMPT,
    ClassInfo,
    FrameworkInfo,
    ModelInfo,
    RunInfo,
    WalkSettings,
)
from classifier.domain.types import ClassContext, ClassifierError, ClassRun, FatalAnswererError
from classifier.services.compare import compare
from classifier.services.gold import GoldError, GoldSet, Scores, score
from classifier.services.run import ERROR_LIMIT, BudgetedAnswerer, result_lines, run, select
from classifier.services.worksheet import draw

DEFAULT_NAME = "run"
DEFAULT_MAX_CALLS = 2000
DEFAULT_SIZE = 30
REFUSED = 2


class OutputError(ClassifierError):
    """The place given with --out cannot take the output."""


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
    add("--mode", choices=["walk"], required=True, help="walk: one question at a time")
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
        help="the cap on questions asked (default: %(default)s)",
    )
    command.set_defaults(handler=_run)
    _add_worksheet(commands)
    _add_score_and_compare(commands)
    return parser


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


def _add_score_and_compare(
    commands: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    command = commands.add_parser("score", help="score a finished run against a gold file")
    add = command.add_argument
    add("run", type=Path, help=f"the run folder; {SCORES_NAME} is written in it")
    add("--gold", type=Path, required=True, metavar="FILE", help="the YAML file of labels")
    command.set_defaults(handler=_score)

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
    write_files(args.run, {SCORES_NAME: scores_text(finished.facts.name, scores, gold)})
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
    _create(args.out, comparison_text(compare(scored)))
    print(args.out)


def _against(path: Path | None, gold: GoldSet | None, finished: FinishedRun) -> Scores:
    frameworks = finished.frameworks() if gold else []
    try:
        return score(finished.lines, finished.choices, frameworks, gold, finished.calls)
    except GoldError as error:
        raise GoldError(f"{path}: {error}") from error


def _create(out: Path, text: str) -> None:
    try:
        create_file(out, text)
    except FileExistsError as error:
        raise OutputError(f"--out {out} exists; it is never overwritten") from error
    except FileNotFoundError as error:
        raise OutputError(f"--out {out}: no such folder: {out.parent}") from error


def _run(args: argparse.Namespace) -> None:
    frameworks = load_frameworks(args.framework)
    model = read_model(args.model)
    classes = select(model.classes, args.classes)
    scripted = ScriptedAnswerer(args.answers)
    started = _now()
    info = RunInfo(
        tool_version=__version__,
        prompt_version=WALK_PROMPT,
        settings=WalkSettings(
            mode=args.mode,
            answerer=args.answerer,
            answers=str(args.answers.absolute()),
            answers_sha256=scripted.sha256,
        ),
        model=ModelInfo(files=tuple(map(str, model.files)), sha256=model.sha256),
        frameworks=tuple(FrameworkInfo(id=f.id, version=f.version) for f in frameworks),
        classes=tuple(ClassInfo(name=c.label, module=c.module, parents=c.parents) for c in classes),
        answered_by=args.answerer,
        started=started,
    )
    # A new folder, and only now: nothing of the model is written over, a refusal leaves nothing.
    record = RunRecord.create(_run_folder(args, started.date()))
    record.write_info(info)
    answerer = RecordedAnswerer(BudgetedAnswerer(scripted, args.max_calls), record, info)
    try:
        runs = _classify(classes, frameworks, answerer, args.max_calls)
        record.write_results(result_lines(runs), report_texts(runs, frameworks))
    except (StoppedError, FatalAnswererError) as error:
        raise StoppedError(
            f"{error}; {record.folder} keeps the answers given so far, without results or reports"
        ) from error
    finally:
        record.write_info(info.model_copy(update={"ended": _now(), "calls": answerer.calls}))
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
            "budget": f"the cap --max-calls {max_calls} is reached",
            "api-down": f"{ERROR_LIMIT} classes in a row got no valid answer",
        }
        raise StoppedError(causes[outcome.stop_reason])
    return outcome.runs


def _now() -> datetime:
    return datetime.now(timezone.utc).astimezone()
