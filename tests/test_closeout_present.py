"""`closeout.py` as it behaves today (`own-code-shipped-scripts` D-3), pinned before its cleaning.

`plan`: the order and text of every refusal and of every action, and which worktree each claim
check reads. `main`: what it prints, where and in which order, on each of its paths. No git runs:
`main` gets its plans from a stub.
"""

import pytest

from tests.test_branch_closeout import DEAD, HOST, OTHER, Claim, RepoState, Worktree, alive, co

X, T1, T2 = "/r/.worktrees/x", "/r/.worktrees/x--t1-1", "/r/.worktrees/x--t2-1"


def test_plan_names_every_refusal_in_todays_order(monkeypatch):
    monkeypatch.setattr(co, "agent_at_work", lambda claim, path: False)
    state = RepoState(
        worktrees=[
            Worktree("/r", "feature/x-t9-9", True),
            Worktree(T2, None),
            Worktree(T1, None),
            Worktree("/r/.worktrees/other", None),
            Worktree(X, "feature/x"),
        ],
        local_branches={"develop", "feature/x", "feature/x-t1-1", "feature/x-t9-9"},
        remote_branches={"develop", "feature/x", "feature/x-t1-1"},
        live_ids={"x"},
        archived_ids={"x"},
        unique={"feature/x": 1, "feature/x-t1-1": 3, "feature/x-t9-9": 0},
        dirty={X: True, T1: True, T2: False},
    )
    p = co.plan(
        "x",
        state,
        claims={
            X: Claim("stage", "bot", OTHER, HOST, 0.0),
            T1: Claim("build", "ana", None, HOST, 0.0),
            T2: Claim("build", "gone", DEAD, HOST, 0.0),
        },
        remote_unmerged={"feature/x-t1-1", "feature/x", "feature/zzz"},
        cwd=f"{T1}/sub",
        caller_pid=None,
        host=HOST,
        alive=alive,
        fetched=False,
        head_unmerged={T1: 2, T2: 1, "/r/.worktrees/other": 5},
    )
    assert p.actions == []
    assert p.refusals == [
        "REMOTE-UNREAD origin could not be fetched",
        "NOT-ARCHIVED x has no archive/<date>-x folder or is still live",
        "CHECKED-OUT /r feature/x-t9-9 is the main checkout's branch",
        f"DIRTY {X} has uncommitted changes",
        f"CLAIMED {X} held by bot (stage)",
        f"DIRTY {T1} has uncommitted changes",
        f"CLAIMED {T1} held by ana (build)",
        f"UNIQUE-WORK {T1} detached HEAD has 2 commits not in origin/develop",
        f"CWD {T1} contains the current directory",
        f"UNIQUE-WORK {T2} detached HEAD has 1 commit not in origin/develop",
        "UNIQUE-WORK feature/x 1 commit on neither origin/feature/x nor origin/develop",
        "UNIQUE-WORK feature/x-t1-1 3 commits on neither origin/feature/x-t1-1 nor origin/develop",
        "UNMERGED origin/feature/x is not contained in origin/develop",
        "UNMERGED origin/feature/x-t1-1 is not contained in origin/develop",
    ]


def _two_trees() -> RepoState:
    return RepoState(
        worktrees=[
            Worktree("/r", "develop", True),
            Worktree(T1, "feature/x-t1-1"),
            Worktree(X, "feature/x"),
        ],
        local_branches={"develop", "feature/x-t1-1", "feature/x"},
        remote_branches={"develop", "feature/x-t1-1", "feature/x"},
        archived_ids={"x"},
    )


def test_plan_asks_about_each_dead_claim_with_its_own_worktree(monkeypatch):
    asked: list[tuple[str, str]] = []

    def at_work(claim, path) -> bool:
        asked.append((claim.holder, path))
        return path == T1

    monkeypatch.setattr(co, "agent_at_work", at_work)
    p = co.plan(
        "x",
        _two_trees(),
        claims={
            T1: Claim("build", "two", DEAD, HOST, 0.0),
            X: Claim("stage", "one", DEAD, HOST, 0.0),
        },
        remote_unmerged=set(),
        cwd="/r",
        caller_pid=None,
        host=HOST,
        alive=alive,
    )
    assert asked == [("one", X), ("two", T1)]
    assert p.refusals == [f"CLAIMED {T1} held by two (build)"]


def test_plan_sorts_the_actions_inside_each_kind():
    p = co.plan(
        "x",
        _two_trees(),
        claims={},
        remote_unmerged=set(),
        cwd="/r",
        caller_pid=None,
        host=HOST,
        alive=alive,
    )
    assert p.refusals == []
    assert [a.line() for a in p.actions] == [
        f"remove worktree {X}",
        f"remove worktree {T1}",
        "delete branch feature/x",
        "delete branch feature/x-t1-1",
        "delete remote branch origin/feature/x",
        "delete remote branch origin/feature/x-t1-1",
    ]


# --- `main`, with its plans given ------------------------------------------------------------------

W, L, R = (
    co.Action("worktree", "/w"),
    co.Action("local", "feature/x"),
    co.Action("remote", "feature/x"),
)


class _Run:
    """`main` with the given plans in place of git: what it asked for and what it did."""

    def __init__(self, monkeypatch, plans, fetched=True):
        self.plans = iter(plans)
        self.fetched_flags: list[bool] = []
        self.executed: list[co.Action] = []
        self.git: list[tuple[str, ...]] = []
        monkeypatch.setattr(co, "caller_pid", lambda: None)
        monkeypatch.setattr(co, "fetch_prune", lambda repo: fetched)
        monkeypatch.setattr(co, "current_plan", self._plan)
        monkeypatch.setattr(co, "execute", lambda repo, action: self.executed.append(action))
        monkeypatch.setattr(co, "_git", lambda repo, *args: self.git.append(args))

    def _plan(self, repo, cid, *, fetched, cwd, pid):
        self.fetched_flags.append(fetched)
        plan = next(self.plans)
        if isinstance(plan, Exception):
            raise plan
        return plan


def test_main_with_nothing_planned_says_so(monkeypatch, capsys):
    run = _Run(monkeypatch, [co.Plan()])
    assert co.main(["x"]) == 0
    assert capsys.readouterr() == ("close-out x: nothing to do\n", "")
    assert (run.executed, run.git) == ([], [])


def test_main_dry_run_prints_the_plan_in_its_order_and_does_nothing(monkeypatch, capsys):
    run = _Run(monkeypatch, [co.Plan(actions=[R, W, L])])
    assert co.main(["x", "--dry-run"]) == 0
    assert capsys.readouterr() == (
        "delete remote branch origin/feature/x\nremove worktree /w\ndelete branch feature/x\n"
        "prune worktrees\n",
        "",
    )
    assert (run.executed, run.git) == ([], [])


@pytest.mark.parametrize("argv", [["x"], ["x", "--dry-run"]])
def test_main_refused_prints_each_reason_on_stderr_and_exits_1(monkeypatch, capsys, argv):
    run = _Run(monkeypatch, [co.Plan(refusals=["DIRTY /w is dirty", "CWD /w is here"])])
    assert co.main(argv) == 1
    assert capsys.readouterr() == ("", "refused: DIRTY /w is dirty\nrefused: CWD /w is here\n")
    assert (run.executed, run.git) == ([], [])


def test_main_deletes_worktree_then_local_then_remote_then_prunes(monkeypatch, capsys):
    plans = [
        co.Plan(actions=[R, L, W]),
        co.Plan(actions=[R, L, W]),
        co.Plan(actions=[R, L]),
        co.Plan(actions=[R]),
        co.Plan(),
    ]
    run = _Run(monkeypatch, plans, fetched=False)
    assert co.main(["x"]) == 0
    assert capsys.readouterr() == (
        "remove worktree /w\ndelete branch feature/x\ndelete remote branch origin/feature/x\n"
        "prune worktrees\n",
        "",
    )
    assert run.executed == [W, L, R]
    assert run.git == [("worktree", "prune")]
    assert run.fetched_flags == [False, True, True, True, True]


def test_main_stopped_by_a_later_refusal_counts_its_deletions(monkeypatch, capsys):
    plans = [co.Plan(actions=[L, R]), co.Plan(actions=[L, R]), co.Plan(refusals=["DIRTY /w late"])]
    run = _Run(monkeypatch, plans)
    assert co.main(["x"]) == 1
    assert capsys.readouterr() == (
        "delete branch feature/x\n",
        "refused: DIRTY /w late\nclose-out x: stopped after 1 deletions\n",
    )
    assert (run.executed, run.git) == ([L], [])


@pytest.mark.parametrize(
    ("error", "shown"),
    [
        (co.GitError("fatal: first\nsecond line"), "fatal: first"),
        (co.GitError(""), ""),
        (OSError("disk gone"), "disk gone"),
    ],
)
def test_main_git_failure_prints_the_first_line_and_exits_2(monkeypatch, capsys, error, shown):
    _Run(monkeypatch, [error])
    assert co.main(["x"]) == 2
    assert capsys.readouterr() == ("", f"close-out: git failed: {shown}\n")
