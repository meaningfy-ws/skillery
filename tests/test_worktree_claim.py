"""`worktree_claim.py`: one writer per worktree (`branch-discipline` D-11; `roadmap-lead` D-2, INV-4).

Examples run the script against temporary repositories; the caller pid is injected through
`WORKTREE_CLAIM_PID`, dead pids are those of subprocesses that have ended. One Hypothesis property
covers the decision rule; one example races two real processes.
"""

import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.config_resolver import environment

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "skills/meaningfy-git-workflow/scripts"
SCRIPT = SCRIPTS / "worktree_claim.py"
sys.path.insert(0, str(SCRIPTS))

import worktree_claim as wc  # noqa: E402


def run(wt: Path, *args: str, pid: int | None = None, env_extra: dict | None = None):
    env = {**environment()}
    env.pop("ORCA_HOOK_AGENT_PID", None)
    if pid is not None:
        env["WORKTREE_CLAIM_PID"] = str(pid)
    env.update(env_extra or {})
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--worktree", str(wt), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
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
    procs = [
        subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"]) for _ in range(2)
    ]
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
    assert data["kind"] == "shape"
    assert data["holder"] == "h1"
    assert data["task"] == "t1"
    assert data["pid"] == live_pids[0]
    assert data["host"]
    claim = wc.read_claim(wt)
    assert claim is not None
    assert claim.holder == "h1"
    assert claim.task == "t1"


def test_read_claim_of_free_worktree_is_none(wt):
    assert wc.read_claim(wt) is None


def test_planner_meets_shaping_session(wt, live_pids):
    assert run(wt, "take", "shape", "--holder", "shaper", pid=live_pids[0]).returncode == 0
    r = run(wt, "take", "plan", "--holder", "bot", pid=live_pids[1])
    assert r.returncode == 1
    assert "shaper" in r.stderr
    assert len(r.stderr.strip().splitlines()) == 1
    assert wc.read_claim(wt).holder == "shaper"


def test_dead_claim_over_clean_tree_is_taken(wt, dead_pid, live_pids):
    assert run(wt, "take", "build", "--holder", "old", pid=dead_pid).returncode == 0
    assert run(wt, "take", "build", "--holder", "new", pid=live_pids[0]).returncode == 0
    assert wc.read_claim(wt).holder == "new"


def test_dead_claim_over_dirty_tree_is_refused(wt, dead_pid, live_pids):
    assert run(wt, "take", "build", "--holder", "old", pid=dead_pid).returncode == 0
    dirty(wt)
    r = run(wt, "take", "build", "--holder", "new", pid=live_pids[0])
    assert r.returncode == 1
    assert "old" in r.stderr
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
    path = (
        Path(
            subprocess.run(
                ["git", "-C", str(wt), "rev-parse", "--absolute-git-dir"],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
        )
        / "claim"
    )
    data = json.loads(path.read_text())
    data["host"] = "elsewhere.invalid"
    path.write_text(json.dumps(data))
    assert run(wt, "take", "build", "--holder", "x", pid=live_pids[0]).returncode == 1


def test_unreadable_claim_reads_as_live_unknown(wt, live_pids):
    assert run(wt, "take", "build", "--holder", "a", pid=live_pids[0]).returncode == 0
    path = (
        Path(
            subprocess.run(
                ["git", "-C", str(wt), "rev-parse", "--absolute-git-dir"],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
        )
        / "claim"
    )
    path.write_text("{not json")
    r = run(wt, "take", "build", "--holder", "b", pid=live_pids[1])
    assert r.returncode == 1
    assert "unknown" in r.stderr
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
    assert r.returncode == 1
    assert "owner" in r.stderr
    assert wc.read_claim(wt).holder == "owner"


def test_release_force_by_a_person(wt, live_pids):
    run(wt, "take", "build", "--holder", "owner", pid=live_pids[0])
    assert run(wt, "release", "--force", "--holder", "person", pid=live_pids[1]).returncode == 0
    assert wc.read_claim(wt) is None


def test_not_a_git_repository_exits_2(tmp_path):
    r = run(tmp_path, "take", "build")
    assert r.returncode == 2
    assert r.stdout == ""


def test_linked_worktree_has_its_own_claim(wt, live_pids, tmp_path_factory):
    other = tmp_path_factory.mktemp("linked") / "wt2"
    subprocess.run(
        ["git", "-C", str(wt), "worktree", "add", "-q", "-b", "x", str(other)], check=True
    )
    assert run(wt, "take", "build", "--holder", "a", pid=live_pids[0]).returncode == 0
    assert run(other, "take", "build", "--holder", "b", pid=live_pids[1]).returncode == 0
    assert wc.read_claim(other).holder == "b"
    assert wc.read_claim(wt).holder == "a"


def test_two_processes_take_at_once_exactly_one_wins(wt, live_pids):
    procs = [
        subprocess.Popen(
            [
                sys.executable,
                str(SCRIPT),
                "--worktree",
                str(wt),
                "take",
                "build",
                "--holder",
                f"h{i}",
            ],
            env={**environment(), "WORKTREE_CLAIM_PID": str(pid)},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for i, pid in enumerate(live_pids)
    ]
    for p in procs:
        p.communicate(timeout=60)
    assert sorted(p.returncode for p in procs) == [0, 1]


# --- identity and liveness across turns: a session's process ends and is resumed (#741, #919) -----

proc_only = pytest.mark.skipif(not Path("/proc/self/environ").exists(), reason="reads /proc")


def session_run(wt: Path, *args: str, pid: int, session: str):
    """The CLI as an agent session calls it: its pid of this turn and the session id that stays. The Orca
    id is the same for all: a `claude` started from a session's shell inherits it."""
    env = {k: v for k, v in environment().items() if k != "WORKTREE_CLAIM_PID"}
    env.update(
        {
            "ORCA_HOOK_AGENT_PID": str(pid),
            "CLAUDE_CODE_SESSION_ID": session,
            "ORCA_AGENT_SESSION_ID": "orca",
        }
    )
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--worktree", str(wt), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )


def test_a_session_releases_its_claim_in_a_later_turn(wt, dead_pid, live_pids):
    assert session_run(wt, "take", "stage", pid=dead_pid, session="s1").returncode == 0
    r = session_run(wt, "release", pid=live_pids[0], session="s1")
    assert (r.returncode, r.stdout) == (0, "released\n"), r.stderr
    assert wc.read_claim(wt) is None


def test_a_nested_session_neither_takes_nor_releases_a_live_claim(wt, live_pids):
    assert session_run(wt, "take", "stage", pid=live_pids[0], session="lead").returncode == 0
    assert session_run(wt, "take", "build", pid=live_pids[1], session="nested").returncode == 1
    assert session_run(wt, "release", pid=live_pids[1], session="nested").returncode == 1
    assert wc.read_claim(wt).kind == "stage"


@pytest.mark.parametrize("earlier", ["dead", "live"])
def test_another_session_with_the_same_holder_string_does_not_release(
    wt, dead_pid, live_pids, earlier
):
    pid = dead_pid if earlier == "dead" else live_pids[0]
    assert session_run(wt, "take", "stage", pid=pid, session="s1").returncode == 0
    assert session_run(wt, "release", pid=live_pids[1], session="s2").returncode == 1
    assert wc.read_claim(wt) is not None


def test_a_resumed_stage_session_retakes_its_own_claim_over_a_dirty_tree(wt, dead_pid, live_pids):
    assert session_run(wt, "take", "stage", pid=dead_pid, session="s1").returncode == 0
    dirty(wt)
    assert session_run(wt, "take", "stage", pid=live_pids[0], session="s2").returncode == 1
    assert session_run(wt, "take", "stage", pid=live_pids[0], session="s1").returncode == 0


def test_the_session_is_shown_only_when_recorded(wt, live_pids):
    assert session_run(wt, "take", "stage", pid=live_pids[0], session="s1").returncode == 0
    assert json.loads(run(wt, "show", "--json").stdout)["session"] == "s1"
    run(wt, "release", "--force")
    run(wt, "take", "stage", pid=live_pids[0], env_extra={"CLAUDE_CODE_SESSION_ID": "s1"})
    assert "session" not in json.loads(
        run(wt, "show", "--json").stdout
    )  # WORKTREE_CLAIM_PID is the whole identity


@pytest.fixture
def agent(tmp_path_factory):
    """Starts a process that looks like a `claude` agent, in a folder, resumed from a session."""
    link = tmp_path_factory.mktemp("bin") / "claude"
    link.symlink_to(Path(sys.executable).resolve())
    started = []

    def start(cwd: Path, session: str = "worker"):
        p = subprocess.Popen(
            [
                str(link),
                "-c",
                "print(flush=True); import time; time.sleep(120)",
                f"--resume={session}",
            ],
            cwd=cwd,
            stdout=subprocess.PIPE,
        )
        p.stdout.readline()
        started.append(p)
        return p

    yield start
    for p in started:
        p.kill()
        p.wait()
        p.stdout.close()


@pytest.fixture
def lead():
    """A session id no other process has: the claim's check reads every process of the machine."""
    return f"lead-{uuid.uuid4()}"


@proc_only
def test_a_claim_lives_while_a_worker_runs_in_its_worktree(wt, dead_pid, live_pids, agent, lead):
    assert session_run(wt, "take", "stage", pid=dead_pid, session=lead).returncode == 0
    (wt / "sub").mkdir()
    worker = agent(wt / "sub")
    assert wc.claim_live(wc.read_claim(wt), wt)
    r = session_run(wt, "take", "stage", pid=live_pids[0], session="other")
    assert r.returncode == 1
    assert "held by" in r.stderr
    worker.kill()
    worker.wait()
    assert not wc.claim_live(wc.read_claim(wt), wt)
    assert session_run(wt, "take", "stage", pid=live_pids[0], session="other").returncode == 0


@proc_only
def test_a_claim_lives_while_its_session_runs_under_a_new_pid(
    wt, dead_pid, agent, lead, tmp_path_factory
):
    assert session_run(wt, "take", "stage", pid=dead_pid, session=lead).returncode == 0
    elsewhere = tmp_path_factory.mktemp("bot")
    agent(elsewhere, "another")
    assert not wc.claim_live(wc.read_claim(wt), wt)
    agent(elsewhere, lead)
    assert wc.claim_live(wc.read_claim(wt), wt)


@proc_only
def test_a_worker_counts_for_its_epic_worktree_only(wt, dead_pid, agent):
    """A task worktree `<id>--t<n>-<m>` belongs to the EPIC's; the main checkout around both does not."""
    trees = {n: wt / ".worktrees" / n for n in ("x", "x--t1-2", "xy")}
    for name, path in trees.items():
        subprocess.run(
            ["git", "-C", str(wt), "worktree", "add", "-q", "-b", name, str(path)], check=True
        )
    for path in (wt, trees["x"], trees["xy"]):
        assert run(path, "take", "stage", pid=dead_pid).returncode == 0
    agent(trees["x--t1-2"])
    assert wc.claim_live(wc.read_claim(trees["x"]), trees["x"])
    assert not wc.claim_live(wc.read_claim(trees["xy"]), trees["xy"])
    assert not wc.claim_live(wc.read_claim(wt), wt)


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
    ok, _ = wc.decide(
        existing,
        caller_pid=CALLER_PID,
        holder=holder,
        kind=kind,
        host="h",
        dirty=is_dirty,
        alive=alive,
    )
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
    if (
        dead
        and is_dirty
        and kind not in ("plan", "stage")
        and existing.kind not in ("plan", "stage")
    ):
        assert ok == (existing.holder == holder)
    if dead and not is_dirty:
        assert ok
    if own_pid:
        assert ok


# --- Windows: no fcntl, no /proc; a process is told apart by its start time ----------------------

windows = pytest.mark.skipif(os.name != "nt", reason="the Windows process check")


def test_the_claude_ancestor_is_found_by_name_and_start_order():
    """Each row is pid: (parent pid, image name, start); a parent started after its child is a reused pid."""
    table = {10: (8, "bash.exe", 300), 8: (6, "claude.exe", 200), 6: (1, "explorer.exe", 100)}
    assert wc._claude_ancestor(10, table) == 8
    assert wc._claude_ancestor(10, {10: (8, "bash.exe", 300), 8: (6, "claude.exe", 400)}) is None
    assert wc._claude_ancestor(10, {10: (8, "bash.exe", 300)}) is None


def test_a_worktree_under_a_non_ascii_path_is_claimed(tmp_path, live_pids):
    """git prints the git dir in UTF-8; a Windows code page would turn `é` into another path."""
    wt = tmp_path / "équipe"
    subprocess.run(["git", "init", "-q", str(wt)], check=True)
    r = run(wt, "take", "build", pid=live_pids[0])
    assert r.returncode == 0, r.stderr
    assert json.loads(run(wt, "show", "--json").stdout)["pid"] == live_pids[0]


@windows
def test_windows_pid_check_tells_a_live_a_dead_and_a_reused_pid(dead_pid, live_pids):
    started = wc.pid_started(live_pids[0])
    assert started is not None
    assert wc.pid_alive(live_pids[0]) and wc.pid_alive(live_pids[0], started)
    assert not wc.pid_alive(dead_pid)
    assert not wc.pid_alive(live_pids[0], started + 1)  # the same pid, another process


@windows
def test_a_reused_pid_is_neither_the_holder_nor_live(wt, live_pids):
    gdir = Path(
        subprocess.run(
            ["git", "-C", str(wt), "rev-parse", "--absolute-git-dir"],
            capture_output=True,
            text=True,
        ).stdout.strip()
    )
    earlier = {
        "kind": "plan",
        "holder": "old",
        "pid": live_pids[0],
        "host": wc.socket.gethostname(),
        "time": 0.0,
        "task": None,
        "started": 1,
    }
    (gdir / "claim").write_text(json.dumps(earlier))
    (wt / "dirty.txt").write_text("x")
    r = run(wt, "take", "plan", pid=live_pids[0])
    assert (
        r.returncode == 1 and "stale claim of old" in r.stderr
    )  # not "own": the pid is another process's now
    (wt / "dirty.txt").unlink()
    r = run(wt, "take", "plan", pid=live_pids[0])
    assert r.returncode == 0, r.stderr
    assert json.loads(run(wt, "show", "--json").stdout)["started"] == wc.pid_started(live_pids[0])
