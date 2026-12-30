#!/usr/bin/env python3
"""pr-trace: a PR that touches a change folder names it in its body (INV-5, design.md D-9).

Body from $GITHUB_EVENT_PATH, paths from the test merge commit against its base parent; exit 1 on a miss.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

from tools.config_resolver import require

_ARCHIVE = re.compile(r"^openspec/changes/archive/([^/]+)/")
_FOLDER = re.compile(r"^openspec/changes/([^/]+)/")
_ARCHIVE_FOLDER = "archive"


def change_ids(paths: list[str]) -> list[str]:
    """Each change id touched, in first-seen order; an archive path counts as its id."""
    ids: list[str] = []
    for path in paths:
        m = _ARCHIVE.match(path) or _FOLDER.match(path)
        if m and m.group(1) != _ARCHIVE_FOLDER and m.group(1) not in ids:
            ids.append(m.group(1))
    return ids


def missing_traces(paths: list[str], body: str | None) -> list[str]:
    """The ids of touched change folders that the body names neither as openspec/changes/<id> nor by the
    path in the archive."""
    text = body or ""
    return [
        cid
        for cid in change_ids(paths)
        if not re.search(r"openspec/changes/(?:archive/)?" + re.escape(cid) + r"(?![\w.-])", text)
    ]


def changed_paths() -> list[str]:
    """The PR's own paths: HEAD is GitHub's test merge commit, its first parent the base tip.

    Diffing from the event's base sha counted develop's later commits, merged into the branch,
    as the PR's own (the #572 false failure).
    """
    out = subprocess.run(
        ["git", "diff", "--name-only", "HEAD^1", "HEAD"], check=True, capture_output=True, text=True
    )
    return out.stdout.splitlines()


def main() -> int:
    with open(require("GITHUB_EVENT_PATH"), encoding="utf-8") as fh:
        pr = json.load(fh)["pull_request"]
    missing = missing_traces(changed_paths(), pr.get("body"))
    for cid in missing:
        print(
            f"pr-trace: the PR body does not name the path of the change folder {cid}",
            file=sys.stderr,
        )
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
