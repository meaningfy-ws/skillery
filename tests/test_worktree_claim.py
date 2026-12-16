"""`worktree_claim.py`: one writer per worktree (`branch-discipline` D-11; `roadmap-lead` D-2, INV-4).

Examples run the script against temporary repositories; the caller pid is injected through
`WORKTREE_CLAIM_PID`, dead pids are those of subprocesses that have ended. One Hypothesis property
covers the decision rule; one example races two real processes.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "skills/meaningfy-git-workflow/scripts"
SCRIPT = SCRIPTS / "worktree_claim.py"
sys.path.insert(0, str(SCRIPTS))

import worktree_claim as wc  # noqa: E402


def run(wt: Path, *args: str, pid: int | None = None, env_extra: dict | None = None):
    env = {**os.environ}
    env.pop("ORCA_HOOK_AGENT_PID", None)
    if pid is not None:
        env["WORKTREE_CLAIM_PID"] = str(pid)
    env.update(env_extra or {})
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--worktree", str(wt), *args],
        capture_output=True, text=True, env=env, timeout=60,
    )


@pytest.fixture
def wt(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "t@t"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "t"], check=True)
    (tmp_path / "a.txt").write_text("a")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "init"], check=True)
    return tmp_path


@pytest.fixture
def dead_pid():
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


@pytest.fixture
def live_pids():
    procs = [subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"]) for _ in range(2)]
    yield [p.pid for p in procs]
    for p in procs:
        p.terminate()
        p.wait()


def dirty(wt: Path):
    (wt / "a.txt").write_text("changed")


def test_free_worktree_is_taken_and_shown(wt, live_pids):
    r = run(wt, "take", "shape", "--holder", "h1", "--task", "t1", pid=live_pids[0])
    assert r.returncode == 0, r.stderr
    show = run(wt, "show", "--json")
    data = json.loads(show.stdout)
    assert data["kind"] == "shape" and data["holder"] == "h1" and data["task"] == "t1"
    assert data["pid"] == live_pids[0] and data["host"]
    claim = wc.read_claim(wt)
    assert claim is not None and claim.holder == "h1" and claim.task == "t1"


def test_read_claim_of_free_worktree_is_none(wt):
    assert wc.read_claim(wt) is None


def test_planner_meets_shaping_session(wt, live_pids):
    assert run(wt, "take", "shape", "--holder", "shaper", pid=live_pids[0]).returncode == 0
    r = run(wt, "take", "plan", "--holder", "bot", pid=live_pids[1])
    assert r.returncode == 1
    assert "shaper" in r.stderr and len(r.stderr.strip().splitlines()) == 1
    assert wc.read_claim(wt).holder == "shaper"


def test_dead_claim_over_clean_tree_is_taken(wt, dead_pid, live_pids):
    assert run(wt, "take", "build", "--holder", "old", pid=dead_pid).returncode == 0
    assert run(wt, "take", "build", "--holder", "new", pid=live_pids[0]).returncode == 0
    assert wc.read_claim(wt).holder == "new"


def test_dead_claim_over_dirty_tree_is_refused(wt, dead_pid, live_pids):
    assert run(wt, "take", "build", "--holder", "old", pid=dead_pid).returncode == 0
    dirty(wt)
    r = run(wt, "take", "build", "--holder", "new", pid=live_pids[0])
    assert r.returncode == 1 and "old" in r.stderr
    assert wc.read_claim(wt).holder == "old"


def test_ignored_files_do_not_make_the_tree_dirty(wt, dead_pid, live_pids):
    (wt / ".gitignore").write_text(".venv/\n")
    subprocess.run(["git", "-C", str(wt), "add", "."], check=True)
    subprocess.run(["git", "-C", str(wt), "commit", "-qm", "ig"], check=True)
    (wt / ".venv").mkdir()
    (wt / ".venv" / "x").write_text("x")
    assert run(wt, "take", "build", "--holder", "old", pid=dead_pid).returncode == 0
    assert run(wt, "take", "build", "--holder", "new", pid=live_pids[0]).returncode == 0


def test_resumed_session_retakes_own_claim_over_dirty_tree(wt, dead_pid, live_pids):
    assert run(wt, "take", "shape", "--holder", "me", pid=dead_pid).returncode == 0
    dirty(wt)
    assert run(wt, "take", "shape", "--holder", "me", pid=live_pids[0]).returncode == 0
    assert wc.read_claim(wt).pid == live_pids[0]


@pytest.mark.parametrize("kind", ["plan", "stage"])
def test_plan_and_stage_never_retake_dead_claim_over_dirty_tree(wt, dead_pid, live_pids, kind):
    assert run(wt, "take", kind, "--holder", "bot", pid=dead_pid).returncode == 0
    dirty(wt)
    assert run(wt, "take", kind, "--holder", "bot", pid=live_pids[0]).returncode == 1
    assert wc.read_claim(wt).pid == dead_pid


def test_plan_dead_claim_over_clean_tree_is_taken(wt, dead_pid, live_pids):
    assert run(wt, "take", "plan", "--holder", "bot", pid=dead_pid).returncode == 0
    assert run(wt, "take", "plan", "--holder", "bot", pid=live_pids[0]).returncode == 0


def test_live_pid_under_same_holder_string_is_another_session(wt, live_pids):
    assert run(wt, "take", "build", "--holder", "same", pid=live_pids[0]).returncode == 0
    assert run(wt, "take", "build", "--holder", "same", pid=live_pids[1]).returncode == 1


def test_same_pid_retakes_own_live_claim(wt, live_pids):
    assert run(wt, "take", "build", "--holder", "a", pid=live_pids[0]).returncode == 0
    assert run(wt, "take", "build", "--holder", "b", pid=live_pids[0]).returncode == 0


def test_claim_without_pid_is_live_until_released(wt, live_pids):
    env = {"WORKTREE_CLAIM_PID": "none"}
    assert run(wt, "take", "build", "--holder", "nopid", env_extra=env).returncode == 0
    assert wc.read_claim(wt).pid is None
    assert run(wt, "take", "build", "--holder", "x", pid=live_pids[0]).returncode == 1


def test_claim_from_another_host_is_live(wt, dead_pid, live_pids):
    assert run(wt, "take", "build", "--holder", "far", pid=dead_pid).returncode == 0
    path = Path(subprocess.run(["git", "-C", str(wt), "rev-parse", "--absolute-git-dir"],
                               capture_output=True, text=True, check=True).stdout.strip()) / "claim"
    data = json.loads(path.read_text())
    data["host"] = "elsewhere.invalid"
    path.write_text(json.dumps(data))
    assert run(wt, "take", "build", "--holder", "x", pid=live_pids[0]).returncode == 1


def test_unreadable_claim_reads_as_live_unknown(wt, live_pids):
    assert run(wt, "take", "build", "--holder", "a", pid=live_pids[0]).returncode == 0
    path = Path(subprocess.run(["git", "-C", str(wt), "rev-parse", "--absolute-git-dir"],
                               capture_output=True, text=True, check=True).stdout.strip()) / "claim"
    path.write_text("{not json")
    r = run(wt, "take", "build", "--holder", "b", pid=live_pids[1])
    assert r.returncode == 1 and "unknown" in r.stderr
    assert run(wt, "release", "--force").returncode == 0
    assert wc.read_claim(wt) is None


def test_release_by_holder_frees_the_worktree(wt, live_pids):
    run(wt, "take", "build", "--holder", "a", pid=live_pids[0])
    assert run(wt, "release", pid=live_pids[0]).returncode == 0
    assert wc.read_claim(wt) is None
    assert run(wt, "take", "build", "--holder", "b", pid=live_pids[1]).returncode == 0


def test_release_by_non_holder_is_refused_naming_holder(wt, live_pids):
    run(wt, "take", "build", "--holder", "owner", pid=live_pids[0])
    r = run(wt, "release", "--holder", "other", pid=live_pids[1])
    assert r.returncode == 1 and "owner" in r.stderr
    assert wc.read_claim(wt).holder == "owner"


def test_release_force_by_a_person(wt, live_pids):
    run(wt, "take", "build", "--holder", "owner", pid=live_pids[0])
    assert run(wt, "release", "--force", "--holder", "person", pid=live_pids[1]).returncode == 0
    assert wc.read_claim(wt) is None


def test_not_a_git_repository_exits_2(tmp_path):
    r = run(tmp_path, "take", "build")
    assert r.returncode == 2 and r.stdout == ""


def test_linked_worktree_has_its_own_claim(wt, live_pids, tmp_path_factory):
    other = tmp_path_factory.mktemp("linked") / "wt2"
    subprocess.run(["git", "-C", str(wt), "worktree", "add", "-q", "-b", "x", str(other)], check=True)
    assert run(wt, "take", "build", "--holder", "a", pid=live_pids[0]).returncode == 0
    assert run(other, "take", "build", "--holder", "b", pid=live_pids[1]).returncode == 0
    assert wc.read_claim(other).holder == "b" and wc.read_claim(wt).holder == "a"


def test_two_processes_take_at_once_exactly_one_wins(wt, live_pids):
    procs = [
        subprocess.Popen(
            [sys.executable, str(SCRIPT), "--worktree", str(wt), "take", "build", "--holder", f"h{i}"],
            env={**os.environ, "WORKTREE_CLAIM_PID": str(pid)},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        for i, pid in enumerate(live_pids)
    ]
    for p in procs:
        p.communicate(timeout=60)
    assert sorted(p.returncode for p in procs) == [0, 1]


# --- INV-4: the decision rule -------------------------------------------------------------------

KINDS = ["shape", "plan", "stage", "build", "other"]
HOLDERS = ["a", "b"]
CALLER_PID = 100


@st.composite
def claims(draw):
    return wc.Claim(
        kind=draw(st.sampled_from(KINDS)),
        holder=draw(st.sampled_from(HOLDERS)),
        pid=draw(st.sampled_from([None, 100, 200, 300])),
        host=draw(st.sampled_from(["h", "other"])),
        time=0.0,
        task=None,
    )


@given(
    existing=st.one_of(st.none(), claims()),
    kind=st.sampled_from(KINDS),
    holder=st.sampled_from(HOLDERS),
    is_dirty=st.booleans(),
    alive_pids=st.sets(st.sampled_from([200, 300])),
)
@settings(max_examples=300, deadline=None)
def test_inv4_decision_rule(existing, kind, holder, is_dirty, alive_pids):
    alive = lambda pid: pid == CALLER_PID or pid in alive_pids  # noqa: E731
    ok, _ = wc.decide(existing, caller_pid=CALLER_PID, holder=holder, kind=kind, host="h",
                      dirty=is_dirty, alive=alive)
    if existing is None:
        assert ok
        return
    live = existing.host != "h" or existing.pid is None or alive(existing.pid)
    own_pid = existing.pid == CALLER_PID
    if live and not own_pid:
        assert not ok  # a live other-holder claim is never taken (and so at most one live claim)
    dead = not live
    if dead and is_dirty and (kind in ("plan", "stage") or existing.kind in ("plan", "stage")):
        assert not ok  # whatever the holder string
    if dead and is_dirty and kind not in ("plan", "stage") and existing.kind not in ("plan", "stage"):
        assert ok == (existing.holder == holder)
    if dead and not is_dirty:
        assert ok
    if own_pid:
        assert ok
