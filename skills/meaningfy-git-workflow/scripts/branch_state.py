"""`branch_state.py`: the one reader of repository branch state (`branch-discipline` D-1, D-2).

`read(repo)` turns git into a `RepoState`; `holds_unique_work` is the safety predicate the census and
the close-out share: a branch holds unique work when it has a commit reachable from neither
`origin/<branch>` nor `origin/develop`. Reading writes nothing to git: no fetch, no ref change.
Standard library only.
"""

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

ARCHIVE_DIR = "archive"
_TASK_BRANCH = re.compile(r"^feature/(?P<id>.+)-t\d+-\d+$")
_DATE_PREFIX = re.compile(r"^\d{4}-\d{2}-\d{2}-(?P<id>.+)$")


class GitError(RuntimeError):
    """Git could not be read (not a repository, git missing)."""


@dataclass(frozen=True)
class Worktree:
    path: str
    branch: Optional[str]  # None when detached or bare
    is_main: bool = False

    @property
    def name(self) -> str:
        return Path(self.path).name


@dataclass
class RepoState:
    worktrees: list[Worktree] = field(default_factory=list)
    local_branches: set[str] = field(default_factory=set)
    remote_branches: set[str] = field(default_factory=set)  # names without `origin/`
    live_ids: set[str] = field(default_factory=set)
    archived_ids: set[str] = field(default_factory=set)
    pr_heads: set[str] = field(default_factory=set)
    prs_read: bool = True  # False when `gh pr list` failed: results may be stale
    unique: dict[str, int] = field(default_factory=dict)  # local branch -> commits on no origin ref
    dirty: dict[str, bool] = field(default_factory=dict)  # worktree path -> uncommitted changes
    merged_into_main: set[str] = field(default_factory=set)  # release/ and hotfix/ names merged
    merged_tasks: set[str] = field(
        default_factory=set
    )  # task branches contained in their EPIC or develop

    @property
    def branches(self) -> set[str]:
        return self.local_branches | self.remote_branches

    def holds_unique_work(self, branch: str) -> bool:
        return self.unique.get(branch, 0) > 0


PrReader = Callable[[Path], list[str]]


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
    except OSError as exc:
        raise GitError(f"git not runnable: {exc}") from exc
    if check and proc.returncode != 0:
        raise GitError(proc.stderr.strip() or f"git {' '.join(args)} failed")
    return proc


def _ref_exists(repo: Path, ref: str) -> bool:
    return (
        _git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", check=False).returncode
        == 0
    )


def parse_worktrees(porcelain: str) -> list[Worktree]:
    """Parse `git worktree list --porcelain`; the first entry is the main checkout."""
    found: list[Worktree] = []
    path: Optional[str] = None
    branch: Optional[str] = None
    for line in porcelain.splitlines() + [""]:
        if line.startswith("worktree "):
            path, branch = line[len("worktree ") :], None
        elif line.startswith("branch "):
            ref = line[len("branch ") :]
            branch = ref[len("refs/heads/") :] if ref.startswith("refs/heads/") else ref
        elif line == "" and path is not None:
            found.append(Worktree(path=path, branch=branch, is_main=not found))
            path, branch = None, None
    return found


def unique_commits(repo: Path, branch: str) -> int:
    """Commits of `branch` reachable from neither `origin/<branch>` nor `origin/develop`."""
    if not _ref_exists(repo, f"refs/heads/{branch}"):
        return 0
    args = ["rev-list", "--count", f"refs/heads/{branch}"]
    for other in (f"origin/{branch}", "origin/develop"):
        if _ref_exists(repo, f"refs/remotes/{other}"):
            args.append(f"^refs/remotes/{other}")
    return int(_git(repo, *args).stdout.strip() or 0)


def fetch_prune(repo: Path) -> bool:
    """`git fetch --prune --quiet origin`: refreshes remote-tracking refs only. False when it fails."""
    try:
        return _git(repo, "fetch", "--prune", "--quiet", "origin", check=False).returncode == 0
    except GitError:
        return False


def merged_task_branches(repo: Path, branches: set[str]) -> set[str]:
    """Task branches `feature/<id>-t<n>-<m>` whose tip is contained in `feature/<id>` or `develop`."""
    merged: set[str] = set()
    for name in branches:
        m = _TASK_BRANCH.match(name)
        if not m:
            continue
        local = f"refs/heads/{name}"
        tip = local if _ref_exists(repo, local) else f"refs/remotes/origin/{name}"
        parents = (
            f"refs/heads/feature/{m.group('id')}",
            f"refs/remotes/origin/feature/{m.group('id')}",
            "refs/heads/develop",
            "refs/remotes/origin/develop",
        )
        if any(
            _ref_exists(repo, p)
            and _git(repo, "merge-base", "--is-ancestor", tip, p, check=False).returncode == 0
            for p in parents
        ):
            merged.add(name)
    return merged


def holds_unique_work(repo: Path, branch: str) -> bool:
    """The safety predicate (I-3): the branch has a commit that exists nowhere else."""
    return unique_commits(repo, branch) > 0


def change_ids(repo: Path) -> tuple[set[str], set[str]]:
    """(live ids, archived ids) from `openspec/changes/`."""
    root = repo / "openspec" / "changes"
    live: set[str] = set()
    archived: set[str] = set()
    if root.is_dir():
        live = {p.name for p in root.iterdir() if p.is_dir() and p.name != ARCHIVE_DIR}
        arch = root / ARCHIVE_DIR
        if arch.is_dir():
            for p in arch.iterdir():
                m = _DATE_PREFIX.match(p.name)
                if p.is_dir() and m:
                    archived.add(m.group("id"))
    return live, archived


def gh_open_pr_heads(repo: Path) -> list[str]:
    """Heads of open PRs from `gh`; raises on any failure (`read` turns that into `prs_read=False`)."""
    proc = subprocess.run(
        ["gh", "pr", "list", "--state", "open", "--limit", "200", "--json", "headRefName"],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=30,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "gh pr list failed")
    return [row["headRefName"] for row in json.loads(proc.stdout)]


def _branch_names(repo: Path, prefix: str) -> set[str]:
    out = _git(repo, "for-each-ref", "--format=%(refname)", prefix).stdout.split()
    names = {r[len(prefix) :].lstrip("/") for r in out}
    names.discard("HEAD")
    return {n for n in names if n}


def read(repo: Path, pr_reader: Optional[PrReader] = None) -> RepoState:
    """Read the state of `repo` (any worktree of it). `pr_reader` is injectable; it fails soft."""
    repo = Path(repo)
    worktrees = parse_worktrees(_git(repo, "worktree", "list", "--porcelain").stdout)
    state = RepoState(worktrees=worktrees)
    state.local_branches = _branch_names(repo, "refs/heads")
    state.remote_branches = _branch_names(repo, "refs/remotes/origin")
    state.live_ids, state.archived_ids = change_ids(repo)
    try:
        state.pr_heads = set((pr_reader or gh_open_pr_heads)(repo))
    except Exception:  # noqa: BLE001 - fail soft: any reader failure reads as "not read"
        state.prs_read = False
    state.unique = {b: unique_commits(repo, b) for b in state.local_branches}
    for wt in worktrees:
        if Path(wt.path).is_dir():
            status = _git(Path(wt.path), "status", "--porcelain", check=False)
            state.dirty[wt.path] = status.returncode == 0 and bool(status.stdout.strip())
    state.merged_tasks = merged_task_branches(repo, state.branches)
    main_ref = next((r for r in ("origin/main", "main") if _ref_exists(repo, r)), None)
    if main_ref:
        for name in state.branches:
            if name.startswith(("release/", "hotfix/")):
                tip = f"origin/{name}" if name in state.remote_branches else name
                if (
                    _git(repo, "merge-base", "--is-ancestor", tip, main_ref, check=False).returncode
                    == 0
                ):
                    state.merged_into_main.add(name)
    return state
