#!/usr/bin/env python3
"""Project the use cases into openspec/specs.

    python3 scripts/quality/project_specs.py ARCHITECTURE_DIR OPENSPEC_DIR [--check | --absorb CHANGE]

Each use-cases/<name>/spec.md is copied to specs/<name>/spec.md: one marker line holding the SHA-256
of the use case text, then that text unchanged. A copy holding text that neither the use case nor the
marker accounts for is never overwritten or removed. --check writes nothing. --absorb brings an
archived change back into the use cases and writes only in the folders that change's specs/ names.
Prints one line per folder it leaves unsettled, `copy: state: what to do`, and under --absorb one
`use case: removed <scenario id>` per id lost. Exit codes: 0 done, 1 a folder is refused, the change is
not archived or, under --check, a folder is not fresh, 2 a setup error (nothing written).

Standard library only.
"""
import csv
import hashlib
import re
import sys
from dataclasses import dataclass
from pathlib import Path

PREFIX = "project_specs"
TABLE = Path("modules/architecture/examples/use-cases.csv")
# the use case path as the marker and the table's `file` cells write it, whatever the arguments are
HOME = "architecture/use-cases/{}/spec.md"
MARKER = "<!-- generated from {} sha256:{}; edit the use case -->\n"
MARKER_LINE = re.compile(
    r"<!-- generated from architecture/use-cases/[^\n]+/spec\.md sha256:([0-9a-f]{64}); edit the use case -->\n")

ADVICE = {
    "missing": "run make specs-project",
    "stale": "run make specs-project",
    "orphan": "run make specs-project",
    "merged": "after an archive run make specs-absorb CHANGE=<id>; else move what you keep into the "
              "use case, delete the copy, run make specs-project",
    "new": "run make specs-absorb CHANGE=<id>, or move the file to architecture/use-cases/{name}/",
    "conflict": "both changed: move what you keep into the use case, delete the copy, run make specs-project",
    "foreign": "no use-cases.csv row names it; left as it is",
}
REFUSED = {"merged", "new", "conflict"}
SCENARIO_ID = re.compile(r"^#### Scenario: (UC-(?:W\d+|B\d+\.\d+)\.(?:MS|A\d+|E\d+[a-z]))(?!\S)", re.MULTILINE)
UC_HEADER = re.compile(r"^#+ (?:(?:Requirement|Scenario): )?UC-", re.MULTILINE)


class SetupError(Exception):
    """The projection cannot run: the message is the one line printed."""


@dataclass(frozen=True)
class Folder:
    """One folder name found on either side."""

    name: str
    source: str | None  # the use case text
    copy: str | None  # the copy's text without its marker line
    digest: str | None  # the digest its marker holds
    named: bool  # a use-cases.csv row names its use case file


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def state_of(folder: Folder) -> str:
    source, copy, digest = folder.source, folder.copy, folder.digest
    if copy is None:
        return "missing"
    if source is None:
        if digest:
            return "orphan" if sha256(copy) == digest else "conflict"
        return "new" if folder.named else "foreign"
    if copy == source:
        return "fresh" if digest == sha256(source) else "stale"
    if digest == sha256(copy):
        return "stale"
    return "merged" if digest == sha256(source) else "conflict"


def read(path: Path) -> str | None:
    """The text with universal newlines; None when there is no file."""
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError) as error:
        raise SetupError(f"cannot read {path}") from error


def named_files(table: Path) -> set[str]:
    text = read(table)
    if text is None:
        return set()
    return {row.get("file") for row in csv.DictReader(text.removeprefix("\ufeff").splitlines())}


def load(architecture: Path, openspec: Path) -> list[Folder]:
    """Every folder of either side, all read before anything is written."""
    use_cases, specs = architecture / "use-cases", openspec / "specs"
    named = named_files(architecture / TABLE)
    names = {path.parent.name for root in (use_cases, specs) for path in root.glob("*/spec.md")}
    folders = []
    for name in sorted(names):
        source = read(use_cases / name / "spec.md")
        copy = read(specs / name / "spec.md")
        marker = MARKER_LINE.match(copy) if copy is not None else None
        if marker:
            copy = copy[marker.end():]
        folders.append(Folder(name, source, copy, marker[1] if marker else None, HOME.format(name) in named))
    return folders


def write_copy(path: Path, name: str, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(MARKER.format(HOME.format(name), sha256(text)) + text, encoding="utf-8", newline="\n")


def remove_copy(path: Path) -> None:
    path.unlink()
    if not any(path.parent.iterdir()):
        path.parent.rmdir()


def report(copy: Path, folder: Folder, state: str) -> None:
    print(f"{copy}: {state}: {ADVICE[state].format(name=folder.name)}")


def project(architecture: Path, openspec: Path) -> int:
    status = 0
    for folder in load(architecture, openspec):
        copy = openspec / "specs" / folder.name / "spec.md"
        state = state_of(folder)
        if state in ("missing", "stale"):
            write_copy(copy, folder.name, folder.source)
        elif state == "orphan":
            remove_copy(copy)
        elif state != "fresh":
            report(copy, folder, state)
            status = max(status, int(state in REFUSED))
    return status


def check(architecture: Path, openspec: Path) -> int:
    """Report every folder that is not fresh and write nothing; a foreign spec is only a note."""
    status = 0
    for folder in load(architecture, openspec):
        state = state_of(folder)
        if state != "fresh":
            report(openspec / "specs" / folder.name / "spec.md", folder, state)
            status = max(status, int(state != "foreign"))
    return status


def changed_specs(openspec: Path, change: str) -> set[str] | None:
    """The folders in an archived change's specs/; None when the change is not archived."""
    if (openspec / "changes" / change).exists():
        return None
    dated = re.compile(r"\d{4}-\d{2}-\d{2}-" + re.escape(change))
    archives = [path for path in (openspec / "changes" / "archive").glob("*") if dated.fullmatch(path.name)]
    if not archives:
        return None
    return {path.parent.name for archive in archives for path in archive.glob("specs/*/spec.md")}


def take(architecture: Path, copy: Path, folder: Folder) -> None:
    """Write a copy's text to its use case, then the copy; print each scenario id the use case loses."""
    use_case = architecture / "use-cases" / folder.name / "spec.md"
    kept = set(SCENARIO_ID.findall(folder.copy))
    for lost in SCENARIO_ID.findall(folder.source or ""):
        if lost not in kept:
            print(f"{use_case}: removed {lost}")
    use_case.parent.mkdir(parents=True, exist_ok=True)
    use_case.write_text(folder.copy, encoding="utf-8", newline="\n")
    write_copy(copy, folder.name, folder.copy)


def absorb(architecture: Path, openspec: Path, change: str) -> int:
    """Bring an archived change into its use cases; write only in the folders that change names."""
    if not change:
        print("specs-absorb: give CHANGE=<change id>", file=sys.stderr)
        return 2
    changed = changed_specs(openspec, change)
    if changed is None:
        print(f"specs-absorb: {change} is not archived; nothing written", file=sys.stderr)
        return 1
    status = 0
    for folder in load(architecture, openspec):
        copy = openspec / "specs" / folder.name / "spec.md"
        state = state_of(folder)
        ours = folder.name in changed
        if state == "fresh":
            continue
        if ours and state in ("merged", "new"):
            take(architecture, copy, folder)
        elif ours and state in ("missing", "stale"):
            write_copy(copy, folder.name, folder.source)
        elif ours and state == "orphan":
            remove_copy(copy)
        else:
            report(copy, folder, state)
            unnamed_use_case = ours and state == "foreign" and UC_HEADER.search(folder.copy)
            status = max(status, int(state in REFUSED or bool(unnamed_use_case)))
    return status


def main(argv: list[str]) -> int:
    mode = argv[3:]
    if len(argv) < 3 or not (mode in ([], ["--check"]) or (len(mode) == 2 and mode[0] == "--absorb")):
        print(f"usage: {Path(argv[0]).name} ARCHITECTURE_DIR OPENSPEC_DIR [--check | --absorb CHANGE]",
              file=sys.stderr)
        return 2
    architecture, openspec = Path(argv[1]), Path(argv[2])
    try:
        if not mode:
            return project(architecture, openspec)
        if mode == ["--check"]:
            return check(architecture, openspec)
        return absorb(architecture, openspec, mode[1])
    except SetupError as error:
        print(f"{PREFIX}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
