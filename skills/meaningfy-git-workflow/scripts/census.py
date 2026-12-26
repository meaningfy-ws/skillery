"""`census.py`: `make branches`, the branch census (`branch-discipline` D-2, D-3).

`classify(state)` is a pure function from a `RepoState` to findings, in the order of the table in
`references/branch-lifecycle.md` ("Census findings"). `main` reads git through `branch_state` and
prints one line per finding, `<CODE> <ref> <detail>`, or `branches: clean`. It changes nothing.
Standard library only.
"""

import argparse
import os
import re
import socket
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from branch_state import GitError, RepoState, Worktree, fetch_prune, read
from worktree_claim import Claim, ClaimError, agent_at_work, is_live, pid_alive, read_claim

_WINDOWS = "nt"
BASES = ("develop", "main", "master", "releases")
PREFIXES = ("feature/", "release/", "hotfix/")
# The order of the table; STALE-CLAIM follows DIRTY.
CODE_ORDER = (
    "DUPLICATE",
    "PREFIX",
    "ARCHIVED",
    "TASK-MERGED",
    "ORPHAN",
    "UNPUSHED",
    "DIRTY",
    "STALE-CLAIM",
)
CLEAN = "branches: clean"
STALE = "branches: remote not read, results may be stale"


@dataclass(frozen=True)
class Finding:
    code: str
    ref: str
    detail: str

    def line(self) -> str:
        return f"{self.code} {self.ref} {self.detail}"


def epic_of(branch: str, ids: set[str]) -> str | None:
    """The id whose EPIC or task branch `branch` is: exactly `feature/<id>` or `feature/<id>-t<n>-<m>`.

    The match is exact per id, so `foo` never reads `feature/foo-bar` and `foo-bar` is never a task of `foo`.
    """
    if not branch.startswith("feature/"):
        return None
    rest = branch[len("feature/") :]
    for id_ in sorted(ids):
        if rest == id_ or re.fullmatch(re.escape(id_) + r"-t\d+-\d+", rest):
            return id_
    return None


def _worktree_epic(wt: Worktree, ids: set[str]) -> str | None:
    """The id a worktree belongs to: its folder `<id>` or child `<id>--t<n>-<m>` (the main checkout never)."""
    if wt.is_main:
        return None
    name = wt.name
    for id_ in sorted(ids):
        if name == id_ or re.fullmatch(re.escape(id_) + r"--t\d+-\d+", name):
            return id_
    return None


def _duplicates(state: RepoState) -> list[Finding]:
    found: list[Finding] = []
    for id_ in sorted(state.live_ids):
        epic = f"feature/{id_}"
        for b in sorted(state.branches):
            if b != epic and (b == id_ or b.endswith("/" + id_)):
                found.append(Finding("DUPLICATE", id_, b))
        mine = [w for w in state.worktrees if w.branch == epic or (not w.is_main and w.name == id_)]
        canonical = next((w for w in mine if w.branch == epic and w.name == id_), None) or (
            mine[0] if mine else None
        )
        for w in sorted(mine, key=lambda w: w.path):
            if w is not canonical:
                found.append(Finding("DUPLICATE", id_, f"worktree {w.path}"))
    return found


def _prefixes(state: RepoState) -> list[Finding]:
    return [
        Finding("PREFIX", b, "forbidden prefix")
        for b in sorted(state.branches)
        if b not in BASES and not b.startswith(PREFIXES)
    ]


def _archived(state: RepoState) -> list[Finding]:
    found = []
    for b in sorted(state.branches):
        id_ = epic_of(b, state.archived_ids)
        if id_:
            found.append(Finding("ARCHIVED", b, f"archived EPIC {id_}"))
    for w in sorted(state.worktrees, key=lambda w: w.path):
        id_ = _worktree_epic(w, state.archived_ids)
        if id_:
            found.append(Finding("ARCHIVED", w.name, f"worktree of archived EPIC {id_}"))
    return found


def _orphans(state: RepoState, reported: set[str]) -> list[Finding]:
    found = []
    for b in sorted(state.branches):
        if b in BASES or b in reported:
            continue
        if epic_of(b, state.live_ids) or b in state.pr_heads:
            continue
        if b.startswith(("release/", "hotfix/")) and b not in state.merged_into_main:
            continue
        found.append(Finding("ORPHAN", b, "no live EPIC, no open PR"))
    return found


def _task_merged(state: RepoState) -> list[Finding]:
    return [
        Finding("TASK-MERGED", b, "contained in its EPIC or develop")
        for b in sorted(state.merged_tasks)
    ]


def _unpushed(state: RepoState) -> list[Finding]:
    branches = sorted({w.branch for w in state.worktrees if w.branch})
    return [
        Finding("UNPUSHED", b, str(state.unique[b])) for b in branches if state.holds_unique_work(b)
    ]


def _dirty(state: RepoState) -> list[Finding]:
    return [
        Finding("DIRTY", w.path, "uncommitted changes")
        for w in sorted(state.worktrees, key=lambda w: w.path)
        if state.dirty.get(w.path)
    ]


def read_claims(state: RepoState) -> dict[str, Claim]:
    """Each worktree's claim by path; a worktree whose claim cannot be read (a ClaimError) has none."""
    claims: dict[str, Claim] = {}
    for w in state.worktrees:
        try:
            claim = read_claim(w.path)
        except ClaimError:
            continue
        if claim is not None:
            claims[w.path] = claim
    return claims


def _stale_claims(
    state: RepoState, claims: dict[str, Claim], host: str, alive: Callable[[int], bool]
) -> list[Finding]:
    return [
        Finding(
            "STALE-CLAIM",
            w.path,
            f"{claims[w.path].kind} {claims[w.path].holder} is dead, tree is dirty",
        )
        for w in sorted(state.worktrees, key=lambda w: w.path)
        if w.path in claims
        and state.dirty.get(w.path)
        and not is_live(
            claims[w.path], host, lambda p, w=w: alive(p) or agent_at_work(claims[w.path], w.path)
        )
    ]


def claimed_lines(claims: dict[str, Claim], now: float | None = None) -> list[str]:
    """`CLAIMED <worktree> <kind> <age>`: information for `--claims`, never a finding."""
    now = time.time() if now is None else now
    return [
        f"CLAIMED {path} {c.kind} {max(0, int(now - c.time))}s"
        for path, c in sorted(claims.items())
    ]


def classify(
    state: RepoState,
    claims: dict[str, Claim] | None = None,
    host: str | None = None,
    alive: Callable[[int], bool] = pid_alive,
) -> list[Finding]:
    """Findings in table order, then by ref. A branch already named by DUPLICATE, PREFIX, ARCHIVED or
    TASK-MERGED is not reported again as ORPHAN: one explanation per branch. `claims` (worktree path to
    its claim) adds STALE-CLAIM after DIRTY."""
    dup, pre, arch, task = (
        _duplicates(state),
        _prefixes(state),
        _archived(state),
        _task_merged(state),
    )
    reported = {f.ref for f in pre + arch + task} | {f.detail for f in dup}
    found = dup + pre + arch + task + _orphans(state, reported) + _unpushed(state) + _dirty(state)
    found += _stale_claims(state, claims or {}, host or socket.gethostname(), alive)
    return sorted(found, key=lambda f: (CODE_ORDER.index(f.code), f.ref, f.detail))


def render(findings: list[Finding]) -> list[str]:
    return [f.line() for f in findings] or [CLEAN]


def summary(findings: list[Finding]) -> str:
    return f"branches: {len(findings)} findings, run make branches" if findings else CLEAN


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report branch and worktree strays; changes nothing."
    )
    parser.add_argument("--repo", default=".", help="a checkout of the repository (default: cwd)")
    parser.add_argument(
        "--summary", action="store_true", help="print one line: clean, or the findings count"
    )
    parser.add_argument(
        "--claims", action="store_true", help="also print one CLAIMED line per claimed worktree"
    )
    args = parser.parse_args(argv)
    repo = Path(args.repo)
    fetched = fetch_prune(
        repo
    )  # remote-tracking refs only; a failure only makes results stale (D-3)
    try:
        state = read(repo)
    except GitError as exc:
        print(f"branches: git cannot be read: {exc}", file=sys.stderr)
        return 2
    if not (fetched and state.prs_read):
        print(STALE)
    claims = read_claims(state)
    findings = classify(state, claims)
    for line in [summary(findings)] if args.summary else render(findings):
        print(line)
    if args.claims and not args.summary:
        for line in claimed_lines(claims):
            print(line)
    return 0


if __name__ == "__main__":
    if os.name == _WINDOWS:  # a path may hold a character the Windows code page lacks
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
