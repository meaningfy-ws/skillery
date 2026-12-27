"""`branch_state.py`: the one git reader (`branch-discipline` D-1, D-2).

Every example runs against a real temporary repository with a bare remote; no git is mocked. The
reader writes nothing to git (`test_read_writes_nothing`).
"""

import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "skills/meaningfy-git-workflow/scripts"))

import branch_state as bs  # noqa: E402


def git(cwd: Path, *args: str) -> str:
    env = {
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@t",
        "PATH": "/usr/bin:/bin:/usr/local/bin",
        "HOME": str(cwd),
    }
    return subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True, env=env
    ).stdout


def commit(cwd: Path, name: str) -> None:
    (cwd / name).write_text(name)
    git(cwd, "add", name)
    git(cwd, "commit", "-q", "-m", name)


@pytest.fixture
def repo(tmp_path) -> Path:
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(remote)], check=True)
    work = tmp_path / "work"
    subprocess.run(["git", "init", "-q", "-b", "develop", str(work)], check=True)
    git(work, "remote", "add", "origin", str(remote))
    commit(work, "base")
    git(work, "push", "-q", "origin", "develop")
    git(work, "branch", "main")
    git(work, "push", "-q", "origin", "main")
    git(work, "fetch", "-q", "origin")
    return work


def no_prs(_repo: Path) -> list[str]:
    return []


def test_lists_worktrees_with_the_main_checkout_first(repo):
    git(repo, "worktree", "add", "-q", "-b", "feature/x", str(repo / ".worktrees" / "x"))
    state = bs.read(repo, no_prs)
    assert [w.branch for w in state.worktrees] == ["develop", "feature/x"]
    assert state.worktrees[0].is_main
    assert not state.worktrees[1].is_main
    assert state.worktrees[1].name == "x"


def test_lists_local_and_remote_branches(repo):
    git(repo, "branch", "feature/local-only")
    git(repo, "push", "-q", "origin", "develop:feature/remote-only")
    git(repo, "fetch", "-q", "origin")
    state = bs.read(repo, no_prs)
    assert "feature/local-only" in state.local_branches
    assert "feature/local-only" not in state.remote_branches
    assert "feature/remote-only" in state.remote_branches
    assert "HEAD" not in state.remote_branches
    assert "origin" not in state.remote_branches


def test_live_and_archived_ids_come_from_the_change_folders(repo):
    changes = repo / "openspec" / "changes"
    (changes / "live-one").mkdir(parents=True)
    (changes / "foo-bar").mkdir()
    (changes / "archive" / "2026-12-01-old-one").mkdir(parents=True)
    state = bs.read(repo, no_prs)
    assert state.live_ids == {"live-one", "foo-bar"}
    assert state.archived_ids == {"old-one"}


def test_no_change_folder_gives_empty_ids(repo):
    state = bs.read(repo, no_prs)
    assert state.live_ids == set()
    assert state.archived_ids == set()


def test_open_pr_heads_come_from_the_injected_reader(repo):
    state = bs.read(repo, lambda _r: ["feature/a", "feature/b"])
    assert state.pr_heads == {"feature/a", "feature/b"}
    assert state.prs_read


def test_a_failing_pr_reader_fails_soft(repo):
    def boom(_repo):
        raise RuntimeError("gh: not logged in")

    state = bs.read(repo, boom)
    assert state.pr_heads == set()
    assert not state.prs_read


def test_unpushed_commits_are_counted_per_branch(repo):
    git(repo, "worktree", "add", "-q", "-b", "feature/x", str(repo / ".worktrees" / "x"))
    wt = repo / ".worktrees" / "x"
    commit(wt, "one")
    commit(wt, "two")
    state = bs.read(repo, no_prs)
    assert state.unique["feature/x"] == 2
    assert state.holds_unique_work("feature/x")
    assert bs.holds_unique_work(repo, "feature/x")
    assert not state.holds_unique_work("develop")


def test_pushed_work_is_not_unique(repo):
    git(repo, "checkout", "-q", "-b", "feature/x")
    commit(repo, "one")
    git(repo, "push", "-q", "origin", "feature/x")
    git(repo, "fetch", "-q", "origin")
    assert not bs.holds_unique_work(repo, "feature/x")


def test_work_already_in_origin_develop_is_not_unique(repo):
    git(repo, "checkout", "-q", "-b", "feature/x")
    commit(repo, "one")
    git(repo, "push", "-q", "origin", "feature/x:develop")
    git(repo, "fetch", "-q", "origin")
    assert not bs.holds_unique_work(repo, "feature/x")


def test_a_commit_pushed_then_followed_by_a_local_one_is_unique(repo):
    git(repo, "checkout", "-q", "-b", "feature/x")
    commit(repo, "one")
    git(repo, "push", "-q", "origin", "feature/x")
    commit(repo, "two")
    git(repo, "fetch", "-q", "origin")
    assert bs.unique_commits(repo, "feature/x") == 1


def test_an_unknown_branch_holds_nothing(repo):
    assert not bs.holds_unique_work(repo, "feature/nope")


def test_dirty_flag_per_worktree(repo):
    git(repo, "worktree", "add", "-q", "-b", "feature/x", str(repo / ".worktrees" / "x"))
    wt = repo / ".worktrees" / "x"
    (wt / "scratch.txt").write_text("wip")
    state = bs.read(repo, no_prs)
    assert state.dirty[str(wt)] is True
    (wt / "scratch.txt").unlink()
    assert bs.read(repo, no_prs).dirty[str(wt)] is False


def test_release_and_hotfix_merged_into_main_are_flagged(repo):
    git(repo, "branch", "release/1.0")
    git(repo, "checkout", "-q", "-b", "hotfix/9")
    commit(repo, "fix")
    git(repo, "checkout", "-q", "develop")
    state = bs.read(repo, no_prs)
    assert "release/1.0" in state.merged_into_main
    assert "hotfix/9" not in state.merged_into_main


def test_read_writes_nothing(repo):
    git(repo, "branch", "feature/a")
    before = git(repo, "for-each-ref") + git(repo, "worktree", "list", "--porcelain")
    bs.read(repo, no_prs)
    after = git(repo, "for-each-ref") + git(repo, "worktree", "list", "--porcelain")
    assert before == after


def test_merged_tasks_are_task_branches_contained_in_the_epic_or_develop(repo):
    git(repo, "checkout", "-q", "-b", "feature/x")
    git(repo, "checkout", "-q", "-b", "feature/x-t1-1")
    commit(repo, "a")
    git(repo, "checkout", "-q", "feature/x")
    git(repo, "merge", "-q", "--ff-only", "feature/x-t1-1")
    git(repo, "checkout", "-q", "-b", "feature/x-t1-2")
    commit(repo, "b")
    git(repo, "checkout", "-q", "develop")
    git(repo, "checkout", "-q", "-b", "feature/x-t2-1", "develop")
    git(repo, "checkout", "-q", "develop")
    state = bs.read(repo, no_prs)
    assert "feature/x-t1-1" in state.merged_tasks
    assert "feature/x-t1-2" not in state.merged_tasks
    assert "feature/x" not in state.merged_tasks  # the EPIC branch is no task branch


def test_not_a_repository_raises(tmp_path):
    with pytest.raises(bs.GitError):
        bs.read(tmp_path / "nowhere", no_prs)


def test_parse_worktrees_handles_detached_heads():
    text = "worktree /a\nHEAD abc\nbranch refs/heads/develop\n\nworktree /b\nHEAD def\ndetached\n"
    wts = bs.parse_worktrees(text)
    assert [(w.path, w.branch, w.is_main) for w in wts] == [
        ("/a", "develop", True),
        ("/b", None, False),
    ]
