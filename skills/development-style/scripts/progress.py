#!/usr/bin/env python3
"""Print where a repository stands on its development style's path, and record it.

    progress.py [--root DIR] show
    progress.py [--root DIR] set <block>/<n> [--skip <block>/<n>]

Phases, paths, gate outcomes and the phases done inside another come from ../assets.
Exit 0; 2 on an unknown phase or style, or an unreadable file, with the line to fix.
"""

import argparse
import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

import tomllib

ASSETS = Path(__file__).resolve().parent.parent / "assets"
# The settings reader ships with the sibling skill project-setup.
READER = ASSETS.parents[1] / "project-setup" / "assets" / "templates" / "quality"
READER /= "skillery_conf.py"
PROGRESS = "development-progress.toml"
PLANNED = "planned"  # the owner of a phase that no skill owns yet
REASSESSMENT = "reassessment"  # the block whose phases offer the gate outcomes
SET = "set"  # the subcommand that records a phase


class SetupError(Exception):
    """A file or an argument to fix; the message is the one line shown."""


@dataclass(frozen=True)
class Data:
    paths: dict[str, list[str]]  # style -> blocks, in order
    phases: dict[str, tuple[str, str]]  # <block>/<n> -> (name, owner), in path order per block
    within: dict[tuple[str, str], str]  # (style, phase) -> the phase it is done inside
    gates: dict[str, list[str]]  # style -> gate outcomes


def _rows(path: Path) -> list[list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.split("\t") for line in lines if line.strip() and not line.startswith("#")]


def load_data(assets: Path = ASSETS) -> Data:
    gates: dict[str, list[str]] = {}
    for style, outcome, _ in _rows(assets / "gate.tsv"):
        gates.setdefault(style, []).append(outcome)
    return Data(
        paths={row[0]: row[1].split(",") for row in _rows(assets / "styles.tsv")},
        phases={f"{b}/{n}": (name, owner) for b, n, name, owner in _rows(assets / "phases.tsv")},
        within={(s, phase): inside for s, phase, inside in _rows(assets / "within.tsv")},
        gates=gates,
    )


def _block(phase: str) -> str:
    return phase.split("/")[0]


def _resume(data: Data, stale: str, steps: list[str]) -> str:
    """The first phase not done, when a gate left the stored phase outside the path."""
    done = {
        earlier
        for path in data.paths.values()
        if _block(stale) in path
        for earlier in path[: path.index(_block(stale))]
    }
    return next((phase for phase in steps if _block(phase) not in done), steps[0])


def status(data: Data, style: str, stored: str | None, skipped: set[str]) -> str:
    """The four-part status block; `stored` is None when there is no progress file."""
    full = [p for block in data.paths[style] for p in data.phases if _block(p) == block]
    shown = [p for p in full if (style, p) not in data.within]
    current = data.within.get((style, stored), stored)
    notes = []
    if current is None:
        current = shown[0]
    elif current != stored:
        notes.append(f"{data.phases[stored][0]} ({stored}) is done inside this phase.")
    elif current not in full:
        notes.append(f"The stored phase {stored} is not in the {style} path.")
        current = _resume(data, stored, [p for p in shown if p not in skipped] or shown)

    steps = [p for p in shown if p == current or p not in skipped]
    at = steps.index(current)
    name, owner = data.phases[current]
    planned = owner == PLANNED
    if planned:
        notes.append("No skill owns this phase yet.")
    where = [f"{style} style, {name} ({current}), {at + 1} of {len(steps)}", *notes]
    done = [f"- {data.phases[p][0]} ({p})" for p in steps[:at]] or ["nothing yet"]

    if at + 1 < len(steps):
        following = steps[at + 1]
        next_name, next_owner = data.phases[following]
        owned = "no skill owns it yet" if next_owner == PLANNED else f"owner: {next_owner}"
        upcoming = f"{next_name} ({following}), {owned}"
    elif style in data.gates:
        upcoming = "the gate (development-style)"
    else:
        upcoming = "none: this is the last phase of the path"

    options = [] if planned else ["- continue"]
    if steps[:at]:
        options.append("- go back to a finished phase")
    options.append("- stop here, the state is saved")
    if _block(current) == REASSESSMENT:
        options += [f"- gate outcome: {outcome}" for outcome in data.gates.get(style, [])]

    parts = {"Where you are": where, "Done": done, "Next": [upcoming], "Options": options}
    return "\n".join(f"**{heading}**\n" + "\n".join(body) for heading, body in parts.items())


def _read_toml(path: Path) -> tuple[str, dict] | None:
    """The file's text and content, or None when there is no file."""
    try:
        text = path.read_text(encoding="utf-8")
        return text, tomllib.loads(text)
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise SetupError(f"{path.name}: {error}") from error


def _fault(name: str, text: str, key: str, problem: str) -> SetupError:
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(key):
            return SetupError(f"{name} line {number}: {problem}")
    return SetupError(f"{name}: {problem}")


def _load_reader():
    sys.dont_write_bytecode = True  # nothing is written into the installed skill
    spec = importlib.util.spec_from_file_location("skillery_conf", READER)
    reader = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(reader)
    except FileNotFoundError as error:
        raise SetupError(f"{READER}: missing; reinstall meaningfy-building") from error
    return reader


def read_style(root: Path, data: Data) -> str:
    reader = _load_reader()
    try:
        answer = reader.read(root)
    except reader.UnreadableError as error:
        raise SetupError(str(error)) from error
    if answer.style is None:
        return reader.DEFAULT_STYLE
    if answer.style not in list(data.paths):
        known = ", ".join(data.paths)
        text = (root / answer.style_file).read_text(encoding="utf-8")
        raise _fault(answer.style_file, text, "style", f"set style to one of {known}")
    return answer.style


def read_progress(root: Path, data: Data) -> tuple[str | None, list[str]]:
    """The stored phase and the phases marked not applicable."""
    found = _read_toml(root / PROGRESS)
    if found is None:
        return None, []
    text, record = found
    phase, skipped = record.get("phase"), record.get("not_applicable", [])
    if not isinstance(phase, str):
        raise _fault(PROGRESS, text, "phase", 'write phase = "<block>/<n>"')
    if phase not in data.phases:
        raise _fault(PROGRESS, text, "phase", f"unknown phase '{phase}'")
    if not isinstance(skipped, list) or any(p not in list(data.phases) for p in skipped):
        raise _fault(PROGRESS, text, "not_applicable", "not_applicable lists an unknown phase")
    return phase, skipped


def write_progress(root: Path, data: Data, phase: str, skip: list[str]) -> None:
    for wanted in [phase, *skip]:
        if wanted not in data.phases:
            raise SetupError(f"unknown phase '{wanted}': use one of {', '.join(data.phases)}")
    _, skipped = read_progress(root, data)
    listed = ", ".join(f'"{p}"' for p in dict.fromkeys([*skipped, *skip]))
    (root / PROGRESS).write_text(
        f'phase = "{phase}"\nnot_applicable = [{listed}]\n', encoding="utf-8"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."), help="the repository root")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("show", help="print the status block")
    setter = commands.add_parser("set", help="record the current phase")
    setter.add_argument("phase", metavar="<block>/<n>")
    setter.add_argument(
        "--skip",
        action="append",
        default=[],
        metavar="<block>/<n>",
        help="a phase that does not apply to this repository",
    )
    args = parser.parse_args(argv)
    data = load_data()
    try:
        if args.command == SET:
            write_progress(args.root, data, args.phase, args.skip)
        else:
            stored, skipped = read_progress(args.root, data)
            print(status(data, read_style(args.root, data), stored, set(skipped)))
    except SetupError as error:
        print(" ".join(str(error).split()), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
