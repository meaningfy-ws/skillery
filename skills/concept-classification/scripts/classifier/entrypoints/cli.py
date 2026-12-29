"""The `classify` command: arguments, checks at the start, and composition."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from classifier.adapters.files import create_file
from classifier.adapters.framework_files import load_frameworks, shipped_ids
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.report import write_reports
from classifier.adapters.scripted_answerer import ScriptedAnswerer
from classifier.adapters.worksheet_file import worksheet_text
from classifier.domain.types import ClassifierError
from classifier.services.run import ERROR_LIMIT, BudgetedAnswerer, run
from classifier.services.worksheet import draw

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
    command = commands.add_parser("run", help="classify a model and write the two reports")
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
    add("--out", type=Path, required=True, metavar="DIR", help="the folder for the two reports")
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


def _positive(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError(f"{text} is less than 1")
    return number


def _worksheet(args: argparse.Namespace) -> None:
    [framework] = load_frameworks([args.framework])
    drawn = draw(read_model(args.model).classes, args.size, args.seed)
    _create(args.out, worksheet_text(drawn, framework))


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
    # the paths given as well: `files` has only the first of two paths to one schema
    _check_out(args.out, [*args.model, *model.files])
    answerer = BudgetedAnswerer(ScriptedAnswerer(args.answers), args.max_calls)
    outcome = run(model.classes, frameworks, answerer, args.classes)
    if outcome.stop_reason:
        causes = {
            "budget": f"the cap --max-calls {args.max_calls} is reached",
            "api-down": f"{ERROR_LIMIT} classes in a row got no valid answer",
        }
        raise StoppedError(f"{causes[outcome.stop_reason]}; no report is written")
    args.out.mkdir(parents=True, exist_ok=True)  # only now: a refused run leaves no folder behind
    write_reports(outcome.runs, frameworks, args.out)


def _check_out(out: Path, schemas: Sequence[Path]) -> None:
    """Refuse a folder that holds a schema or a link to one, or that cannot be written."""
    target = out.resolve()
    held = [
        str(schema)
        for schema in schemas
        if any(
            place.is_relative_to(target) for place in (schema.resolve(), schema.parent.resolve())
        )
    ]
    if held:
        raise OutputError(f"--out {out} holds the model {', '.join(held)}; choose another folder")
    nearest = next(path for path in (target, *target.parents) if path.exists())
    if not nearest.is_dir():
        raise OutputError(f"--out {out}: {nearest} is not a folder")
    if not os.access(nearest, os.W_OK):
        raise OutputError(f"--out {out}: {nearest} is not writable")
