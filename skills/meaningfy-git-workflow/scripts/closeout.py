#!/usr/bin/env python3
"""`closeout.py <id>`: the close-out at archive (`branch-discipline` D-4, INV-3; `roadmap-lead` D-8).

Run on the main checkout after the archive PR has merged. It removes the worktrees `<id>` and
`<id>--t<n>-<m>`, deletes `feature/<id>` and `feature/<id>-t<n>-<m>` locally and on `origin`, and
prunes. `plan` is pure: with any hazard (the id not archived, the remote not read, a commit that
exists nowhere else, a dirty tree, another session's live claim, the cwd inside a target, a target
checked out in the main checkout) it plans nothing and names each reason. The run re-reads the state
and re-plans before each delete, so a commit or a claim made after the first plan stops it. A second
run finds nothing. Exit codes: 0 done or nothing to do, 1 refused, 2 usage or environment failure.
Standard library only.
"""

import argparse
import os
import re
import socket
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from branch_state import GitError, RepoState, Worktree, _git, _ref_exists, fetch_prune, read
from census import read_claims
from worktree_claim import (
    Claim,
    agent_at_work,
    caller_pid,
    caller_session,
    is_live,
    pid_alive,
    pid_started,
)

_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_WORKTREE, _LOCAL, _REMOTE = "worktree", "local", "remote"
ORDER = (_WORKTREE, _LOCAL, _REMOTE)
_WINDOWS = "nt"


@dataclass(frozen=True)
class Action:
    kind: str  # worktree | local | remote
    ref: str  # a worktree path or a branch name

    def line(self) -> str:
        if self.kind == _WORKTREE:
            return f"remove worktree {self.ref}"
        if self.kind == _LOCAL:
            return f"delete branch {self.ref}"
        return f"delete remote branch origin/{self.ref}"


@dataclass
class Plan:
    actions: list[Action] = field(default_factory=list)
    refusals: list[str] = field(default_factory=list)


def is_target_branch(cid: str, name: str, live_ids: set[str]) -> bool:
    """`feature/<id>` or a task branch `feature/<id>-t<n>-<m>` that is not itself a live EPIC's."""
    if name == f"feature/{cid}":
        return True
    m = re.fullmatch(rf"feature/({re.escape(cid)}-t\d+-\d+)", name)
    return bool(m) and m.group(1) not in live_ids


def is_target_worktree(cid: str, name: str) -> bool:
    return name == cid or re.fullmatch(rf"{re.escape(cid)}--t\d+-\d+", name) is not None


def _inside(cwd: str, path: str) -> bool:
    cwd, path = (
        os.path.normcase(cwd),
        os.path.normcase(path),
    )  # git prints `/` on Windows, Python `\`
    return cwd == path or cwd.startswith(path.rstrip(os.sep) + os.sep)


@dataclass(frozen=True)
class _Facts:
    """The facts of `plan` that the checks of one worktree read."""

    claims: dict[str, Claim]
    cwd: str
    caller_pid: int | None
    host: str
    alive: Callable[[int], bool]
    head_unmerged: dict[str, int]
    session: str | None


def _is_own(claim: Claim | None, facts: _Facts) -> bool:
    """Whether `claim` is the caller's: its process on this host, or its session."""
    caller_pid, session = facts.caller_pid, facts.session
    own = (
        caller_pid is not None
        and claim is not None
        and claim.pid == caller_pid
        and claim.host == facts.host  # a pid number is identity on this host only (F-3)
        and claim.started in (None, pid_started(caller_pid))
    )  # and for one process only (Windows)
    return own or (session is not None and claim is not None and claim.session == session)


def _tree_refusals(w: Worktree, dirty: bool | None, facts: _Facts) -> list[str]:
    """Why the target worktree `w` stops the close-out, in the order the checks run."""
    refusals: list[str] = []
    if dirty:
        refusals.append(f"DIRTY {w.path} has uncommitted changes")
    claim = facts.claims.get(w.path)
    own = _is_own(claim, facts)
    if (
        claim
        and not own
        and is_live(claim, facts.host, lambda p: facts.alive(p) or agent_at_work(claim, w.path))
    ):
        refusals.append(f"CLAIMED {w.path} held by {claim.holder} ({claim.kind})")
    n = facts.head_unmerged.get(w.path, 0)
    if w.branch is None and n:
        refusals.append(
            f"UNIQUE-WORK {w.path} detached HEAD has {n} commit{'s' if n > 1 else ''} not in origin/develop"
        )
    if _inside(facts.cwd, w.path):
        refusals.append(f"CWD {w.path} contains the current directory")
    return refusals


def _branch_refusals(state: RepoState, branches: set[str], remote_unmerged: set[str]) -> list[str]:
    """Why a target branch stops the close-out: local ones first, then those on `origin`."""
    refusals: list[str] = []
    for b in sorted(branches & state.local_branches):
        n = state.unique.get(b, 0)
        if n:
            refusals.append(
                f"UNIQUE-WORK {b} {n} commit{'s' if n > 1 else ''} on neither origin/{b} nor origin/develop"
            )
    for b in sorted(branches & state.remote_branches & remote_unmerged):
        refusals.append(f"UNMERGED origin/{b} is not contained in origin/develop")
    return refusals


def plan(
    cid: str,
    state: RepoState,
    *,
    claims: dict[str, Claim],
    remote_unmerged: set[str],
    cwd: str,
    caller_pid: int | None,
    host: str,
    alive: Callable[[int], bool] = pid_alive,
    fetched: bool = True,
    head_unmerged: dict[str, int] | None = None,
    session: str | None = None,
) -> Plan:
    """What the close-out of `cid` deletes, or why it deletes nothing. Pure: the facts are arguments.

    `head_unmerged` maps a worktree path to the commits of its HEAD not in `origin/develop`: a
    detached worktree (a rebase or bisect too) holds work no branch check sees (F-1). A worktree is a
    target on a target branch, or by name when detached; by name on another branch it is not (F-5)."""
    branches = {b for b in state.branches if is_target_branch(cid, b, state.live_ids)}
    trees = [
        w
        for w in state.worktrees
        if not w.is_main
        and (w.branch in branches or (w.branch is None and is_target_worktree(cid, w.name)))
    ]
    facts = _Facts(claims, cwd, caller_pid, host, alive, head_unmerged or {}, session)
    refusals: list[str] = []
    if not fetched:
        refusals.append("REMOTE-UNREAD origin could not be fetched")
    if cid in state.live_ids or cid not in state.archived_ids:
        refusals.append(f"NOT-ARCHIVED {cid} has no archive/<date>-{cid} folder or is still live")
    for w in state.worktrees:
        if w.is_main and w.branch in branches:
            refusals.append(f"CHECKED-OUT {w.path} {w.branch} is the main checkout's branch")
    for w in sorted(trees, key=lambda w: w.path):
        refusals += _tree_refusals(w, state.dirty.get(w.path), facts)
    refusals += _branch_refusals(state, branches, remote_unmerged)
    if refusals:
        return Plan(refusals=refusals)
    actions = [Action(_WORKTREE, w.path) for w in sorted(trees, key=lambda w: w.path)]
    actions += [Action(_LOCAL, b) for b in sorted(branches & state.local_branches)]
    actions += [Action(_REMOTE, b) for b in sorted(branches & state.remote_branches)]
    return Plan(actions=actions)


# --- reading and running --------------------------------------------------------------------------


def remote_unmerged(repo: Path, names: set[str]) -> set[str]:
    """Remote branches whose tip is not contained in `origin/develop` (all of them without it)."""
    if not _ref_exists(repo, "refs/remotes/origin/develop"):
        return set(names)
    return {
        n
        for n in names
        if _git(
            repo,
            "merge-base",
            "--is-ancestor",
            f"refs/remotes/origin/{n}",
            "refs/remotes/origin/develop",
            check=False,
        ).returncode
        != 0
    }


def _no_prs(_repo: Path) -> list[str]:
    return []


def worktree_heads(repo: Path) -> dict[str, str]:
    """Each worktree's HEAD commit by path, from `git worktree list --porcelain` (detached ones too)."""
    heads: dict[str, str] = {}
    path = None
    for line in _git(repo, "worktree", "list", "--porcelain").stdout.splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree ") :]
        elif line.startswith("HEAD ") and path is not None:
            heads[path] = line[len("HEAD ") :]
    return heads


def head_unmerged(repo: Path, heads: dict[str, str]) -> dict[str, int]:
    """Commits of each HEAD not contained in `origin/develop` (all of them without it)."""
    base = (
        ["^refs/remotes/origin/develop"] if _ref_exists(repo, "refs/remotes/origin/develop") else []
    )
    out: dict[str, int] = {}
    for path, sha in heads.items():
        r = _git(repo, "rev-list", "--count", sha, *base, check=False)
        out[path] = int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip().isdigit() else 1
    return out


def current_plan(repo: Path, cid: str, *, fetched: bool, cwd: str, pid: int | None) -> Plan:
    state = read(repo, _no_prs)
    remote = {b for b in state.remote_branches if is_target_branch(cid, b, state.live_ids)}
    heads = {
        p: s
        for p, s in worktree_heads(repo).items()
        if any(w.path == p and not w.is_main for w in state.worktrees)
    }
    return plan(
        cid,
        state,
        claims=read_claims(state),
        remote_unmerged=remote_unmerged(repo, remote),
        cwd=cwd,
        caller_pid=pid,
        host=socket.gethostname(),
        fetched=fetched,
        head_unmerged=head_unmerged(repo, heads),
        session=caller_session(),
    )


def execute(repo: Path, action: Action) -> None:
    if action.kind == _WORKTREE:
        _git(repo, "worktree", "remove", action.ref)
    elif action.kind == _LOCAL:
        _git(
            repo, "branch", "-D", action.ref
        )  # -D after plan's own check: a lagging develop makes -d refuse
    else:
        # Leased on the tip this plan read: a commit pushed since the fetch makes the push fail (F-4).
        sha = _git(repo, "rev-parse", f"refs/remotes/origin/{action.ref}").stdout.strip()
        _git(
            repo,
            "push",
            "--quiet",
            f"--force-with-lease=refs/heads/{action.ref}:{sha}",
            "origin",
            f":refs/heads/{action.ref}",
        )


def _between(_first: Plan) -> None:
    """A seam for the race test: runs after the first plan, before the first delete."""


def _show(first: Plan) -> int:
    """Print the first plan without deleting: its refusals on stderr, its actions on stdout."""
    for line in first.refusals:
        print(f"refused: {line}", file=sys.stderr)
    for a in first.actions:
        print(a.line())
    if first.actions:
        print("prune worktrees")
    return 1 if first.refusals else 0


def _delete(repo: Path, cid: str, *, cwd: str, pid: int | None) -> int:
    """Delete one planned thing at a time, then prune; a refusal on the way stops the run."""
    done = 0
    while True:  # re-read and re-plan before each delete (INV-3, the race)
        now = current_plan(repo, cid, fetched=True, cwd=cwd, pid=pid)
        if now.refusals:
            for line in now.refusals:
                print(f"refused: {line}", file=sys.stderr)
            print(f"close-out {cid}: stopped after {done} deletions", file=sys.stderr)
            return 1
        if not now.actions:
            break
        action = min(now.actions, key=lambda a: ORDER.index(a.kind))
        execute(repo, action)
        print(action.line())
        done += 1
    _git(repo, "worktree", "prune")
    print("prune worktrees")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Remove an archived EPIC's worktrees and branches."
    )
    parser.add_argument("id", help="the archived change id")
    parser.add_argument("--repo", default=".", help="the main checkout (default: cwd)")
    parser.add_argument("--dry-run", action="store_true", help="print the plan and delete nothing")
    args = parser.parse_args(argv)
    if not _ID.match(args.id):
        print(f"close-out: not a change id: {args.id!r}", file=sys.stderr)
        return 2
    repo, cwd = Path(args.repo).resolve(), str(Path.cwd().resolve())
    try:
        pid = caller_pid()
        fetched = fetch_prune(repo)
        first = current_plan(repo, args.id, fetched=fetched, cwd=cwd, pid=pid)
        if not first.refusals and not first.actions:
            print(f"close-out {args.id}: nothing to do")
            return 0
        if args.dry_run or first.refusals:
            return _show(first)
        _between(first)
        return _delete(repo, args.id, cwd=cwd, pid=pid)
    except (GitError, OSError) as exc:
        print(
            f"close-out: git failed: {str(exc).splitlines()[0] if str(exc) else exc}",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    if os.name == _WINDOWS:  # a path may hold a character the Windows code page lacks
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
