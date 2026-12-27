"""`census.py`: the pure classifier and its output (`branch-discipline` D-2; INV-1, INV-2).

`classify` is tested on built `RepoState`s (no git); one example runs the script against a real
temporary repository. Findings keep the order of the table in `branch-lifecycle.md`.
"""

import json
import socket
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import stubs
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.config_resolver import environment

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "skills/meaningfy-git-workflow/scripts"
sys.path.insert(0, str(SCRIPTS))

import census  # noqa: E402
from branch_state import RepoState, Worktree  # noqa: E402
from worktree_claim import Claim  # noqa: E402


def wt(name: str, branch: str | None, main: bool = False) -> Worktree:
    return Worktree(
        path=f"/r/{name}" if main else f"/r/.worktrees/{name}", branch=branch, is_main=main
    )


@dataclass(frozen=True)
class _Rest:
    live: tuple = ()
    archived: tuple = ()
    prs: tuple = ()
    worktrees: tuple = ()
    merged: tuple = ()


def state(branches=(), **rest) -> RepoState:
    given = _Rest(**rest)
    main = wt("r", "develop", main=True)
    return RepoState(
        worktrees=[main, *given.worktrees],
        local_branches=set(branches) | {"develop"},
        live_ids=set(given.live),
        archived_ids=set(given.archived),
        pr_heads=set(given.prs),
        merged_into_main=set(given.merged),
    )


def lines(s: RepoState) -> list[str]:
    return census.render(census.classify(s))


def test_clean_repository_prints_the_clean_line():
    s = state(["feature/x"], live=["x"], worktrees=[wt("x", "feature/x")])
    assert lines(s) == ["branches: clean"]


def test_duplicate_second_branch():
    s = state(["feature/x", "feat/x"], live=["x"])
    assert "DUPLICATE x feat/x" in lines(s)


def test_duplicate_bare_id_branch():
    assert "DUPLICATE x x" in lines(state(["feature/x", "x"], live=["x"]))


def test_duplicate_second_worktree_on_the_epic_branch():
    s = state(["feature/x"], live=["x"], worktrees=[wt("x", "feature/x"), wt("copy", "feature/x")])
    assert lines(s) == ["DUPLICATE x worktree /r/.worktrees/copy"]


def test_duplicate_worktree_folder_beside_the_canonical_one():
    s = state(
        ["feature/x", "other"], live=["x"], worktrees=[wt("x", "feature/x"), wt("x", "other")]
    )
    assert any(line.startswith("DUPLICATE x worktree") for line in lines(s))


def test_prefix_forbidden_branch():
    out = lines(state(["claude/foo", "feat/bar"]))
    assert "PREFIX claude/foo forbidden prefix" in out
    assert "PREFIX feat/bar forbidden prefix" in out


def test_bases_and_allowed_prefixes_are_not_prefix_findings():
    out = lines(
        state(
            ["main", "master", "releases", "release/1", "hotfix/2"], prs=["release/1", "hotfix/2"]
        )
    )
    assert not any(line.startswith("PREFIX") for line in out)


def test_archived_epic_branch_task_branch_and_worktree():
    s = state(
        ["feature/x", "feature/x-t1-2"],
        archived=["x"],
        worktrees=[wt("x", "feature/x"), wt("x--t1-2", "feature/x-t1-2")],
    )
    out = lines(s)
    assert "ARCHIVED feature/x archived EPIC x" in out
    assert "ARCHIVED feature/x-t1-2 archived EPIC x" in out
    assert "ARCHIVED x worktree of archived EPIC x" in out
    assert "ARCHIVED x--t1-2 worktree of archived EPIC x" in out


def test_orphan_branch_with_no_epic_and_no_pr():
    assert lines(state(["feature/lost"])) == ["ORPHAN feature/lost no live EPIC, no open PR"]


def test_an_open_pr_head_is_not_an_orphan():
    assert lines(state(["feature/pr"], prs=["feature/pr"])) == ["branches: clean"]


def test_a_live_epics_task_branch_is_not_an_orphan():
    assert lines(state(["feature/x", "feature/x-t2-1"], live=["x"])) == ["branches: clean"]


def test_release_and_hotfix_in_flight_are_accounted_and_merged_ones_are_orphans():
    s = state(["release/1", "hotfix/2"], merged=["hotfix/2"])
    assert lines(s) == ["ORPHAN hotfix/2 no live EPIC, no open PR"]


def test_foo_never_reads_foo_bar():
    s = state(["feature/foo-bar", "feature/foo-bar-t1-1"], live=["foo"], archived=["foo-bar"])
    out = lines(s)
    assert not any(line.startswith("DUPLICATE") for line in out)
    assert "ARCHIVED feature/foo-bar archived EPIC foo-bar" in out
    assert "ARCHIVED feature/foo-bar-t1-1 archived EPIC foo-bar" in out
    assert not any(line.endswith("EPIC foo") for line in out)


def test_foo_bar_task_branch_is_not_a_task_of_foo():
    s = state(["feature/foo-bar-t1-1"], live=["foo"])
    assert lines(s) == ["ORPHAN feature/foo-bar-t1-1 no live EPIC, no open PR"]


def test_findings_come_in_the_order_of_the_table():
    s = state(["feature/x", "feat/x", "feature/old", "feature/lost"], live=["x"], archived=["old"])
    codes = [line.split()[0] for line in lines(s)]
    assert codes == ["DUPLICATE", "PREFIX", "ARCHIVED", "ORPHAN"]


def test_a_branch_is_explained_once():
    out = lines(state(["feature/x", "feat/x"], live=["x"]))
    assert not any(line.startswith("ORPHAN") for line in out)


def test_unpushed_names_the_worktree_branch_with_its_count():
    s = state(["feature/x"], live=["x"], worktrees=[wt("x", "feature/x")])
    s.unique = {"feature/x": 2, "feature/other": 5}
    assert lines(s) == ["UNPUSHED feature/x 2"]


def test_unpushed_ignores_branches_without_a_worktree():
    s = state(["feature/x"], live=["x"])
    s.unique = {"feature/x": 2}
    assert lines(s) == ["branches: clean"]


def test_dirty_worktree():
    w = wt("x", "feature/x")
    s = state(["feature/x"], live=["x"], worktrees=[w])
    s.dirty = {w.path: True, "/r": False}
    assert lines(s) == [f"DIRTY {w.path} uncommitted changes"]


def test_task_merged():
    s = state(["feature/x", "feature/x-t1-1"], live=["x"])
    s.merged_tasks = {"feature/x-t1-1"}
    assert lines(s) == ["TASK-MERGED feature/x-t1-1 contained in its EPIC or develop"]


def test_new_findings_follow_the_table_order():
    w = wt("x", "feature/x")
    s = state(["feature/x", "feature/x-t1-1", "feature/lost", "feat/y"], live=["x"], worktrees=[w])
    s.merged_tasks = {"feature/x-t1-1"}
    s.unique = {"feature/x": 1}
    s.dirty = {w.path: True}
    codes = [line.split()[0] for line in lines(s)]
    assert codes == ["PREFIX", "TASK-MERGED", "ORPHAN", "UNPUSHED", "DIRTY"]


def test_a_task_branch_of_an_archived_epic_is_explained_once():
    s = state(["feature/x-t1-1"], archived=["x"])
    s.merged_tasks = {"feature/x-t1-1"}
    assert [line.split()[0] for line in lines(s)] == ["ARCHIVED", "TASK-MERGED"]


# ---- the script on real repositories ---------------------------------------------------------------


def _env(tmp_path) -> dict[str, str]:
    return {
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@t",
        **stubs.bare_env(PATH=stubs.system_path()),
        "HOME": str(tmp_path),
    }


def _make_repo(tmp_path) -> tuple[Path, Path, dict[str, str]]:
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(remote)], check=True)
    work = tmp_path / "work"
    subprocess.run(["git", "init", "-q", "-b", "develop", str(work)], check=True)
    env = _env(tmp_path)
    for args in (
        ["remote", "add", "origin", str(remote)],
        ["commit", "-q", "--allow-empty", "-m", "b"],
        ["push", "-q", "origin", "develop"],
    ):
        subprocess.run(["git", "-C", str(work), *args], check=True, env=env)
    return remote, work, env


def _census(work: Path, env: dict[str, str], *flags: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "census.py"), "--repo", str(work), *flags],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_summary_prints_clean(tmp_path):
    _, work, env = _make_repo(tmp_path)
    run = _census(work, env, "--summary")
    assert run.returncode == 0
    assert "branches: clean" in run.stdout.splitlines()


def test_summary_counts_the_findings(tmp_path):
    _, work, env = _make_repo(tmp_path)
    for name in ("feat/a", "feat/b"):
        subprocess.run(["git", "-C", str(work), "branch", name], check=True, env=env)
    run = _census(work, env, "--summary")
    assert run.returncode == 0
    assert "branches: 2 findings, run make branches" in run.stdout.splitlines()
    assert not any(line.startswith("PREFIX") for line in run.stdout.splitlines())


def test_exit_2_with_one_stderr_line_when_git_cannot_be_read(tmp_path):
    nowhere = tmp_path / "nowhere"
    nowhere.mkdir()
    run = _census(nowhere, _env(tmp_path), "--summary")
    assert run.returncode == 2
    assert len(run.stderr.strip().splitlines()) == 1
    assert run.stdout == ""


def test_stale_remote_line_when_the_fetch_fails(tmp_path):
    remote, work, env = _make_repo(tmp_path)
    remote.rename(tmp_path / "gone.git")
    run = _census(work, env, "--summary")
    assert run.returncode == 0
    assert "branches: remote not read, results may be stale" in run.stdout.splitlines()


def test_the_census_fetches_first_and_changes_no_local_branch(tmp_path):
    remote, work, env = _make_repo(tmp_path)
    other = tmp_path / "other"
    subprocess.run(["git", "clone", "-q", str(remote), str(other)], check=True, env=env)
    subprocess.run(
        ["git", "-C", str(other), "push", "-q", "origin", "develop:feature/new"],
        check=True,
        env=env,
    )
    before = subprocess.run(
        ["git", "-C", str(work), "for-each-ref", "refs/heads"],
        capture_output=True,
        text=True,
        env=env,
        check=True,
    ).stdout
    run = _census(work, env)
    assert "ORPHAN feature/new no live EPIC, no open PR" in run.stdout  # seen only after the fetch
    after = subprocess.run(
        ["git", "-C", str(work), "for-each-ref", "refs/heads"],
        capture_output=True,
        text=True,
        env=env,
        check=True,
    ).stdout
    assert before == after


def test_script_on_a_real_repository(tmp_path):
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(remote)], check=True)
    work = tmp_path / "work"
    subprocess.run(["git", "init", "-q", "-b", "develop", str(work)], check=True)
    env = _env(tmp_path)
    for args in (
        ["remote", "add", "origin", str(remote)],
        ["commit", "-q", "--allow-empty", "-m", "b"],
        ["push", "-q", "origin", "develop"],
        ["branch", "feat/stray"],
    ):
        subprocess.run(["git", "-C", str(work), *args], check=True, env=env)
    (work / "openspec/changes/live-one").mkdir(parents=True)
    run = subprocess.run(
        [sys.executable, str(SCRIPTS / "census.py"), "--repo", str(work)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert run.returncode == 0
    findings = [
        line for line in run.stdout.splitlines() if line != census.STALE
    ]  # `gh` may not read a temp repo
    assert findings == ["PREFIX feat/stray forbidden prefix"]


def test_make_branches_runs_the_census_and_exits_zero(tmp_path):
    root = Path(__file__).resolve().parent.parent
    env = dict(environment())
    if (
        stubs.WINDOWS
    ):  # there `python3` is absent, or the Microsoft Store's stand-in that runs nothing
        stubs.install(
            tmp_path,
            "python3",
            "import subprocess\nsys.exit(subprocess.call([sys.executable, *sys.argv[1:]]))",
        )
        env = stubs.env(tmp_path)
    run = subprocess.run(
        ["make", "-s", "branches"], cwd=root, env=env, capture_output=True, text=True, check=False
    )
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip()  # findings, or `branches: clean`


# ---- invariants over generated states -------------------------------------------------------------

IDS = ["x", "foo", "foo-bar", "bar", "evidence-scope"]
EXTRAS = ["feat/{}", "{}", "claude/{}", "worktree/{}"]


@st.composite
def duplicate_states(draw):
    """INV-1: every write path that adds a branch or worktree for a live id (Orca, the bot, a rename,
    a fetch of a remote `x`, tool auto-names), plus decoys that must stay silent."""
    live = draw(st.lists(st.sampled_from(IDS), unique=True, max_size=len(IDS)))
    branches: set[str] = set()
    worktrees: list[Worktree] = []
    expected: set[str] = set()
    for id_ in live:
        if draw(st.booleans()):
            branches.add(f"feature/{id_}")
        if draw(st.booleans()):
            worktrees.append(wt(id_, f"feature/{id_}"))
        if draw(st.booleans()):
            branches.add(f"feature/{id_}-t{draw(st.integers(1, 3))}-{draw(st.integers(1, 3))}")
        extra_branches = draw(st.lists(st.sampled_from(EXTRAS), unique=True, max_size=len(EXTRAS)))
        branches.update(e.format(id_) for e in extra_branches)
        second_wt = draw(st.booleans()) and any(w.name == id_ for w in worktrees)
        if second_wt:
            worktrees.append(wt(f"{id_}-copy", f"feature/{id_}"))
        if extra_branches or second_wt:
            expected.add(id_)
    for id_ in draw(st.lists(st.sampled_from(IDS), unique=True, max_size=3)):  # decoys: not live
        if id_ not in live:
            branches.add(f"feat/{id_}")
    return state(branches, live=live, worktrees=worktrees), expected


@settings(max_examples=300, deadline=None)
@given(duplicate_states())
def test_inv1_duplicate_is_reported_for_exactly_the_live_ids_with_a_second_branch_or_worktree(case):
    s, expected = case
    reported = {f.ref for f in census.classify(s) if f.code == "DUPLICATE"}
    assert reported == expected


@st.composite
def remote_states(draw):
    """INV-2: any set of remote branches (a push, a force-push, a mirror push, a fetch)."""
    live = draw(st.lists(st.sampled_from(IDS), unique=True, max_size=3))
    archived = [
        i for i in draw(st.lists(st.sampled_from(IDS), unique=True, max_size=3)) if i not in live
    ]
    names = set()
    for id_ in IDS:
        names.add(
            draw(
                st.sampled_from([f"feature/{id_}", f"feat/{id_}", id_, f"feature/{id_}-t1-1", "x"])
            )
        )
    names |= set(
        draw(
            st.lists(
                st.sampled_from(
                    [
                        "release/1",
                        "hotfix/2",
                        "feature/pr-head",
                        "feature/lost",
                        "develop",
                        "main",
                        "releases",
                        "dependabot/npm",
                    ]
                ),
                unique=True,
            )
        )
    )
    prs = draw(st.lists(st.sampled_from(sorted(names)), unique=True)) if names else []
    merged = [n for n in names if n.startswith(("release/", "hotfix/")) and draw(st.booleans())]
    s = state([], live=live, archived=archived, prs=prs, merged=merged)
    s.local_branches = set()
    s.remote_branches = set(names)
    return s


def _accounted(s: RepoState, b: str) -> bool:
    if b in census.BASES or b in s.pr_heads:
        return True
    if census.epic_of(b, s.live_ids):
        return True
    return b.startswith(("release/", "hotfix/")) and b not in s.merged_into_main


@settings(max_examples=300, deadline=None)
@given(remote_states())
def test_inv2_every_remote_branch_is_accounted_for_or_in_a_finding(s):
    findings = census.classify(s)
    named = {f.ref for f in findings} | {f.detail for f in findings}
    orphans = {f.ref for f in findings if f.code == "ORPHAN"}
    for b in s.remote_branches:
        if _accounted(s, b):
            assert b not in orphans, b
        else:
            assert b in named, b


# --- claims (`branch-discipline` D-11): STALE-CLAIM is a finding, CLAIMED is information ----------

HOST = "h1"


def _claim(pid=4242, host=HOST, kind="build") -> Claim:
    return Claim(kind=kind, holder="me@h1:build", pid=pid, host=host, time=1000.0)


def _claimed_state(dirty: bool) -> tuple[RepoState, Worktree]:
    w = wt("x", "feature/x")
    s = state(["feature/x"], live=["x"], worktrees=[w])
    s.dirty = {w.path: dirty, "/r": False}
    return s, w


def _classify(s, claims, alive):
    return [f.line() for f in census.classify(s, claims=claims, host=HOST, alive=alive)]


def test_stale_claim_dead_holder_over_a_dirty_tree():
    s, w = _claimed_state(dirty=True)
    got = _classify(s, {w.path: _claim()}, alive=lambda pid: False)
    assert got[0] == f"DIRTY {w.path} uncommitted changes"  # STALE-CLAIM follows DIRTY
    assert len(got) == 2
    assert got[1].startswith(f"STALE-CLAIM {w.path} build ")


def test_no_stale_claim_over_a_clean_tree():
    s, w = _claimed_state(dirty=False)
    assert _classify(s, {w.path: _claim()}, alive=lambda pid: False) == []


def test_no_stale_claim_when_the_holder_is_live():
    s, w = _claimed_state(dirty=True)
    got = _classify(s, {w.path: _claim()}, alive=lambda pid: True)
    assert got == [f"DIRTY {w.path} uncommitted changes"]


def test_no_stale_claim_for_a_claim_from_another_host_or_without_a_pid():
    s, w = _claimed_state(dirty=True)
    for claim in (_claim(host="other"), _claim(pid=None)):
        got = _classify(s, {w.path: claim}, alive=lambda pid: False)
        assert got == [f"DIRTY {w.path} uncommitted changes"]


def test_claimed_line_shows_worktree_kind_and_age():
    got = census.claimed_lines({"/r/.worktrees/x": _claim()}, now=1090.0)
    assert got == ["CLAIMED /r/.worktrees/x build 90s"]


def _no_stale(run: subprocess.CompletedProcess) -> list[str]:
    return [
        ln for ln in run.stdout.splitlines() if ln != census.STALE
    ]  # `gh` may not read a temp repo


def _write_dead_claim(work: Path) -> None:
    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()
    claim = {
        "kind": "build",
        "holder": "me@h:build",
        "pid": dead.pid,
        "host": socket.gethostname(),
        "time": time.time() - 30,
    }
    (work / ".git" / "claim").write_text(json.dumps(claim))


def test_claimed_lines_only_with_the_claims_flag_and_never_counted(tmp_path):
    _, work, env = _make_repo(tmp_path)
    _write_dead_claim(work)
    plain = _census(work, env)
    assert not any(ln.startswith("CLAIMED") for ln in plain.stdout.splitlines())
    shown = _census(work, env, "--claims")
    claimed = [ln for ln in shown.stdout.splitlines() if ln.startswith("CLAIMED")]
    assert len(claimed) == 1
    assert claimed[0].startswith(f"CLAIMED {work.as_posix()} build 3")
    assert "branches: clean" in shown.stdout.splitlines()  # claims are information, not findings
    summary = _census(work, env, "--summary", "--claims")
    assert _no_stale(summary) == ["branches: clean"]


def test_stale_claim_through_the_script_over_a_dirty_tree(tmp_path):
    _, work, env = _make_repo(tmp_path)
    _write_dead_claim(work)
    (work / "f.txt").write_text("x")
    out = _no_stale(_census(work, env))
    assert [ln.split()[0] for ln in out] == ["DIRTY", "STALE-CLAIM"]
    assert out[1].startswith(f"STALE-CLAIM {work.as_posix()} build ")
    assert _no_stale(_census(work, env, "--summary")) == ["branches: 2 findings, run make branches"]


def test_a_dirty_worktree_under_a_non_ascii_path_is_found_and_printed_in_utf8(tmp_path):
    """git prints paths in UTF-8; read in a Windows code page the folder is not found and never dirty."""
    _, work, env = _make_repo(tmp_path)
    other = tmp_path / "équipe→"
    subprocess.run(
        ["git", "-C", str(work), "worktree", "add", "-q", "-b", "feature/e", str(other)],
        check=True,
        env=env,
    )
    (other / "f.txt").write_text("x")
    run = subprocess.run(
        [sys.executable, str(SCRIPTS / "census.py"), "--repo", str(work)],
        capture_output=True,
        env=env,
    )
    assert run.returncode == 0, run.stderr
    assert (
        f"DIRTY {other.as_posix()} uncommitted changes" in run.stdout.decode("utf-8").splitlines()
    )
