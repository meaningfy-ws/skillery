"""Adversarial tests of the branch scripts after their cleaning (`own-code-shipped-scripts` stage 9).

INV-1: `closeout.py` and `census.py` decide, print and delete as before. `plan` and `main` are each
compared with their rule written out here a second time, over generated facts; the census is asked
which worktree each stale-claim question names. INV-2: the three scripts import the standard
library and their own folder only. INV-3: the two command lines keep their arguments. The security
cases run `closeout.py` on real temporary repositories: no git is mocked, nothing reaches a shell.
"""

import ast
import contextlib
import io
import os
import random
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple
from unittest import mock

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests import test_branch_closeout_adversarial as real
from tests.test_branch_census import census, state, wt
from tests.test_branch_closeout import DEAD, HOST, OTHER, OWN, Claim, RepoState, Worktree, alive, co

SCRIPTS = real.SCRIPTS
CLAIMS = sys.modules[Claim.__module__]  # `worktree_claim`, whose `is_live` reads `pid_started`
STARTED = {OWN: 5, OTHER: 6}  # the start time of each running process, as `pid_started` gives it
KINDS = ("worktree", "local", "remote")
repo = real.repo  # the fixture: a checkout with a bare remote and the merged, archived EPIC `x`

rare = st.sampled_from([False] * 5 + [True])
count = st.sampled_from([0] * 6 + [1, 2])

# --- `plan` against its rule, written out a second time (INV-1) -----------------------------------

TREES = [
    ("/r/.worktrees/x", "feature/x"),
    ("/r/.worktrees/x--t1-1", "feature/x-t1-1"),
    ("/r/.worktrees/x--t2-1", None),
    ("/elsewhere/odd", "feature/x-t3-1"),
    ("/r/.worktrees/x--t9-9", "feature/y"),
    ("/r/.worktrees/xx", None),
    ("/r/.worktrees/x--t1-10", "feature/x-t1-10"),
]
BRANCHES = [
    "feature/x",
    "feature/x-t1-1",
    "feature/x-t3-1",
    "feature/x-t1-10",
    "feature/x-t2",
    "feature/xy",
    "feature/y",
    "develop",
]
CWDS = ["/r", "/elsewhere", "/r/.worktrees/x/sub", "/r/.worktrees/x--t1-1", "/r/.worktrees/x--t1"]
claims_of = st.builds(
    Claim,
    kind=st.sampled_from(["stage", "build"]),
    holder=st.sampled_from(["bot", "ana"]),
    pid=st.sampled_from([None, OWN, OTHER, DEAD, DEAD]),
    host=st.sampled_from([HOST, HOST, HOST, "far"]),
    time=st.just(0.0),
    started=st.sampled_from([None, None, 5, 6, 7]),
    session=st.sampled_from([None, None, "s1", "s2"]),
)


@dataclass(frozen=True)
class Case:
    state: RepoState
    claims: dict
    kw: dict  # the other keyword arguments of `plan`
    at_work: frozenset  # the worktrees in which an agent is at work


@st.composite
def cases(draw) -> Case:
    trees = [
        Worktree(path, draw(st.sampled_from([branch, branch, branch, None, "feature/x"])))
        for path, branch in draw(st.lists(st.sampled_from(TREES), unique=True, max_size=4))
    ]
    main = Worktree("/r", draw(st.sampled_from(["develop"] * 5 + ["feature/x", None])), True)
    wts = list(draw(st.permutations([main, *trees])))
    local = set(draw(st.lists(st.sampled_from(BRANCHES), unique=True)))
    local |= {w.branch for w in trees if w.branch}
    s = RepoState(
        worktrees=wts,
        local_branches=local,
        remote_branches=set(draw(st.lists(st.sampled_from(BRANCHES), unique=True))),
        live_ids={"y"} | ({"x"} if draw(rare) else set()) | ({"x-t3-1"} if draw(rare) else set()),
        archived_ids=set() if draw(rare) else {"x"},
    )
    s.unique = {b: draw(count) for b in sorted(local)}
    s.dirty = {w.path: draw(rare) for w in wts}
    kw = {
        "remote_unmerged": set(draw(st.lists(st.sampled_from(BRANCHES), max_size=1))),
        "cwd": draw(st.sampled_from(CWDS)),
        "caller_pid": draw(st.sampled_from([None, OWN, OTHER])),
        "host": draw(st.sampled_from([HOST] * 5 + ["far"])),
        "fetched": not draw(rare),
        "head_unmerged": draw(st.none() | st.fixed_dictionaries({w.path: count for w in wts})),
        "session": draw(st.sampled_from([None, None, "s1"])),
    }
    claims = {w.path: draw(claims_of) for w in wts if draw(st.booleans())}
    at_work = draw(st.frozensets(st.sampled_from([w.path for w in wts])))
    return Case(s, claims, kw, at_work)


def _many(n: int) -> str:
    return f"{n} commit{'s' if n > 1 else ''}"


def _is_own(claim: Claim, kw: dict) -> bool:
    by_process = (
        kw["caller_pid"] is not None
        and claim.pid == kw["caller_pid"]
        and claim.host == kw["host"]
        and claim.started in (None, STARTED.get(kw["caller_pid"]))
    )
    return by_process or (kw["session"] is not None and claim.session == kw["session"])


def _is_held(claim: Claim, path: str, case: Case, asked: list) -> bool:
    """Whether the claim is live; the question about an agent at work is asked last and noted."""
    if claim.host != case.kw["host"] or claim.pid is None:
        return True
    if claim.started is not None and STARTED.get(claim.pid) not in (None, claim.started):
        return False
    if alive(claim.pid):
        return True
    asked.append((claim.holder, path))
    return path in case.at_work


def _tree_reasons(w: Worktree, case: Case, asked: list) -> list[str]:
    reasons = []
    if case.state.dirty.get(w.path):
        reasons.append(f"DIRTY {w.path} has uncommitted changes")
    claim = case.claims.get(w.path)
    if claim and not _is_own(claim, case.kw) and _is_held(claim, w.path, case, asked):
        reasons.append(f"CLAIMED {w.path} held by {claim.holder} ({claim.kind})")
    n = (case.kw["head_unmerged"] or {}).get(w.path, 0)
    if w.branch is None and n:
        reasons.append(f"UNIQUE-WORK {w.path} detached HEAD has {_many(n)} not in origin/develop")
    if case.kw["cwd"] == w.path or case.kw["cwd"].startswith(w.path + "/"):
        reasons.append(f"CWD {w.path} contains the current directory")
    return reasons


def _targets(s: RepoState) -> tuple[set[str], list[Worktree]]:
    """The branches and the worktrees of the EPIC `x`, the worktrees in path order."""
    tasks = {
        b for b in s.branches if re.fullmatch(r"feature/x-t\d+-\d+", b) and b[8:] not in s.live_ids
    }
    branches = tasks | ({"feature/x"} & s.branches)
    trees = [
        w
        for w in s.worktrees
        if not w.is_main
        and (
            w.branch in branches
            or (w.branch is None and re.fullmatch(r"x(--t\d+-\d+)?", Path(w.path).name))
        )
    ]
    return branches, sorted(trees, key=lambda w: w.path)


def expected(case: Case) -> tuple[list[str], list[str], list]:
    """The refusals, the action lines and the questions asked, by the close-out's rule."""
    s, asked = case.state, []
    branches, trees = _targets(s)
    local, remote = sorted(branches & s.local_branches), sorted(branches & s.remote_branches)
    reasons = [] if case.kw["fetched"] else ["REMOTE-UNREAD origin could not be fetched"]
    if "x" in s.live_ids or "x" not in s.archived_ids:
        reasons.append("NOT-ARCHIVED x has no archive/<date>-x folder or is still live")
    reasons += [
        f"CHECKED-OUT {w.path} {w.branch} is the main checkout's branch"
        for w in s.worktrees
        if w.is_main and w.branch in branches
    ]
    for w in trees:
        reasons += _tree_reasons(w, case, asked)
    reasons += [
        f"UNIQUE-WORK {b} {_many(s.unique[b])} on neither origin/{b} nor origin/develop"
        for b in local
        if s.unique.get(b)
    ]
    reasons += [
        f"UNMERGED origin/{b} is not contained in origin/develop"
        for b in remote
        if b in case.kw["remote_unmerged"]
    ]
    actions = [f"remove worktree {w.path}" for w in trees]
    actions += [f"delete branch {b}" for b in local]
    actions += [f"delete remote branch origin/{b}" for b in remote]
    return reasons, ([] if reasons else actions), asked


@settings(max_examples=400, deadline=None)
@given(cases())
def test_plan_refuses_and_plans_as_its_rule_written_out_a_second_time(case):
    """INV-1: the same refusals, in text and order, the same actions, and the same questions asked."""
    asked = []

    def at_work(claim, path) -> bool:
        asked.append((claim.holder, path))
        return path in case.at_work

    with (
        mock.patch.object(co, "agent_at_work", at_work),
        mock.patch.object(co, "pid_started", STARTED.get),
        mock.patch.object(CLAIMS, "pid_started", STARTED.get),
    ):
        p = co.plan("x", case.state, claims=case.claims, alive=alive, **case.kw)
    reasons, actions, questions = expected(case)
    assert p.refusals == reasons
    assert [a.line() for a in p.actions] == actions
    assert asked == questions


# --- `main` against its rule, with its plans given (INV-1) ----------------------------------------

ACTIONS = [
    co.Action("worktree", "/w/a"),
    co.Action("worktree", "/w/b"),
    co.Action("local", "feature/x"),
    co.Action("local", "feature/x-t1-1"),
    co.Action("remote", "feature/x"),
    co.Action("remote", "feature/x-t1-1"),
]
ERRORS = [
    co.GitError("fatal: first\nsecond line"),
    co.GitError(""),
    OSError("disk gone"),
    co.GitError("\nonly a second line"),
]
LATE = co.Plan(refusals=["DIRTY /w/a has uncommitted changes", "CLAIMED /w/a held by bot (stage)"])


@dataclass(frozen=True)
class Run:
    """One run of `main`: what there is to delete and what goes wrong on the way."""

    actions: list  # what the first plan holds
    dry: bool
    fetched: bool
    late: object = None  # a refusing plan, or an error, in place of the plan read number `late_at`
    late_at: int = 0
    broken: int | None = None  # the number of the delete that fails, with `error`
    error: Exception | None = None
    prune_error: Exception | None = None
    seed: int = 0  # of the order in which each plan lists what is left


runs = st.builds(
    Run,
    actions=st.lists(st.sampled_from(ACTIONS), unique=True),
    dry=rare,
    fetched=st.booleans(),
    late=st.sampled_from([None, None, None, LATE, *ERRORS]),
    late_at=st.integers(0, 4),
    broken=st.sampled_from([None, None, 0, 1, 3]),
    error=st.sampled_from(ERRORS),
    prune_error=st.sampled_from([None, None, None, *ERRORS]),
    seed=st.integers(0, 50),
)


class World:
    """What `main` reads and changes, in place of git: it lists what is left in any order."""

    def __init__(self, run: Run):
        self.run, self.left = run, list(run.actions)
        self.order = random.Random(run.seed)
        self.shown: list = []  # the actions of each plan read, None for the refusing plan
        self.fetched: list[bool] = []
        self.deleted: list[str] = []
        self.git: list[tuple] = []

    def plan(self, _repo, _cid, *, fetched, cwd, pid):
        self.fetched.append(fetched)
        if self.run.late is not None and len(self.fetched) - 1 == self.run.late_at:
            if isinstance(self.run.late, Exception):
                raise self.run.late
            self.shown.append(None)
            return self.run.late
        self.shown.append(self.order.sample(self.left, len(self.left)))
        return co.Plan(actions=self.shown[-1])

    def execute(self, _repo, action):
        if len(self.deleted) == self.run.broken:
            raise self.run.error
        self.deleted.append(action.line())
        self.left.remove(action)

    def prune(self, _repo, *args):
        self.git.append(args)
        if self.run.prune_error is not None:
            raise self.run.prune_error

    def main(self) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.multiple(
                co,
                caller_pid=lambda: None,
                fetch_prune=lambda repo: self.run.fetched,
                current_plan=self.plan,
                execute=self.execute,
                _git=self.prune,
            ),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = co.main(["x", "--dry-run"] if self.run.dry else ["x"])
        return code, out.getvalue(), err.getvalue()


class Outcome(NamedTuple):
    code: int
    deleted: list[str]  # the line of each thing deleted, in order
    stdout: list[str]
    stderr: str
    pruned: bool = False


def _failed(deleted: list[str], error: Exception, pruned: bool = False) -> Outcome:
    first = str(error).splitlines()[0] if str(error) else ""
    return Outcome(2, deleted, deleted, f"close-out: git failed: {first}\n", pruned)


def _refused(deleted: list[str] | None = None) -> str:
    counted = [] if deleted is None else [f"close-out x: stopped after {len(deleted)} deletions"]
    return "".join(f"{line}\n" for line in [*(f"refused: {r}" for r in LATE.refusals), *counted])


def _first_plan(run: Run, shown: list) -> Outcome | None:
    """The outcome when the run ends at its first plan; None when it goes on to delete."""
    late = run.late if run.late_at == 0 else None
    if isinstance(late, Exception):
        return _failed([], late)
    if late is not None:
        return Outcome(1, [], [], _refused())
    if not run.actions:
        return Outcome(0, [], ["close-out x: nothing to do"], "")
    if run.dry:
        return Outcome(0, [], [*(a.line() for a in shown[0]), "prune worktrees"], "")
    return None


def outcome(run: Run, shown: list) -> Outcome:
    """What `main` returns, deletes and prints: one delete per plan read, worktrees first, then
    local branches, then remote ones, the first listed of its kind; then the prune."""
    ended = _first_plan(run, shown)
    if ended is not None:
        return ended
    deleted: list[str] = []
    for read in range(1, len(run.actions) + 2):
        if run.late is not None and read == run.late_at:
            if isinstance(run.late, Exception):
                return _failed(deleted, run.late)
            return Outcome(1, deleted, deleted, _refused(deleted))
        if len(deleted) == len(run.actions):
            break
        if len(deleted) == run.broken:
            return _failed(deleted, run.error)
        deleted.append(min(shown[read], key=lambda a: KINDS.index(a.kind)).line())
    if run.prune_error is not None:
        return _failed(deleted, run.prune_error, pruned=True)
    return Outcome(0, deleted, [*deleted, "prune worktrees"], "", pruned=True)


@settings(max_examples=400, deadline=None)
@given(runs)
def test_main_deletes_prints_and_returns_as_its_rule_written_out_a_second_time(run):
    """INV-1: the same deletions in the same order, the same two streams, the same exit code."""
    world = World(run)
    code, stdout, stderr = world.main()
    want = outcome(run, world.shown)
    assert (code, stdout, stderr) == (
        want.code,
        "".join(f"{x}\n" for x in want.stdout),
        want.stderr,
    )
    assert world.deleted == want.deleted
    assert world.git == ([("worktree", "prune")] if want.pruned else [])
    assert world.fetched == [run.fetched] + [True] * (len(world.fetched) - 1)


W, L, R = ACTIONS[0], ACTIONS[2], ACTIONS[4]


def test_a_delete_that_fails_midway_stops_there_and_exits_2():
    """The reduced case of a git failure midway: what was deleted stays printed, nothing follows."""
    world = World(Run([R, L, W], dry=False, fetched=True, broken=1, error=ERRORS[0]))
    assert world.main() == (2, "remove worktree /w/a\n", "close-out: git failed: fatal: first\n")
    assert (world.deleted, world.git) == (["remove worktree /w/a"], [])
    assert world.left == [R, L]


def test_a_prune_that_fails_exits_2_after_every_delete_and_prints_no_prune_line():
    world = World(Run([L, W], dry=False, fetched=True, prune_error=ERRORS[2]))
    assert world.main() == (
        2,
        "remove worktree /w/a\ndelete branch feature/x\n",
        "close-out: git failed: disk gone\n",
    )
    assert (world.left, world.git) == ([], [("worktree", "prune")])


# --- `census.py`: which worktree each stale-claim question names (INV-1, `B023`) -------------------


@settings(max_examples=200, deadline=None)
@given(
    rows=st.lists(st.tuples(st.booleans(), st.booleans(), st.booleans()), min_size=1, max_size=5),
    order=st.randoms(use_true_random=False),
)
def test_stale_claim_asks_each_dead_holder_of_a_dirty_tree_about_its_own_worktree(rows, order):
    """A row is one claimed worktree: its tree dirty, its holder running, an agent at work in it."""
    trees = [wt(f"w{i}", f"feature/w{i}") for i in range(len(rows))]
    facts = dict(zip((t.path for t in trees), rows, strict=True))
    s = state([t.branch for t in trees], live=[f"w{i}" for i in range(len(rows))])
    s.worktrees += order.sample(trees, len(trees))
    s.dirty = {path: dirty for path, (dirty, _, _) in facts.items()}
    claims = {
        t.path: Claim(kind="build", holder=f"holder-{i}", pid=i + 1, host=HOST, time=0.0)
        for i, t in enumerate(trees)
    }
    running = {i + 1 for i, (_, runs_, _) in enumerate(rows) if runs_}
    asked: list[tuple[str, str]] = []

    def at_work(claim, path) -> bool:
        asked.append((claim.holder, path))
        return facts[path][2]

    with mock.patch.object(census, "agent_at_work", at_work):
        found = census.classify(s, claims=claims, host=HOST, alive=lambda pid: pid in running)
    dead = [(i, t.path) for i, t in enumerate(trees) if rows[i][0] and not rows[i][1]]
    assert asked == [(f"holder-{i}", path) for i, path in dead]
    assert [f.line() for f in found if f.code == "STALE-CLAIM"] == [
        f"STALE-CLAIM {path} build holder-{i} is dead, tree is dirty"
        for i, path in dead
        if not rows[i][2]
    ]


# --- the security surface: names, paths and claim files that attack the close-out ------------------

HOSTILE_FOLDER = "--force; $(touch PWNED) x"
HOSTILE_BRANCHES = [
    "feature/x-t4-4;touch${IFS}PWNED",
    "feature/x-t5-5$(touch${IFS}PWNED)",
    "feature/x-t6-6`touch${IFS}PWNED`",
    "feature/x-t7-7|touch${IFS}PWNED",
    "feature/-x",
    "feature/x-t8-8/--force",
]
posix = pytest.mark.skipif(os.name == "nt", reason="a Windows path holds none of these characters")


def pwned(top: Path) -> list[Path]:
    return [*top.rglob("PWNED*"), *Path.cwd().glob("PWNED*")]


@posix
def test_a_target_worktree_outside_the_repository_named_like_an_option_is_removed(repo, tmp_path):
    """A worktree is a target by its branch, wherever it is: its path reaches git as one argument."""
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "kept.txt").write_text("not a worktree")
    hostile = outside / HOSTILE_FOLDER
    real.git(repo, "worktree", "add", "-q", "-b", "feature/x-t3-1", str(hostile), "feature/x")
    r = real.closeout(repo, "x", cwd=outside)
    assert (r.returncode, r.stderr) == (0, "")
    assert f"remove worktree {hostile}\n" in r.stdout
    assert sorted(p.name for p in outside.iterdir()) == ["kept.txt"]
    assert "feature/x" not in real.refs(repo)
    assert pwned(tmp_path) == []


@posix
def test_branches_named_like_commands_or_options_survive_and_run_nothing(repo, tmp_path):
    """None is `feature/x` or `feature/x-t<n>-<m>`: the close-out of `x` leaves each one alone."""
    for name in HOSTILE_BRANCHES:
        real.git(repo, "branch", name, "feature/x")
    r = real.closeout(repo, "x", cwd=tmp_path)
    assert (r.returncode, r.stderr) == (0, "")
    left = real.refs(repo).splitlines()
    assert [f"refs/heads/{name}" in left for name in HOSTILE_BRANCHES] == [True] * 6
    assert "refs/heads/feature/x" not in left
    assert all(name not in r.stdout for name in HOSTILE_BRANCHES)
    assert pwned(tmp_path) == []


@pytest.mark.parametrize(
    "fields",
    [
        {"holder": "bot (stage)\nrefused: FORGED", "kind": "x\x1b[2J"},
        {"holder": "$(touch PWNED)", "kind": "--force"},
        {"holder": "a" * 100_000},
        {"host": "--upload-pack=touch PWNED", "pid": 1},
    ],
    ids=["a forged line", "a command and an option", "a very long holder", "a hostile host"],
)
def test_a_claim_file_with_hostile_content_blocks_and_runs_nothing(repo, tmp_path, fields):
    """Whatever a claim file says, a claim that is not the caller's and not dead deletes nothing."""
    real.write_claim(repo, "x", **{"pid": os.getpid(), **fields})
    r = real.closeout(repo, "x", cwd=tmp_path)
    assert (r.returncode, r.stdout) == (1, "")
    assert r.stderr.startswith(f"refused: CLAIMED {repo.as_posix()}/.worktrees/x held by ")
    assert real.untouched(repo)
    assert pwned(tmp_path) == []


def test_a_path_that_is_no_repository_is_one_stderr_line_and_exit_2(tmp_path):
    outside = tmp_path / "not-a-repository"
    outside.mkdir()
    r = real.closeout(outside, "x", cwd=tmp_path)
    assert (r.returncode, r.stdout) == (2, "")
    assert r.stderr.startswith("close-out: git failed: ")
    assert r.stderr.count("\n") == 1
    assert list(outside.iterdir()) == []


# --- INV-2 and INV-3: the imports and the command lines ---------------------------------------------

OWN_FOLDER = {"branch_state", "census", "worktree_claim"}


def imported(script: Path) -> set[str]:
    """The top-level name of every module the script imports, wherever the import stands."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(script.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            found.add((node.module or ".").split(".")[0])
    return found


@pytest.mark.parametrize("name", ["branch_state.py", "census.py", "closeout.py"])
def test_a_branch_script_imports_the_standard_library_and_its_own_folder_only(name):
    assert imported(SCRIPTS / name) - set(sys.stdlib_module_names) - OWN_FOLDER == set()


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("closeout.py", "[-h] [--repo REPO] [--dry-run] id"),
        ("census.py", "[-h] [--repo REPO] [--summary] [--claims]"),
    ],
)
def test_a_branch_script_keeps_its_path_and_its_arguments(name, arguments):
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / name), "--help"],
        capture_output=True,
        text=True,
        check=False,
        env={**real.ENV, "COLUMNS": "200"},
    )
    assert (r.returncode, r.stderr) == (0, "")
    assert r.stdout.splitlines()[0] == f"usage: {name} {arguments}"
