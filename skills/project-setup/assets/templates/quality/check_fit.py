#!/usr/bin/env python3
"""Check that a development change keeps to its kind: it does not edit the architecture source.

    python3 scripts/quality/check_fit.py [BASE [CHANGE]]

The change is CHANGE, else the one the branch name gives (`feature/<id>`, `feature/<id>-t<n>-<m>`);
a detached checkout, as of a pull request in CI, takes the branch from GITHUB_HEAD_REF. With none, or no open `openspec/changes/<id>/proposal.md`, the check is silent. For a change of kind
development, each changed path under `architecture/` since the merge base of HEAD and BASE (default
origin/develop, else develop) is a failure, except the use cases, their table, the generated model
and, in a TINY or SMALL change, a model or other file declared as a ride-along. Exit codes: 0 passes, 1 failures (one line
each), 2 no known kind, or git cannot be read.
"""

import os
import re
import sys
from pathlib import Path

from check_test_integrity import Unreadable, default_base, git

PREFIX = "check-fit"
SOURCE = "architecture/"
MODULE = "architecture/modules/architecture/"
TABLES = MODULE + "examples/"
PAGES = MODULE + "pages/"
MODEL = "architecture/model/"
PASSES = (TABLES + "use-cases.csv", "architecture/use-cases/", MODEL + "generated/")
KINDS = ("architecture", "modelling", "development", "general")
DEVELOPMENT = "development"  # the one kind this check holds to its paths
FOLDER_SEPARATOR = "/"
BRANCH = re.compile(r"feature/([a-z0-9-]+?)(-t\d+-\d+)?")
SIZE = re.compile(r"\b(TINY|SMALL|MEDIUM|VERY LARGE|LARGE|HUGE)\b")


def section(text: str, title: str) -> str:
    """The lines under `## title`, up to the next heading of that level."""
    found = re.search(rf"^## {title}[ \t]*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return found.group(1) if found else ""


def ride_along(path: str, proposal: str) -> bool:
    """A TINY or SMALL change declares the file, by its path or its path below the model folder."""
    size = SIZE.search(section(proposal, "Appetite"))
    if not size or size.group(1) not in ("TINY", "SMALL"):
        return False
    names = {path, path.removeprefix(MODEL)}
    declared = "|".join(re.escape(name) for name in names)
    return (
        re.search(
            rf"^(?:- )?`(?:{declared})`: ride-along(?![\w-])",
            section(proposal, "What Changes"),
            re.MULTILINE,
        )
        is not None
    )


def failure(path: str, proposal: str) -> str | None:
    """The shape a changed path under architecture/ needs, or None when it passes."""
    if path.startswith(PASSES):
        return None
    # a records table or a page is never a ride-along
    in_records = path.startswith(PAGES) or (
        path.startswith(TABLES) and FOLDER_SEPARATOR not in path.removeprefix(TABLES)
    )
    if not in_records and ride_along(path, proposal):
        return None
    return "a modelling shape" if path.startswith(MODEL) else "an architecture shape"


def changed_paths(top: Path, base: str) -> list[str]:
    """The guard's: the diff since the merge base, untracked files included."""
    merge_base = git("-C", str(top), "merge-base", "HEAD", base).stdout.decode().strip()
    names = (
        git("-C", str(top), "diff", "--name-only", "--no-renames", "-z", merge_base).stdout
        + b"\0"
        + git("-C", str(top), "ls-files", "--others", "--exclude-standard", "-z").stdout
    )
    return sorted({name.decode() for name in names.split(b"\0") if name})


def run(base: str, change: str | None) -> int:
    if base.startswith("-"):
        raise Unreadable(f"cannot read: the base {base} is an option, not a branch or commit")
    top = Path(git("rev-parse", "--show-toplevel").stdout.decode().strip())
    if not change:
        current = git("branch", "--show-current").stdout.decode().strip()
        branch = BRANCH.fullmatch(current or os.environ.get("GITHUB_HEAD_REF", ""))
        change = branch.group(1) if branch else None
    path = top / "openspec/changes" / (change or "") / "proposal.md"
    if not change or not path.is_file():
        return 0
    proposal = re.sub(
        r"<!--.*?-->", "", path.read_text(encoding="utf-8", errors="replace"), flags=re.DOTALL
    )
    word = re.search(r"[A-Za-z]+", section(proposal, "Kind"))
    kind = word.group(0).lower() if word else None
    if kind not in KINDS:
        print(f"{PREFIX}: {change}: no known kind in proposal.md", file=sys.stderr)
        return 2
    if kind != DEVELOPMENT:
        return 0
    failed = 0
    for name in changed_paths(top, base):
        shape = failure(name, proposal) if name.startswith(SOURCE) else None
        if shape:
            print(f"{name}: needs {shape}: {change} is a development change")
            failed = 1
    return failed


def main(argv: list[str]) -> int:
    try:
        return run(argv[0] if argv else default_base(), argv[1] if len(argv) > 1 else None)
    except Unreadable as error:
        print(f"{PREFIX}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
