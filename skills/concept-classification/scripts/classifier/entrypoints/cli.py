"""The `classify` command: arguments, checks at the start, and composition."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from classifier.adapters.linkml_reader import read_model
from classifier.adapters.report import write_reports
from classifier.adapters.scripted_answerer import ScriptedAnswerer
from classifier.domain.framework import Framework, FrameworkError, load_framework
from classifier.domain.types import FatalAnswererError, ModelError, UnknownClassError
from classifier.services.run import ERROR_LIMIT, BudgetedAnswerer, run

FRAMEWORKS = Path(__file__).resolve().parents[3] / "assets" / "frameworks"
DEFAULT_MAX_CALLS = 2000
REFUSED = 2


class OutputError(ValueError):
    """The folder given with --out cannot take the reports."""


class StoppedError(Exception):
    """The run ended before its last class."""


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        _run(args)
    except (
        FatalAnswererError,
        FrameworkError,
        ModelError,
        OSError,
        OutputError,
        StoppedError,
        UnknownClassError,
    ) as error:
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
        help=f"repeatable; one of: {', '.join(_shipped())}",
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
    return parser


def _run(args: argparse.Namespace) -> None:
    frameworks = _load_frameworks(args.framework)
    model = read_model(args.model)
    _check_out(args.out, model.files)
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


def _shipped() -> list[str]:
    return sorted(path.stem for path in FRAMEWORKS.glob("*.yaml"))


def _load_frameworks(ids: Sequence[str]) -> list[Framework]:
    shipped = _shipped()
    unknown = [name for name in ids if name not in shipped]
    if unknown:
        raise FrameworkError(
            f"unknown framework: {', '.join(unknown)}; the frameworks are: {', '.join(shipped)}"
        )
    return [load_framework(FRAMEWORKS / f"{name}.yaml") for name in dict.fromkeys(ids)]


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
