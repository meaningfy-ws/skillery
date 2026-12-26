"""`closeout.py`: the close-out at archive (`branch-discipline` D-4, INV-3; `roadmap-lead` D-8).

`plan` is pure: one Hypothesis property covers INV-3 (with any hazard, nothing is planned). The
examples run `main` against real temporary repositories with a bare remote; no git is mocked. The
race example commits between the plan and the first delete.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest
import stubs
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.config_resolver import environment

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "skills/meaningfy-git-workflow/scripts"
sys.path.insert(0, str(SCRIPTS))

import closeout as co  # noqa: E402
from branch_state import RepoState, Worktree  # noqa: E402
from worktree_claim import Claim  # noqa: E402

ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@t",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@t",
    **stubs.bare_env(PATH=stubs.system_path()),
}
HOST = "h"
OWN, OTHER, DEAD = 100, 200, 300


def alive(pid: int) -> bool:
    return pid in (OWN, OTHER)


# --- the pure plan: INV-3 -------------------------------------------------------------------------

TARGET_WTS = [("/r/.worktrees/x", "feature/x"), ("/r/.worktrees/x--t1-1", "feature/x-t1-1")]


@st.composite
def facts(draw):
    wts = draw(st.lists(st.sampled_from(TARGET_WTS), unique=True, max_size=2))
    local = set(
        draw(
            st.lists(
                st.sampled_from(["feature/x", "feature/x-t1-1", "feature/x-t2-1"]), unique=True
            )
        )
    ) | {b for _, b in wts}
    remote = set(draw(st.lists(st.sampled_from(["feature/x", "feature/x-t1-1"]), unique=True)))
    state = RepoState(
        worktrees=[Worktree("/r", "develop", True)]
        + [Worktree(p, b) for p, b in wts]
        + [Worktree("/r/.worktrees/y", "feature/y")],
        local_branches=local | {"develop", "feature/y"},
        remote_branches=remote | {"develop", "feature/y"},
        live_ids={"y"} | ({"x"} if draw(st.booleans()) else set()),
        archived_ids={"x"} if draw(st.booleans()) else set(),
    )
    state.unique = {b: draw(st.sampled_from([0, 0, 1])) for b in state.local_branches}
    state.dirty = {w.path: draw(st.sampled_from([False, False, True])) for w in state.worktrees}
    claims = {}
    for w in state.worktrees[1:]:
        pid = draw(st.sampled_from([None, OWN, OTHER, DEAD, -1]))
        if pid != -1:
            claims[w.path] = Claim("stage", "bot", pid, HOST, 0.0)
    unmerged = set(draw(st.lists(st.sampled_from(sorted(state.remote_branches)), unique=True)))
    cwd = draw(st.sampled_from(["/r", "/r/.worktrees/x/sub", "/elsewhere", "/r/.worktrees/y"]))
    fetched = draw(st.booleans())
    return state, claims, unmerged, cwd, fetched


def hazards(state, claims, unmerged, cwd, fetched) -> bool:
    """INV-3's hazards, restated independently of `plan`."""
    tw = [w for w in state.worktrees[1:] if w.path.startswith("/r/.worktrees/x")]
    tb = {
        b
        for b in state.local_branches | state.remote_branches
        if b == "feature/x" or b.startswith("feature/x-t")
    }
    return (
        not fetched
        or "x" not in state.archived_ids
        or "x" in state.live_ids
        or any(state.dirty.get(w.path) for w in tw)
        or any(w.path in claims and claims[w.path].pid not in (OWN, DEAD) for w in tw)
        or any(state.unique.get(b, 0) for b in tb)
        or any(b in unmerged for b in tb & state.remote_branches)
        or any(cwd == w.path or cwd.startswith(w.path + "/") for w in tw)
    )


@settings(max_examples=400, deadline=None)
@given(facts())
def test_inv3_any_hazard_plans_nothing_and_no_hazard_plans_everything(f):
    state, claims, unmerged, cwd, fetched = f
    p = co.plan(
        "x",
        state,
        claims=claims,
        remote_unmerged=unmerged,
        cwd=cwd,
        caller_pid=OWN,
        host=HOST,
        alive=alive,
        fetched=fetched,
    )
    if hazards(*f):
        assert p.refusals
        assert not p.actions
    else:
        assert not p.refusals
        assert {a.ref for a in p.actions if a.kind == "worktree"} == {
            w.path for w in state.worktrees[1:] if w.path.startswith("/r/.worktrees/x")
        }
        assert all(
            not a.ref.startswith("feature/y") and a.ref != "/r/.worktrees/y" for a in p.actions
        )


def test_plan_orders_worktrees_then_local_then_remote():
    state = RepoState(
        worktrees=[Worktree("/r", "develop", True), Worktree("/r/.worktrees/x", "feature/x")],
        local_branches={"develop", "feature/x"},
        remote_branches={"feature/x"},
        archived_ids={"x"},
    )
    p = co.plan(
        "x",
        state,
        claims={},
        remote_unmerged=set(),
        cwd="/r",
        caller_pid=None,
        host=HOST,
        alive=alive,
        fetched=True,
    )
    assert [(a.kind, a.ref) for a in p.actions] == [
        ("worktree", "/r/.worktrees/x"),
        ("local", "feature/x"),
        ("remote", "feature/x"),
    ]


def test_a_live_id_that_looks_like_a_task_branch_is_not_a_target():
    state = RepoState(
        worktrees=[Worktree("/r", "develop", True)],
        local_branches={"feature/x-t1-2", "feature/x-tools"},
        archived_ids={"x"},
        live_ids={"x-t1-2"},
    )
    p = co.plan(
        "x",
        state,
        claims={},
        remote_unmerged=set(),
        cwd="/r",
        caller_pid=None,
        host=HOST,
        alive=alive,
        fetched=True,
    )
    assert p.actions == []
    assert p.refusals == []


def test_the_main_checkout_on_a_target_branch_is_refused():
    state = RepoState(
        worktrees=[Worktree("/r", "feature/x", True)],
        local_branches={"feature/x"},
        archived_ids={"x"},
    )
    p = co.plan(
        "x",
        state,
        claims={},
        remote_unmerged=set(),
        cwd="/elsewhere",
        caller_pid=None,
        host=HOST,
        alive=alive,
        fetched=True,
    )
    assert p.refusals == ["CHECKED-OUT /r feature/x is the main checkout's branch"]


@pytest.mark.skipif(
    not stubs.WINDOWS, reason="Windows only: a claim records its process's start time"
)
def test_a_reused_pid_is_neither_the_caller_nor_a_live_holder():
    """The claim names an earlier process with this test's pid: `is_live` must see it dead, whoever asks."""
    claim = Claim("stage", "gone", os.getpid(), HOST, 0.0, started=1)
    assert not co.is_live(claim, HOST, co.pid_alive)
    unreadable = Claim("stage", "other", os.getpid(), HOST, 0.0, started=1)
    state = RepoState(
        worktrees=[Worktree("/r", "develop", True), Worktree("/r/.worktrees/x", "feature/x")],
        local_branches={"develop", "feature/x"},
        archived_ids={"x"},
    )
    # were the pid alone the identity, this claim would be the caller's own and the liveness never asked
    asked = []
    co.plan(
        "x",
        state,
        claims={"/r/.worktrees/x": unreadable},
        remote_unmerged=set(),
        cwd="/r",
        caller_pid=os.getpid(),
        host="h",
        alive=lambda p: asked.append(p) or True,
        fetched=True,
    )
    assert not asked  # `is_live` answered from the start time


# --- the examples, on real repositories -----------------------------------------------------------


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=True,
        env={**ENV, "HOME": str(cwd)},
    ).stdout


def commit(cwd: Path, name: str) -> None:
    (cwd / name).write_text(name)
    git(cwd, "add", name)
    git(cwd, "commit", "-q", "-m", name)


@pytest.fixture
def repo(tmp_path) -> Path:
    """`x` archived on `develop`, `feature/x` pushed and merged, its worktree `.worktrees/x`."""
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(remote)], check=True)
    work = tmp_path / "work"
    subprocess.run(["git", "init", "-q", "-b", "develop", str(work)], check=True)
    git(work, "remote", "add", "origin", str(remote))
    (work / ".gitignore").write_text(".worktrees/\n.venv/\n")
    git(work, "add", ".gitignore")
    git(work, "commit", "-q", "-m", "ignore")
    git(work, "worktree", "add", "-q", "-b", "feature/x", str(work / ".worktrees" / "x"))
    wt = work / ".worktrees" / "x"
    commit(wt, "stage1")
    git(wt, "push", "-q", "origin", "feature/x")
    git(work, "merge", "-q", "--no-ff", "-m", "merge x", "feature/x")
    (work / "openspec/changes/archive/2026-12-16-x").mkdir(parents=True)
    commit(work, "openspec/changes/archive/2026-12-16-x/proposal.md")
    git(work, "push", "-q", "origin", "develop")
    git(work, "fetch", "-q", "origin")
    return work


def closeout(repo: Path, *args: str, cwd: Path | None = None, pid: int | None = None):
    env = {
        **environment(),
        **ENV,
        "HOME": str(repo),
        "WORKTREE_CLAIM_PID": str(pid) if pid else "none",
    }
    env.pop("ORCA_HOOK_AGENT_PID", None)
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "closeout.py"), "--repo", str(repo), *args],
        capture_output=True,
        text=True,
        cwd=str(cwd or repo),
        env=env,
    )


def refs(repo: Path) -> str:
    return git(repo, "for-each-ref", "--format=%(refname)")


def test_a_clean_close_removes_the_worktree_and_both_branches(repo):
    (repo / ".worktrees/x/.venv").mkdir()  # an ignored folder does not block the removal
    r = closeout(repo, "x")
    assert r.returncode == 0, r.stderr
    assert not (repo / ".worktrees/x").exists()
    assert "feature/x" not in refs(repo)
    assert "feature/x" not in git(repo, "ls-remote", "origin")
    assert "x" not in git(repo, "worktree", "list")


def test_the_second_run_finds_nothing(repo):
    assert closeout(repo, "x").returncode == 0
    r = closeout(repo, "x")
    assert (r.returncode, r.stdout.strip()) == (0, "close-out x: nothing to do")


def test_dry_run_prints_the_plan_and_deletes_nothing(repo):
    r = closeout(repo, "x", "--dry-run")
    assert r.returncode == 0
    assert r.stdout.splitlines() == [
        f"remove worktree {(repo / '.worktrees/x').as_posix()}",
        "delete branch feature/x",
        "delete remote branch origin/feature/x",
        "prune worktrees",
    ]
    assert (repo / ".worktrees/x").is_dir()
    assert "feature/x" in refs(repo)


def test_unpushed_work_deletes_nothing_and_names_the_worktree_and_commit(repo):
    commit(repo / ".worktrees/x", "local-only")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "UNIQUE-WORK feature/x 1 commit" in r.stderr
    assert (repo / ".worktrees/x").is_dir()
    assert "refs/remotes/origin/feature/x" in refs(repo)


def test_a_dirty_tree_deletes_nothing(repo):
    (repo / ".worktrees/x/stage1").write_text("edited")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert f"DIRTY {(repo / '.worktrees/x').as_posix()}" in r.stderr
    assert "feature/x" in refs(repo)


def test_close_out_over_a_live_claim_deletes_nothing_and_names_the_holder(repo):
    holder = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        env = {**environment(), "WORKTREE_CLAIM_PID": str(holder.pid)}
        subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "worktree_claim.py"),
                "--worktree",
                str(repo / ".worktrees/x"),
                "take",
                "stage",
                "--holder",
                "other-bot",
            ],
            check=True,
            env=env,
            capture_output=True,
        )
        r = closeout(repo, "x", pid=os.getpid())
        assert r.returncode == 1
        assert "CLAIMED" in r.stderr
        assert "other-bot" in r.stderr
        assert (repo / ".worktrees/x").is_dir()
    finally:
        holder.kill()
        holder.wait()


def test_a_cwd_inside_a_target_is_refused(repo):
    r = closeout(repo, "x", cwd=repo / ".worktrees/x")
    assert r.returncode == 1
    assert "CWD" in r.stderr
    assert (repo / ".worktrees/x").is_dir()


def test_a_live_id_is_refused(repo):
    (repo / "openspec/changes/x").mkdir(parents=True)
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "NOT-ARCHIVED x" in r.stderr


def test_an_unmerged_remote_branch_is_refused(repo):
    git(repo, "push", "-q", "origin", "feature/x:feature/x-t1-1")
    other = repo.parent / "other"
    git(
        repo.parent,
        "clone",
        "-q",
        "-b",
        "feature/x-t1-1",
        str(repo.parent / "remote.git"),
        str(other),
    )
    commit(other, "remote-only")
    git(other, "push", "-q", "origin", "feature/x-t1-1")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "UNMERGED origin/feature/x-t1-1" in r.stderr
    assert "feature/x" in git(repo, "ls-remote", "origin")


def test_an_unreadable_remote_is_refused(repo):
    git(repo, "remote", "set-url", "origin", str(repo.parent / "missing.git"))
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "REMOTE-UNREAD" in r.stderr
    assert (repo / ".worktrees/x").is_dir()


def test_a_bad_id_is_a_usage_error(repo):
    r = closeout(repo, "../x")
    assert r.returncode == 2
    assert r.stderr.count("\n") == 1


def test_race_a_commit_between_plan_and_delete_stops_the_run(repo, monkeypatch, capsys):
    """The check reruns before each delete: a commit made after the plan is caught."""

    def commit_after_plan(_plan):
        commit(repo / ".worktrees/x", "late")

    monkeypatch.setattr(co, "_between", commit_after_plan)
    monkeypatch.chdir(repo)
    monkeypatch.setenv("WORKTREE_CLAIM_PID", "none")
    code = co.main(["--repo", str(repo), "x"])
    assert code == 1
    assert "UNIQUE-WORK feature/x" in capsys.readouterr().err
    assert (repo / ".worktrees/x").is_dir()
    assert "feature/x" in refs(repo)
