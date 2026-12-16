#!/usr/bin/env python3
"""migration-facts: a migrated change keeps every fact of its base (INV-2, design.md D-9).

`migration_facts.py <id> <base-ref>` compares openspec/changes/<id> at <base-ref> with the working
tree, prints the checklist and exits 1 when a defined id, a task id, a checkbox state or a no-go is
lost. For a parked change only the proposal is checked. It only reads.
"""
from __future__ import annotations

import re
import subprocess
import sys

FILES = ("proposal.md", "design.md", "tasks.md", "evidence/decisions-log.md")
_LOG = "evidence/decisions-log.md"
_ID = r"(?:DEC|D|RISK|INV)-\d+"
_DEFS = (
    re.compile(rf"\*\*({_ID})\*\*"),
    re.compile(rf"^#{{1,6}}\s+({_ID})\b", re.M),
    re.compile(rf"^\|\s*({_ID})\s*\|", re.M),
)
_LOG_ID = re.compile(rf"^[^·\n]*·\s*({_ID})\s*·", re.M)
_TASK = re.compile(r"^\s*- \[([ xX])\]\s+(\d+(?:\.\d+)*)\b", re.M)
_PARKED = re.compile(r"^\*\*Parked:\*\*", re.M)


def defined_ids(files: dict[str, str]) -> set[str]:
    """Ids defined in the files: bold, heading or table-first-cell, or the id field of a log line."""
    found: set[str] = set()
    for name, text in files.items():
        for rx in _DEFS:
            found.update(rx.findall(text))
        if name == _LOG:
            found.update(_LOG_ID.findall(text))
    return found


def tasks(files: dict[str, str]) -> dict[str, bool]:
    """Task id -> checked."""
    return {m.group(2): m.group(1) != " " for m in _TASK.finditer(files.get("tasks.md", ""))}


def _norm(text: str) -> str:
    return " ".join(text.split())


def no_gos(files: dict[str, str]) -> list[str]:
    """The bullets under a `No-gos` heading of the proposal, wrapped lines joined."""
    items: list[str] = []
    in_section = False
    for line in files.get("proposal.md", "").splitlines():
        if line.startswith("#"):
            in_section = "no-go" in line.lower()
            continue
        if not in_section or line.strip() == "---":
            continue
        if line.lstrip().startswith(("- ", "* ")):
            items.append(line.strip()[2:])
        elif line.strip() and items:
            items[-1] += " " + line.strip()
    return [_norm(i) for i in items]


def is_parked(files: dict[str, str]) -> bool:
    return bool(_PARKED.search(files.get("proposal.md", "")))


def check(base: dict[str, str], new: dict[str, str]) -> list[str]:
    """The losses of `new` against `base`; both map a path under the change folder to its text."""
    parked = is_parked(new)
    if parked:
        base = {k: v for k, v in base.items() if k == "proposal.md"}
        new = {k: v for k, v in new.items() if k in ("proposal.md", _LOG)}
    losses = [f"lost id {i}" for i in sorted(defined_ids(base) - defined_ids(new))]
    if not parked:
        now = tasks(new)
        for tid, done in tasks(base).items():
            if tid not in now:
                losses.append(f"lost task {tid}")
            elif now[tid] != done:
                losses.append(f"task {tid} checkbox changed: {'checked' if done else 'open'} -> "
                              f"{'checked' if now[tid] else 'open'}")
    kept = no_gos(new)
    kept_text = _norm(" ".join(new.values()))
    losses += [f"lost no-go: {g}" for g in no_gos(base) if g not in kept and g not in kept_text]
    return losses


def render(change: str, base_ref: str, losses: list[str], parked: bool, base_sha: str = "") -> str:
    lines = [f"# Fact checklist: {change}", f"Base: {base_ref}" + (f" ({base_sha})" if base_sha else "")]
    if parked:
        lines.append(f"Parked: proposal checked only; the dropped PLAN is at commit {base_sha or base_ref}.")
    lines += [f"- [ ] {x}" for x in losses] or ["- [x] every id, task, checkbox and no-go is kept"]
    return "\n".join(lines) + "\n"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def _read_base(change: str, ref: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for name in FILES:
        try:
            out[name] = _git("show", f"{ref}:openspec/changes/{change}/{name}")
        except subprocess.CalledProcessError:
            pass
    return out


def _read_tree(change: str) -> dict[str, str]:
    root = _git("rev-parse", "--show-toplevel").strip()
    out: dict[str, str] = {}
    for name in FILES:
        try:
            with open(f"{root}/openspec/changes/{change}/{name}", encoding="utf-8") as fh:
                out[name] = fh.read()
        except FileNotFoundError:
            pass
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: migration_facts.py <change-id> <base-ref>", file=sys.stderr)
        return 2
    change, ref = argv
    base, new = _read_base(change, ref), _read_tree(change)
    if not base:
        print(f"no files of {change} at {ref}", file=sys.stderr)
        return 2
    losses = check(base, new)
    sha = _git("rev-parse", "--short", ref).strip()
    sys.stdout.write(render(change, ref, losses, is_parked(new), sha))
    return 1 if losses else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
