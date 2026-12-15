#!/usr/bin/env python3
"""The one definition of a valid hand-over note (epic-delivery, D-1, D-12).

Usage: check-handover.py <change-dir>

Prints one problem per line. Exit 0: the note is valid; 1: problems found; 2: usage error or an
unreadable change folder. Standard library only; tests and hooks import this file by path.
"""

import re
import sys
from pathlib import Path

HEADINGS = ["Done", "Decided since the PLAN", "Open", "Next", "Prompt"]


def headings(text: str) -> list[str]:
    return re.findall(r"^## (.+?)\s*$", text, flags=re.M)


def section(text: str, name: str) -> str:
    m = re.search(rf"^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    return m.group(1) if m else ""


def _starts_with_accept(next_section: str) -> bool:
    """The last stage's note names the acceptance instead of a task (D-12 a)."""
    first = next((line.strip() for line in next_section.splitlines() if line.strip()), "")
    return first.startswith("Accept")


def check_handover(change_dir: Path) -> list[str]:
    """Return the problems of the change's hand-over note; empty means it is valid.

    Raises OSError when `tasks.md` or `design.md` cannot be read.
    """
    note = change_dir / "handover.md"
    if not note.is_file():
        return [f"missing hand-over note: {note}"]
    text = note.read_text()
    problems = []
    if headings(text) != HEADINGS:
        problems.append(f"headings {headings(text)} are not {HEADINGS}")
    task_ids = set(re.findall(r"^- \[[ x]\] (\d+\.\d+)\b", (change_dir / "tasks.md").read_text(), re.M))
    next_section = section(text, "Next")
    named = re.findall(r"\btask (\d+\.\d+)\b", next_section)
    if not _starts_with_accept(next_section) and (not named or not set(named) <= task_ids):
        problems.append(f"Next names no existing task: {named}")
    if f"openspec/changes/{change_dir.name}" not in section(text, "Prompt"):
        problems.append("Prompt does not name the change folder")
    design = (change_dir / "design.md").read_text()
    for d in sorted(set(re.findall(r"\bD-\d+\b", text))):
        if f"**{d} " not in design:
            problems.append(f"{d} is not in design.md")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: check-handover.py <change-dir>", file=sys.stderr)
        return 2
    change_dir = Path(argv[0])
    if not change_dir.is_dir():
        print(f"not a change folder: {change_dir}", file=sys.stderr)
        return 2
    try:
        problems = check_handover(change_dir)
    except OSError as err:
        print(f"cannot read {change_dir}: {err}", file=sys.stderr)
        return 2
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
