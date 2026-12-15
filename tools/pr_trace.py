#!/usr/bin/env python3
"""pr-trace: a PR that touches a change folder names it in its body (INV-5, design.md D-9).

Body from $GITHUB_EVENT_PATH, paths from `git diff --name-only <base>...HEAD`; exit 1 on a miss.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

_ARCHIVE = re.compile(r"^openspec/changes/archive/([^/]+)/")
_FOLDER = re.compile(r"^openspec/changes/([^/]+)/")


def change_ids(paths: list[str]) -> list[str]:
    """Each change id touched, in first-seen order; an archive path counts as its id."""
    ids: list[str] = []
    for path in paths:
        m = _ARCHIVE.match(path) or _FOLDER.match(path)
        if m and m.group(1) != "archive" and m.group(1) not in ids:
            ids.append(m.group(1))
    return ids


def missing_traces(paths: list[str], body: str | None) -> list[str]:
    """The ids of touched change folders that the body does not name as openspec/changes/<id>."""
    text = body or ""
    return [
        cid
        for cid in change_ids(paths)
        if not re.search(r"openspec/changes/" + re.escape(cid) + r"(?![\w.-])", text)
    ]


def changed_paths(base_sha: str) -> list[str]:
    out = subprocess.run(
        ["git", "diff", "--name-only", f"{base_sha}...HEAD"], check=True, capture_output=True, text=True
    )
    return out.stdout.splitlines()


def main() -> int:
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as fh:
        pr = json.load(fh)["pull_request"]
    missing = missing_traces(changed_paths(pr["base"]["sha"]), pr.get("body"))
    for cid in missing:
        print(f"pr-trace: the PR body does not name openspec/changes/{cid}", file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
