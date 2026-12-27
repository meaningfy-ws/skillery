"""Adversarial tests of `closeout.py` (INV-3 of `branch-discipline`: delete nothing that holds unique
work, a dirty tree or another session's live claim). Real temporary repositories with a bare remote;
no git is mocked. An `xfail(strict=True)` marks a defect found; a plain test shows the code holds.
"""

import json
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest
import stubs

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
HOST = socket.gethostname()


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=True,
        env={**ENV, "HOME": str(cwd)},
    ).stdout


def commit(cwd: Path, name: str) -> str:
    (cwd / name).write_text(name)
    git(cwd, "add", name)
    git(cwd, "commit", "-q", "-m", name)
    return git(cwd, "rev-parse", "HEAD").strip()


@pytest.fixture
def repo(tmp_path) -> Path:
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


def archive(repo: Path, cid: str) -> None:
    (repo / f"openspec/changes/archive/2026-12-16-{cid}").mkdir(parents=True, exist_ok=True)
    commit(repo, f"openspec/changes/archive/2026-12-16-{cid}/p.md")
    git(repo, "push", "-q", "origin", "develop")


def untouched(repo: Path) -> bool:
    return (
        (repo / ".worktrees/x").is_dir()
        and "refs/heads/feature/x\n" in refs(repo) + "\n"
        and "feature/x" in git(repo, "ls-remote", "origin")
    )


def write_claim(repo: Path, wt: str, **fields) -> None:
    gdir = Path(git(repo / ".worktrees" / wt, "rev-parse", "--absolute-git-dir").strip())
    base = {
        "kind": "stage",
        "holder": "other-bot",
        "pid": None,
        "host": HOST,
        "time": 0.0,
        "task": None,
    }
    (gdir / "claim").write_text(json.dumps({**base, **fields}))


# --- id injection ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad",
    [
        "-x",
        "--help",
        "x*",
        "x?",
        "x.*",
        "../x",
        "x/../x",
        "feature/x",
        "X",
        "x y",
        "x;touch pwned",
        "$(touch pwned)",
        "x\\",
        "",
        "x:y",
    ],
)
def test_hostile_ids_are_refused_and_delete_nothing(repo, bad):
    r = closeout(repo, "--", bad)
    assert r.returncode == 2, (r.returncode, r.stderr)
    assert untouched(repo)
    assert not (repo / "pwned").exists()


def test_an_id_with_a_trailing_newline_deletes_nothing(repo):
    # `$` in `_ID` matches before a trailing newline; the id then names no archive folder
    r = closeout(repo, "x\n")
    assert r.returncode in (1, 2)
    assert untouched(repo)


# --- look-alike refs and worktrees of other EPICs -------------------------------------------------


def test_lookalike_branches_and_worktrees_of_other_epics_survive(repo):
    for other in ("x-bar", "xx"):
        archive(repo, other)
        git(
            repo,
            "worktree",
            "add",
            "-q",
            "-b",
            f"feature/{other}",
            str(repo / ".worktrees" / other),
            "develop",
        )
        git(repo / ".worktrees" / other, "push", "-q", "origin", f"feature/{other}")
    for b in ("feature/x-tools", "feature/x-t1", "feature/x-t1-2-3", "feature/xx-t1-1"):
        git(repo, "branch", b, "develop")
    before = set(refs(repo).split()) - {"refs/heads/feature/x", "refs/remotes/origin/feature/x"}
    r = closeout(repo, "x")
    assert r.returncode == 0, r.stderr
    assert not (repo / ".worktrees/x").exists()
    assert (repo / ".worktrees/x-bar").is_dir()
    assert (repo / ".worktrees/xx").is_dir()
    after = set(refs(repo).split())
    assert before <= after


def test_a_task_branch_that_is_its_own_live_epic_survives(repo):
    (repo / "openspec/changes/x-t1-2").mkdir(parents=True)
    git(
        repo,
        "worktree",
        "add",
        "-q",
        "-b",
        "feature/x-t1-2",
        str(repo / ".worktrees/x-t1-2"),
        "develop",
    )
    git(repo / ".worktrees/x-t1-2", "push", "-q", "origin", "feature/x-t1-2")
    r = closeout(repo, "x")
    assert r.returncode == 0, r.stderr
    assert (repo / ".worktrees/x-t1-2").is_dir()
    assert "refs/heads/feature/x-t1-2" in refs(repo)
    assert "feature/x-t1-2" in git(repo, "ls-remote", "origin")


def test_a_worktree_named_like_a_task_on_a_live_epics_branch_is_kept(repo):
    """F-5, fixed: a worktree named `x--t1-1` holding another EPIC's live branch is not a target."""
    (repo / "openspec/changes/y").mkdir(parents=True)
    git(
        repo,
        "worktree",
        "add",
        "-q",
        "-b",
        "feature/y",
        str(repo / ".worktrees/x--t1-1"),
        "develop",
    )
    r = closeout(repo, "x")
    assert "refs/heads/feature/y" in refs(repo)  # the branch always survives
    assert r.returncode == 0
    assert (repo / ".worktrees/x--t1-1").is_dir()


def test_a_dirty_worktree_named_like_a_target_on_an_unrelated_branch_is_left_alone(repo):
    git(
        repo,
        "worktree",
        "add",
        "-q",
        "-b",
        "feature/y",
        str(repo / ".worktrees/x--t1-1"),
        "develop",
    )
    (repo / ".worktrees/x--t1-1/wip").write_text("wip")
    r = closeout(repo, "x")
    assert r.returncode == 0, r.stderr
    assert (repo / ".worktrees/x--t1-1/wip").exists()
    assert "refs/heads/feature/y" in refs(repo)


def test_a_worktree_on_the_branch_under_another_name_is_removed_with_it(repo):
    git(repo, "worktree", "move", str(repo / ".worktrees/x"), str(repo / ".worktrees/renamed"))
    r = closeout(repo, "x")
    assert r.returncode == 0, r.stderr
    assert not (repo / ".worktrees/renamed").exists()
    assert "refs/heads/feature/x" not in refs(repo)


def test_a_dirty_worktree_on_the_branch_under_another_name_is_refused(repo):
    git(repo, "worktree", "move", str(repo / ".worktrees/x"), str(repo / ".worktrees/renamed"))
    (repo / ".worktrees/renamed/stage1").write_text("edit")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "DIRTY" in r.stderr
    assert "refs/heads/feature/x" in refs(repo)


def test_a_detached_worktree_with_commits_on_no_branch_is_refused(repo):
    wt = repo / ".worktrees/x"
    git(wt, "checkout", "-q", "--detach")
    commit(wt, "detached-work")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert wt.is_dir()


def test_a_detached_task_worktree_with_commits_is_refused(repo):
    git(repo, "worktree", "add", "-q", "--detach", str(repo / ".worktrees/x--t1-1"), "develop")
    wt = repo / ".worktrees/x--t1-1"
    commit(wt, "task-detached-work")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert wt.is_dir()


def test_a_detached_clean_worktree_at_a_merged_commit_is_removed(repo):
    git(repo, "worktree", "add", "-q", "--detach", str(repo / ".worktrees/x--t1-1"), "develop")
    r = closeout(repo, "x")
    assert r.returncode == 0, r.stderr
    assert not (repo / ".worktrees/x--t1-1").exists()


def test_a_prunable_worktree_does_not_block_the_close_out(repo):
    subprocess.run(["rm", "-rf", str(repo / ".worktrees/x")], check=True)
    r = closeout(repo, "x")
    assert r.returncode == 0, r.stderr
    assert "refs/heads/feature/x" not in refs(repo)


def test_a_prunable_worktree_fails_closed(repo):
    subprocess.run(["rm", "-rf", str(repo / ".worktrees/x")], check=True)
    r = closeout(repo, "x")
    assert r.returncode in (0, 2)
    assert r.stderr.count("\n") <= 1 or r.returncode == 0
    assert "refs/remotes/origin/develop" in refs(repo)


def test_a_locked_worktree_stops_the_run_with_nothing_else_deleted(repo):
    git(repo, "worktree", "lock", str(repo / ".worktrees/x"))
    r = closeout(repo, "x")
    assert r.returncode == 2
    assert untouched(repo)


# --- cwd ------------------------------------------------------------------------------------------


def test_a_symlinked_cwd_into_a_target_is_refused(repo, tmp_path):
    link = tmp_path / "link"
    stubs.link_folder(link, repo / ".worktrees/x")
    r = closeout(repo, "x", cwd=link)
    assert r.returncode == 1
    assert "CWD" in r.stderr
    assert untouched(repo)


def test_a_worktree_registered_through_a_symlink_is_still_guarded_by_cwd(repo, tmp_path):
    """The worktree path git records may be the symlinked spelling; cwd is resolved."""
    real = tmp_path / "real"
    real.mkdir()
    stubs.link_folder(tmp_path / "alias", real)
    git(
        repo,
        "worktree",
        "add",
        "-q",
        "-b",
        "feature/x-t1-1",
        str(tmp_path / "alias" / "x--t1-1"),
        "develop",
    )
    r = closeout(repo, "x", cwd=real / "x--t1-1")
    assert r.returncode == 1
    assert "CWD" in r.stderr
    assert (real / "x--t1-1").is_dir()


def test_a_symlinked_repo_argument_works_and_guards_cwd(repo, tmp_path):
    alias = tmp_path / "repo-alias"
    stubs.link_folder(alias, repo)
    r = closeout(alias, "x", cwd=repo / ".worktrees/x")
    assert r.returncode == 1
    assert "CWD" in r.stderr
    assert untouched(repo)


def test_a_sibling_folder_sharing_the_prefix_is_not_inside_the_target():
    assert not co._inside("/r/.worktrees/x-other", "/r/.worktrees/x")
    assert co._inside("/r/.worktrees/x/sub", "/r/.worktrees/x/")


# --- claims ---------------------------------------------------------------------------------------


def test_a_claim_with_no_pid_blocks(repo):
    write_claim(repo, "x", pid=None)
    r = closeout(repo, "x", pid=os.getpid())
    assert r.returncode == 1
    assert "CLAIMED" in r.stderr
    assert untouched(repo)


def test_a_claim_from_another_host_blocks(repo):
    write_claim(repo, "x", pid=1234567, host="elsewhere")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "CLAIMED" in r.stderr
    assert untouched(repo)


@pytest.mark.parametrize(
    "junk", ["", "{", "[]", "null", '{"kind": "stage"}', "[" * 5000, '{"pid": "abc"}']
)
def test_an_unreadable_claim_file_blocks(repo, junk):
    gdir = Path(git(repo / ".worktrees/x", "rev-parse", "--absolute-git-dir").strip())
    (gdir / "claim").write_text(junk)
    r = closeout(repo, "x")
    assert r.returncode == 1, (r.returncode, r.stderr)
    assert "CLAIMED" in r.stderr, (r.returncode, r.stderr)
    assert untouched(repo)


def test_an_unreadable_claim_path_blocks(repo):
    gdir = Path(git(repo / ".worktrees/x", "rev-parse", "--absolute-git-dir").strip())
    (gdir / "claim").mkdir()  # a directory where the file should be: OSError, not FileNotFound
    r = closeout(repo, "x")
    assert r.returncode == 1, (r.returncode, r.stderr)
    assert "CLAIMED" in r.stderr, (r.returncode, r.stderr)
    assert untouched(repo)


def test_a_live_claim_of_a_running_process_on_this_host_blocks(repo):
    write_claim(repo, "x", pid=os.getpid())
    r = closeout(repo, "x", pid=os.getpid() + 7)
    assert r.returncode == 1
    assert "CLAIMED" in r.stderr


def test_the_callers_own_claim_does_not_block(repo):
    write_claim(repo, "x", pid=os.getpid())
    r = closeout(repo, "x", pid=os.getpid())
    assert r.returncode == 0, r.stderr


def test_a_dead_holder_over_a_clean_tree_does_not_block(repo):
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    write_claim(repo, "x", pid=p.pid)
    r = closeout(repo, "x")
    assert r.returncode == 0, r.stderr


def test_the_callers_own_claim_of_an_earlier_turn_does_not_block(repo, monkeypatch):
    """The same session under a new pid; the recorded pid still runs, so only the session tells them apart."""
    write_claim(repo, "x", pid=os.getpid(), session="s1")
    monkeypatch.chdir(repo)
    monkeypatch.delenv("WORKTREE_CLAIM_PID", raising=False)
    monkeypatch.setenv("ORCA_HOOK_AGENT_PID", str(os.getpid() + 7))
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "s2")
    assert co.main(["x", "--dry-run"]) == 1
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "s1")
    assert co.main(["x", "--dry-run"]) == 0


def _state(claim_host: str):
    state = RepoState(
        worktrees=[Worktree("/r", "develop", True), Worktree("/r/.worktrees/x", "feature/x")],
        local_branches={"feature/x"},
        archived_ids={"x"},
    )
    claims = {"/r/.worktrees/x": Claim("stage", "bot", 100, claim_host, 0.0)}
    return state, claims


def test_a_claim_of_another_host_with_the_callers_pid_number_blocks():
    state, claims = _state("elsewhere")
    p = co.plan(
        "x",
        state,
        claims=claims,
        remote_unmerged=set(),
        cwd="/q",
        caller_pid=100,
        host=HOST,
        alive=lambda pid: True,
        fetched=True,
    )
    assert p.refusals
    assert not p.actions


def test_a_claim_of_this_host_with_the_callers_pid_is_own():
    state, claims = _state(HOST)
    p = co.plan(
        "x",
        state,
        claims=claims,
        remote_unmerged=set(),
        cwd="/q",
        caller_pid=100,
        host=HOST,
        alive=lambda pid: True,
        fetched=True,
    )
    assert not p.refusals
    assert p.actions


def test_without_a_caller_pid_no_claim_is_own():
    state, claims = _state(HOST)
    p = co.plan(
        "x",
        state,
        claims=claims,
        remote_unmerged=set(),
        cwd="/q",
        caller_pid=None,
        host=HOST,
        alive=lambda pid: True,
        fetched=True,
    )
    assert p.refusals
    assert not p.actions


# --- remote and unique work -----------------------------------------------------------------------


def _drop_remote_develop(repo: Path) -> None:
    subprocess.run(
        [
            "git",
            "--git-dir",
            str(repo.parent / "remote.git"),
            "update-ref",
            "-d",
            "refs/heads/develop",
        ],
        check=True,
    )


def test_without_origin_develop_a_pushed_branch_is_refused(repo):
    _drop_remote_develop(repo)
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "UNMERGED" in r.stderr
    assert untouched(repo)


def test_without_origin_develop_an_unpushed_branch_is_refused(repo):
    _drop_remote_develop(repo)
    git(repo, "push", "-q", "origin", "--delete", "feature/x")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "UNIQUE-WORK" in r.stderr
    assert (repo / ".worktrees/x").is_dir()


def test_a_squash_merged_branch_is_refused_not_deleted(repo):
    wt = repo / ".worktrees/x"
    commit(wt, "more")
    git(wt, "push", "-q", "origin", "feature/x")
    (repo / "more").write_text("more")  # the same content lands on develop as a new commit
    git(repo, "add", "more")
    git(repo, "commit", "-q", "-m", "squash")
    git(repo, "push", "-q", "origin", "develop")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "UNMERGED" in r.stderr
    assert untouched(repo)


def test_a_branch_only_local_with_commits_and_no_worktree_is_refused(repo):
    git(repo, "worktree", "remove", str(repo / ".worktrees/x"))
    git(repo, "push", "-q", "origin", "--delete", "feature/x")
    git(repo, "checkout", "-q", "-b", "tmp", "feature/x")
    commit(repo, "orphan")
    git(repo, "branch", "-f", "feature/x", "tmp")
    git(repo, "checkout", "-q", "develop")
    git(repo, "branch", "-D", "tmp")
    r = closeout(repo, "x")
    assert r.returncode == 1
    assert "UNIQUE-WORK" in r.stderr
    assert "refs/heads/feature/x" in refs(repo)


def test_a_remote_task_branch_with_work_is_refused_and_the_epic_branch_kept(repo):
    git(repo, "push", "-q", "origin", "develop:feature/x-t1-1")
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
    assert untouched(repo)


# --- partial failure and races --------------------------------------------------------------------

REJECT_DELETE = """#!/bin/sh
while read old new ref; do
  if [ "$new" = "0000000000000000000000000000000000000000" ]; then echo "no deletes" >&2; exit 1; fi
done
"""


def test_a_remote_that_rejects_the_delete_stops_cleanly_and_a_rerun_finishes(repo):
    hook = repo.parent / "remote.git/hooks/pre-receive"
    hook.write_text(REJECT_DELETE)
    hook.chmod(0o755)
    r = closeout(repo, "x")
    assert r.returncode == 2
    assert r.stderr.count("\n") == 1
    assert not (repo / ".worktrees/x").exists()
    assert "refs/heads/feature/x" not in refs(repo)
    assert "feature/x" in git(repo, "ls-remote", "origin")
    assert "refs/heads/develop" in refs(repo)
    hook.unlink()
    r2 = closeout(repo, "x")
    assert r2.returncode == 0, r2.stderr
    assert "feature/x" not in git(repo, "ls-remote", "origin")
    assert "refs/heads/develop" in git(repo, "ls-remote", "origin")


def test_a_failed_worktree_removal_after_a_first_delete_leaves_the_branches(repo):
    git(
        repo,
        "worktree",
        "add",
        "-q",
        "-b",
        "feature/x-t1-1",
        str(repo / ".worktrees/x--t1-1"),
        "develop",
    )
    git(repo, "worktree", "lock", str(repo / ".worktrees/x--t1-1"))
    r = closeout(repo, "x")
    assert r.returncode == 2
    assert "refs/heads/feature/x-t1-1" in refs(repo)
    assert "refs/heads/feature/x\n" in refs(repo) + "\n"
    assert "feature/x" in git(repo, "ls-remote", "origin")


def _race(repo, monkeypatch, capsys, between):
    monkeypatch.setattr(co, "_between", between)
    monkeypatch.chdir(repo)
    monkeypatch.setenv("WORKTREE_CLAIM_PID", "none")
    return co.main(["--repo", str(repo), "x"])


def test_race_a_dirty_edit_after_the_plan_stops_the_run(repo, monkeypatch, capsys):
    code = _race(
        repo, monkeypatch, capsys, lambda _p: (repo / ".worktrees/x/stage1").write_text("late edit")
    )
    assert code == 1
    assert "DIRTY" in capsys.readouterr().err
    assert untouched(repo)


def test_race_a_claim_taken_after_the_plan_stops_the_run(repo, monkeypatch, capsys):
    code = _race(repo, monkeypatch, capsys, lambda _p: write_claim(repo, "x", pid=None))
    assert code == 1
    assert "CLAIMED" in capsys.readouterr().err
    assert untouched(repo)


def test_race_the_remote_branch_is_re_read_before_its_delete(repo, monkeypatch, capsys):
    def push_elsewhere(_p):
        other = repo.parent / "other"
        git(
            repo.parent,
            "clone",
            "-q",
            "-b",
            "feature/x",
            str(repo.parent / "remote.git"),
            str(other),
        )
        commit(other, "pushed-late")
        git(other, "push", "-q", "origin", "feature/x")

    _race(repo, monkeypatch, capsys, push_elsewhere)
    late = git(repo.parent / "other", "rev-parse", "HEAD").strip()
    remote_refs = git(repo.parent / "remote.git", "for-each-ref", "--format=%(objectname)")
    assert late in remote_refs
