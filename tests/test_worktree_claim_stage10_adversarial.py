"""`worktree_claim.py` under attack, after `own-code-shipped-scripts` stage 10 cleaned it (the tester).

The stage named five constants, moved `Callable`, rewrote 23 annotations and raised the lock error
`from error`, and claims that nothing the script does has changed (INV-1 to INV-3; issue 741: a live
claim is never read as dead). Every expected value here is the answer of the base's script
(8f84c342) on the same input: the tester ran base and head side by side on generated inputs, and
these are the hard ones. The base is not in the tree, so the tests assert the head alone;
`base_decide` and `base_parser` are the base's decision rule and command line, copied.

A test named `..._present_behaviour` pins a weakness the base has too (a traceback, a raw line
break): it is no approval, it shows that the stage did not change it.

No test reads this machine's processes: `/proc` is a folder under `tmp_path`, `os.kill` is replaced,
and the child processes run in repositories made under `tmp_path` with their identity injected.
"""

import argparse
import ast
import json
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from test_worktree_claim import SCRIPT, wc
from test_worktree_claim_present import Proc

from tests.config_resolver import environment

fcntl = pytest.importorskip(
    "fcntl"
)  # the POSIX lock and `/proc`: no test of this file runs on Windows

HOST = socket.gethostname()
HOLDER = 4100  # the pid of every generated claim; `os.kill` is replaced, so no process is asked
WORKER = 4242
IDENTITY = ("WORKTREE_CLAIM_PID", "ORCA_HOOK_AGENT_PID", "CLAUDE_CODE_SESSION_ID")
HELD_BY_UNKNOWN = "worktree claim refused: held by unknown (other)\n"
HELD_BY_BOT = "worktree claim refused: held by bot (stage)\n"


@pytest.fixture
def proc(tmp_path, monkeypatch):
    return Proc(tmp_path, monkeypatch)


@pytest.fixture
def kill(monkeypatch):
    """`os.kill` answers from this table: None for a process that runs, else the error to raise."""
    answers = {}

    def fake(pid, _signal):
        answer = answers.get(pid, ProcessLookupError)
        if answer is not None:
            raise answer

    monkeypatch.setattr(os, "kill", fake)
    return answers


@pytest.fixture
def wt(tmp_path):
    path = tmp_path / "wt"
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    return path


@pytest.fixture
def dead_pid():
    child = subprocess.Popen([sys.executable, "-c", "pass"])
    child.wait()
    return child.pid


def call(worktree, *args, pid="none", env=None):
    """The script as a child process, its identity injected: never the session that runs the tests."""
    environ = {k: v for k, v in environment().items() if k not in IDENTITY}
    if pid is not None:
        environ["WORKTREE_CLAIM_PID"] = str(pid)
    environ.update(env or {})
    return subprocess.run(
        [sys.executable, str(SCRIPT), f"--worktree={worktree}", *args],
        capture_output=True,
        text=True,
        env=environ,
        timeout=60,
    )


def answer(result):
    return result.returncode, result.stdout, result.stderr


def claim_text(**fields) -> bytes:
    base = {"kind": "stage", "holder": "bot", "pid": None, "host": HOST, "time": 0.0, "task": None}
    return json.dumps({**base, **fields}).encode()


def crashed(result, error: str) -> bool:
    """Exit 1, nothing on stdout, and a traceback that ends with `error`."""
    last = result.stderr.strip().splitlines()[-1]
    return result.returncode == 1 and result.stdout == "" and last.startswith(error)


# --- INV-1, issue 741: a pid is dead only when it is gone or exactly a zombie ---------------------


@pytest.mark.parametrize(
    ("stat", "alive"),
    [
        ("7 (n) Z 1 2\n", False),
        ("7 (n)\tZ\n", False),
        ("7 (n)Z", False),
        ("7 (a) b) Z 1 2", False),  # the name holds a bracket: the last one counts
        ("7 (Z) S 1", True),  # a process named Z that sleeps
        ("7 (n) z 1", True),
        ("7 (n) ZZ 1", True),
        ("7 (n) Zz 1", True),
        ("7 (n) Z\0 1", True),
        ("7 (n) \u01b5 1", True),
        ("7 (n) X 1", True),
        ("7 (n)", True),
        ("7 (n) ", True),
        ("", True),
        ("Z", True),
        ("garbage Z", True),
    ],
)
def test_a_pid_that_answers_is_dead_only_in_the_state_z(proc, kill, stat, alive):
    kill[HOLDER] = None
    (proc.root / str(HOLDER)).mkdir()
    (proc.root / str(HOLDER) / "stat").write_text(stat)
    assert wc.pid_alive(HOLDER) is alive
    assert wc.pid_alive(HOLDER, 5) is alive  # the start is a Windows fact


@pytest.mark.parametrize(
    ("pid", "signal_and_state", "alive"),
    [
        (HOLDER, (ProcessLookupError, "S"), False),  # gone, whatever a stale entry says
        (HOLDER, (PermissionError, "Z"), True),  # another user's: never read as dead
        (0, (None, None), True),
        (1, (PermissionError, None), True),
        (-7, (None, None), True),
        (-7, (ProcessLookupError, None), False),
    ],
)
def test_the_signal_decides_before_the_state_also_for_hostile_pids(
    proc, kill, pid, signal_and_state, alive
):
    error, state = signal_and_state
    kill[pid] = error
    if state:
        proc.add(pid, state=state)
    assert wc.pid_alive(pid) is alive


def test_a_pid_too_large_for_the_system_raises_present_behaviour(proc, kill):
    kill[2**70] = OverflowError
    with pytest.raises(OverflowError):
        wc.pid_alive(2**70)


# --- INV-1, issue 741: what counts as a `claude` process ------------------------------------------


@pytest.mark.parametrize(
    ("status", "cmdline", "is_claude"),
    [
        ("Name:\tclaude.exe\n", b"claude.exe\0", False),
        ("Name:\tCLAUDE\n", b"/x/CLAUDE\0", False),
        ("Name:\tclaud\n", b"/x/claud\0", False),
        ("Name:\tclaudee\n", b"/x/xclaude\0", False),
        ("Name:\t\uff43laude\n", None, False),
        ("Name:\tclaude \n", None, True),  # the field is stripped
        ("Name:claude\n", None, True),
        ("Umask:\t0022\nName:\tclaude", None, True),
        ("name:\tclaude\n", None, False),
        ("NameX:\tclaude\n", None, False),
        (" Name:\tclaude\n", None, False),
        ("Name:\tnode\nName:\tclaude\n", None, False),  # the first `Name` line counts
        ("Name:\tclaude\nName:\tnode\n", None, True),
        (None, b"claude", True),  # no closing NUL
        (None, b"./claude\0", True),
        (None, b"//claude\0", True),
        (None, b"/opt/claude/\0-x\0", True),  # a path that ends in `claude`
        (None, b"/a/claude/.\0", True),
        (None, b"/claude/..\0", False),
        (None, b"claude\n\0", False),
        (None, b" claude\0", False),
        (None, b"claude\xff\0", False),
        (None, b"C:\\x\\claude\0", False),
        (None, b"node\0claude\0", False),  # only the first argument is the command
        (None, b"\0claude\0", False),
        (None, b"", False),
    ],
)
def test_a_process_is_claude_by_the_exact_name_only(proc, status, cmdline, is_claude):
    entry = proc.root / str(WORKER)
    entry.mkdir()
    if status is not None:
        (entry / "status").write_text(status)
    if cmdline is not None:
        (entry / "cmdline").write_bytes(cmdline)
    assert wc._is_claude(WORKER) is is_claude


# --- INV-1, issue 741: live or dead, for each holder and each worker ------------------------------

HOLDERS = {  # what `os.kill` answers, the state in `/proc`, the start the claim records: alive
    "runs": (None, "S", None, True),
    "ended": (ProcessLookupError, None, None, False),
    "zombie": (None, "Z", None, False),
    "lowercase z": (None, "z", None, True),
    "another user's": (PermissionError, None, None, True),
    "no state to read": (None, None, None, True),
    "start recorded, runs": (None, "S", 5, True),  # off Windows the start is not compared
    "start recorded, ended": (ProcessLookupError, None, 5, False),
}
WORKERS = {  # name, command line, folder it works in, environment: at work for a claim of `s-1`
    "none": None,
    "claude by name, in the worktree": ("claude", b"node\0", "wt", b"A=1\0", True),
    "claude by command, in the worktree": ("node", b"/x/bin/claude\0", "wt", b"A=1\0", True),
    "claude in a folder of the worktree": ("claude", b"claude\0", "wt/sub", b"A=1\0", True),
    "claude in a task worktree": ("claude", b"claude\0", "wt--t1-2", b"A=1\0", True),
    "claude in a near task worktree": ("claude", b"claude\0", "wt--t1", b"A=1\0", False),
    "Claude in the worktree": ("Claude", b"/x/Claude\0", "wt", b"A=1\0", False),
    "claude.exe in the worktree": ("claude.exe", b"claude.exe\0", "wt", b"A=1\0", False),
    "node in the worktree": ("node", b"node\0", "wt", b"A=1\0", False),
    "claude elsewhere": ("claude", b"claude\0", "else", b"A=1\0", False),
    "claude elsewhere, of the session": (
        "claude",
        b"claude\0",
        "else",
        b"A=1\0CLAUDE_CODE_SESSION_ID=s-1\0",
        True,
    ),
    "claude elsewhere, resumed as the session": (
        "claude",
        b"claude\0--resume=s-1\0",
        "else",
        b"A=1\0",
        True,
    ),
    "claude elsewhere, of a session named alike": (
        "claude",
        b"claude\0--resume=s-10\0",
        "else",
        b"XCLAUDE_CODE_SESSION_ID=s-1\0CLAUDE_CODE_SESSION_ID=s-10\0",
        False,
    ),
    "node elsewhere, of the session": (
        "node",
        b"node\0",
        "else",
        b"CLAUDE_CODE_SESSION_ID=s-1\0",
        False,
    ),
}


@pytest.mark.parametrize("worker", WORKERS)
@pytest.mark.parametrize("holder", HOLDERS)
def test_a_claim_is_live_by_its_holder_or_by_a_claude_worker_and_dead_otherwise(
    proc, kill, tmp_path, holder, worker
):
    """Issue 741: `is_live`, `claim_live`, `agent_at_work` and `decide` give the base's answers."""
    for name in ("wt", "wt--t1-2", "wt--t1", "else"):
        (tmp_path / name / ".git").mkdir(parents=True)
    (tmp_path / "wt" / "sub").mkdir()
    worktree = tmp_path / "wt"
    error, state, started, alive = HOLDERS[holder]
    kill[HOLDER] = error
    if state:
        proc.add(HOLDER, state=state)
    at_work = False
    if WORKERS[worker]:
        name, cmdline, cwd, environ, at_work = WORKERS[worker]
        proc.add(WORKER, name=name, cwd=tmp_path / cwd)
        (proc.root / str(WORKER) / "cmdline").write_bytes(cmdline)
        (proc.root / str(WORKER) / "environ").write_bytes(environ)
    claim = wc.Claim("stage", "bot", HOLDER, HOST, 0.0, started=started, session="s-1")
    live = alive or at_work

    assert wc.pid_alive(claim.pid, claim.started) is alive
    assert wc.is_live(claim, HOST, wc.pid_alive) is alive
    assert wc.agent_at_work(claim, worktree) is at_work
    assert wc.claim_live(claim) is alive  # without the worktree only the pid is asked
    assert wc.claim_live(claim, worktree) is live
    elsewhere = wc.Claim("stage", "bot", HOLDER, "another-host", 0.0, started=started)
    assert wc.claim_live(elsewhere, worktree) is True  # another host: live until released
    assert wc.claim_live(wc.Claim("stage", "bot", None, HOST, 0.0), worktree) is True  # no pid

    def decide(dirty):
        return wc.decide(
            claim,
            caller_pid=None,
            holder="another",
            kind="build",
            host=HOST,
            dirty=dirty,
            alive=lambda p: wc.pid_alive(p, claim.started) or wc.agent_at_work(claim, worktree),
        )

    held = (False, "held by bot (stage)")
    assert decide(False) == (held if live else (True, "dead holder, clean tree"))
    assert decide(True) == (
        held if live else (False, "stale claim of bot (stage) over a dirty tree")
    )


# --- INV-1: the decision rule is the base's, on generated claims ----------------------------------


def base_decide(existing, facts: dict):
    """`decide` with `is_live` as at 8f84c342, off Windows (no start of a process can be read)."""
    caller_pid, holder, kind = facts["caller_pid"], facts["holder"], facts["kind"]
    host, dirty, alive = facts["host"], facts["dirty"], facts["alive"]
    caller_started, caller_session = facts.get("caller_started"), facts.get("caller_session")
    if existing is None:
        return True, "free"
    if (
        caller_pid is not None
        and existing.pid == caller_pid
        and existing.started in (None, caller_started)
    ):
        return True, "own"
    if caller_session is not None and existing.session == caller_session:
        return True, "own, in a later turn"
    if existing.host != host or existing.pid is None or alive(existing.pid):
        return False, f"held by {existing.holder} ({existing.kind})"
    strict = kind in ("plan", "stage") or existing.kind in ("plan", "stage")
    if not dirty:
        return True, "dead holder, clean tree"
    if not strict and existing.holder == holder:
        return True, "own, resumed"
    return False, f"stale claim of {existing.holder} ({existing.kind}) over a dirty tree"


kinds = st.sampled_from(["shape", "plan", "stage", "build", "other", "", "Plan"])
pids = st.sampled_from([None, 0, 1, -1, 7, 8])
starts = st.sampled_from([None, 0, 5])
sessions = st.sampled_from([None, "", "s", "t"])
claims = st.none() | st.builds(
    wc.Claim,
    kind=kinds,
    holder=st.sampled_from(["a", "b", ""]),
    pid=pids,
    host=st.sampled_from(["h", "h", "other", ""]),
    time=st.just(0.0),
    task=st.sampled_from([None, "t"]),
    started=starts,
    session=sessions,
)


@given(
    existing=claims,
    given_facts=st.fixed_dictionaries(
        {
            "caller_pid": pids,
            "holder": st.sampled_from(["a", "b", ""]),
            "kind": kinds,
            "host": st.sampled_from(["h", "other"]),
            "dirty": st.booleans(),
        },
        optional={"caller_started": starts, "caller_session": sessions},
    ),
    alive_pids=st.sets(st.sampled_from([0, 1, -1, 7, 8])),
)
@settings(max_examples=1000, deadline=None)
def test_inv_1_the_decision_is_the_bases_for_every_generated_claim(
    existing, given_facts, alive_pids
):
    facts = {**given_facts, "alive": lambda pid: pid in alive_pids}
    host = facts["host"]
    assert wc.decide(existing, **facts) == base_decide(existing, facts)
    if existing is not None:
        live = existing.host != host or existing.pid is None or existing.pid in alive_pids
        assert wc.is_live(existing, host, facts["alive"]) is live


# --- INV-1: the whole command, as a child process --------------------------------------------------


def test_take_show_and_release_each_do_their_own_work(wt):
    me = os.getpid()
    assert answer(call(wt, "take", "build", "--holder", "h", "--task", "t", pid=me)) == (
        0,
        "claimed build as h\n",
        "",
    )
    written = json.loads((wt / ".git" / "claim").read_text())
    assert {k: v for k, v in written.items() if k != "time"} == {
        "kind": "build",
        "holder": "h",
        "pid": me,
        "host": HOST,
        "task": "t",
    }
    assert json.loads(call(wt, "show", "--json").stdout) == written
    shown = call(wt, "show")
    assert shown.stdout.startswith(f"build h pid={me} host={HOST} age=")
    assert shown.stdout.endswith("s task=t\n")
    assert (wt / ".git" / "claim").exists()  # `show` took and released nothing
    refused = "worktree claim held by h (build); release --force is a person's\n"
    assert answer(call(wt, "release")) == (1, "", refused)
    assert answer(call(wt, "release", pid=me)) == (0, "released\n", "")
    assert answer(call(wt, "show")) == (0, "free\n", "")
    assert answer(call(wt, "release")) == (0, "no claim\n", "")


@pytest.mark.parametrize(
    ("content", "refusal"),
    [
        (b"", HELD_BY_UNKNOWN),
        (b"not json", HELD_BY_UNKNOWN),
        (b"null", HELD_BY_UNKNOWN),
        (b"[]", HELD_BY_UNKNOWN),
        (b"{}", HELD_BY_UNKNOWN),
        (b"[" * 5000, HELD_BY_UNKNOWN),
        (b'{"kind":"stage"}', HELD_BY_UNKNOWN),
        (claim_text(pid="x"), HELD_BY_UNKNOWN),
        (claim_text(pid=[1]), HELD_BY_UNKNOWN),
        (claim_text(time="x"), HELD_BY_UNKNOWN),
        (claim_text(time=None), HELD_BY_UNKNOWN),
        (claim_text(pid=0), HELD_BY_BOT),  # the caller's own process group answers
        (claim_text(pid=1), HELD_BY_BOT),
        (claim_text(pid=None), HELD_BY_BOT),
        (claim_text(pid=7, host="another-host"), HELD_BY_BOT),
        (claim_text(kind="nonsense"), "worktree claim refused: held by bot (nonsense)\n"),
    ],
)
def test_a_hostile_claim_is_held_never_free_and_is_left_as_it_is(wt, content, refusal):
    held_and_left(wt, content, refusal)


def test_a_claim_of_two_megabytes_is_read_whole_and_held(wt):
    holder = "A" * 2_000_000
    held_and_left(
        wt, claim_text(holder=holder), f"worktree claim refused: held by {holder} (stage)\n"
    )


def held_and_left(wt, content, refusal):
    claim = wt / ".git" / "claim"
    claim.write_bytes(content)
    assert answer(call(wt, "take", "build", "--holder", "x")) == (1, "", refusal)
    assert call(wt, "release", "--holder", "x").returncode == 1
    assert claim.read_bytes() == content
    assert sorted(p.name for p in claim.parent.glob("claim*")) == ["claim", "claim.lock"]
    assert answer(call(wt, "release", "--force")) == (0, "released\n", "")
    assert not claim.exists()


def test_a_dead_holders_claim_with_its_pid_as_text_is_taken_over_a_clean_tree(wt, dead_pid):
    (wt / ".git" / "claim").write_bytes(claim_text(pid=str(dead_pid), session=["s"], task={"a": 1}))
    shown = json.loads(call(wt, "show", "--json").stdout)
    assert (shown["pid"], shown["session"], shown["task"]) == (dead_pid, "['s']", {"a": 1})
    assert answer(call(wt, "take", "plan", "--holder", "x")) == (0, "claimed plan as x\n", "")


def test_a_line_break_in_a_holder_reaches_the_output_present_behaviour(wt):
    """Finding, the same at the base: `show` and the refusals print a claim's fields as they are."""
    holder = "h\nfree\x1b[2J"
    (wt / ".git" / "claim").write_bytes(claim_text(holder=holder, task="t\nu"))
    shown = call(wt, "show")
    assert shown.stdout.startswith(f"stage {holder} pid=None host={HOST} age=")
    assert shown.stdout.endswith("s task=t\nu\n")
    assert json.loads(call(wt, "show", "--json").stdout)["holder"] == holder  # one escaped line
    assert answer(call(wt, "take", "build", "--holder", "x")) == (
        1,
        "",
        f"worktree claim refused: held by {holder} (stage)\n",
    )
    assert answer(call(wt, "release")) == (
        1,
        "",
        f"worktree claim held by {holder} (stage); release --force is a person's\n",
    )


@pytest.mark.parametrize(
    ("content", "argv", "error"),
    [
        (b"\xff\xfe\x00", ["show"], "UnicodeDecodeError"),
        (b"\xff\xfe\x00", ["take", "build", "--holder", "x"], "UnicodeDecodeError"),
        (b"\xff\xfe\x00", ["release", "--force"], "UnicodeDecodeError"),
        (claim_text(pid=2**70), ["take", "build", "--holder", "x"], "OverflowError"),
        (claim_text(pid=2**70), ["release", "--holder", "bot"], "OverflowError"),
        (claim_text(time=float("nan")), ["show"], "ValueError"),
        (claim_text(time=float("inf")), ["show"], "OverflowError"),
    ],
)
def test_a_claim_the_script_cannot_read_ends_it_with_a_traceback_present_behaviour(
    wt, content, argv, error
):
    """Finding, the same at the base: exit 1 and a traceback; the claim stays, so nothing is freed."""
    claim = wt / ".git" / "claim"
    claim.write_bytes(content)
    assert crashed(call(wt, *argv), error)
    assert claim.read_bytes() == content


# --- security: a symlink or a folder in place of the claim or its lock ----------------------------


def test_a_link_in_place_of_the_claim_is_read_through_and_replaced_never_written_through(
    wt, tmp_path
):
    outside = tmp_path / "outside"
    outside.write_bytes(claim_text(holder="outsider"))
    claim = wt / ".git" / "claim"
    claim.symlink_to(outside)
    assert call(wt, "show").stdout.startswith("stage outsider pid=None ")
    assert answer(call(wt, "take", "build", "--holder", "x")) == (
        1,
        "",
        "worktree claim refused: held by outsider (stage)\n",
    )
    assert answer(call(wt, "release", "--force")) == (0, "released\n", "")
    assert not claim.is_symlink()
    assert outside.read_bytes() == claim_text(holder="outsider")

    claim.symlink_to(tmp_path / "nowhere")
    assert answer(call(wt, "show")) == (0, "free\n", "")
    assert answer(call(wt, "take", "build", "--holder", "x")) == (0, "claimed build as x\n", "")
    assert claim.is_file()
    assert not claim.is_symlink()
    assert not (tmp_path / "nowhere").exists()


def test_a_folder_in_place_of_the_claim_is_held_by_unknown(wt):
    (wt / ".git" / "claim").mkdir()
    assert call(wt, "show").stdout.startswith("other unknown pid=None host=unknown age=")
    assert answer(call(wt, "take", "build", "--holder", "x")) == (1, "", HELD_BY_UNKNOWN)


def test_a_link_in_place_of_the_lock_is_opened_through_present_behaviour(wt, tmp_path):
    """The same at the base: the lock is opened for appending, so its target is made, and left empty."""
    target = tmp_path / "lock-target"
    (wt / ".git" / "claim.lock").symlink_to(target)
    assert answer(call(wt, "take", "build", "--holder", "x")) == (0, "claimed build as x\n", "")
    assert target.read_bytes() == b""
    assert (wt / ".git" / "claim.lock").is_symlink()


def test_a_folder_in_place_of_the_lock_ends_with_a_traceback_present_behaviour(wt):
    """Finding, the same at the base: an `OSError` of the lock file is not a `ClaimError`."""
    (wt / ".git" / "claim.lock").mkdir()
    assert crashed(call(wt, "take", "build", "--holder", "x"), "IsADirectoryError")
    assert crashed(call(wt, "release"), "IsADirectoryError")
    assert not (wt / ".git" / "claim").exists()


# --- security: the lock held at the deadline (the line `from error` changed) ----------------------

HELD = (
    "import sys; sys.path.insert(0, sys.argv[1]); import worktree_claim as w; real = w.locked; "
    "w.locked = lambda folder: real(folder, timeout=0.0); sys.exit(w.main(sys.argv[2:]))"
)


@pytest.mark.parametrize("argv", [["take", "plan", "--holder", "x"], ["release", "--force"]])
def test_a_lock_held_at_the_deadline_prints_one_line_and_no_trace_of_its_cause(wt, argv):
    """The base's bytes on a lock held for the real 10 s; here the deadline is brought forward."""
    claim = wt / ".git" / "claim"
    claim.write_bytes(claim_text(holder="keeper"))
    environ = {k: v for k, v in environment().items() if k not in IDENTITY}
    environ["WORKTREE_CLAIM_PID"] = "none"
    with open(wt / ".git" / "claim.lock", "a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        result = subprocess.run(
            [sys.executable, "-c", HELD, str(SCRIPT.parent), "--worktree", str(wt), *argv],
            capture_output=True,
            text=True,
            env=environ,
            timeout=60,
        )
    assert answer(result) == (2, "", "claim lock not granted in 10 s\n")
    assert claim.read_bytes() == claim_text(holder="keeper")


# --- security: the `--worktree` path ---------------------------------------------------------------


def test_a_worktree_path_with_two_dots_is_the_folder_it_names(wt, tmp_path):
    (wt / "sub").mkdir()
    assert call(f"{wt}/sub/../sub/..", "take", "build", "--holder", "x").returncode == 0
    assert json.loads((wt / ".git" / "claim").read_text())["holder"] == "x"
    assert answer(call(f"{wt}/sub", "show", "--json")) == answer(call(wt, "show", "--json"))


@pytest.mark.parametrize(
    "path", ["plain", "missing", "wt/..", "wt/.git/../..", "--exec-path", "-h"]
)
@pytest.mark.parametrize("argv", [["take", "plan"], ["release", "--force"], ["show"]])
def test_a_path_that_is_no_repository_is_exit_2_with_one_line(wt, tmp_path, path, argv):
    """`/tmp` holds no repository above `tmp_path`; a path that reads as an option is still a path."""
    (tmp_path / "plain").mkdir()
    where = path if path.startswith("-") else str(tmp_path / path)
    assert answer(call(where, *argv)) == (2, "", f"not a git worktree: {where}\n")
    assert not (wt / ".git" / "claim").exists()


# --- security: the environment variables the script reads -----------------------------------------


@pytest.mark.parametrize(
    ("variable", "value", "pid"),
    [
        ("WORKTREE_CLAIM_PID", "none", None),
        ("WORKTREE_CLAIM_PID", "abc", None),
        ("WORKTREE_CLAIM_PID", "-3", None),
        ("WORKTREE_CLAIM_PID", " 7", None),
        ("WORKTREE_CLAIM_PID", "7\n", None),
        ("WORKTREE_CLAIM_PID", "1e3", None),
        ("WORKTREE_CLAIM_PID", "0x10", None),
        ("WORKTREE_CLAIM_PID", "0", 0),
        ("WORKTREE_CLAIM_PID", "\u0661\u0662", 12),  # digits of another script are digits
        ("WORKTREE_CLAIM_PID", "9" * 25, int("9" * 25)),
        ("ORCA_HOOK_AGENT_PID", "x", None),
        ("ORCA_HOOK_AGENT_PID", "77", 77),
    ],
)
def test_a_hostile_pid_variable_gives_a_number_or_no_pid(wt, variable, value, pid):
    result = call(wt, "take", "other", "--holder", "x", pid=None, env={variable: value})
    assert answer(result) == (0, "claimed other as x\n", "")
    assert json.loads((wt / ".git" / "claim").read_text())["pid"] == pid


@pytest.mark.parametrize("argv", [["take", "other"], ["release"]])
def test_a_pid_variable_that_is_a_digit_but_no_number_ends_with_a_traceback_present_behaviour(
    wt, argv
):
    """Finding, the same at the base: `"²".isdigit()` holds and `int("²")` raises."""
    assert crashed(call(wt, *argv, pid="\u00b2"), "ValueError")
    assert crashed(call(wt, *argv, pid=None, env={"ORCA_HOOK_AGENT_PID": "\u00b2"}), "ValueError")
    assert not (wt / ".git" / "claim").exists()


def test_the_pid_variable_replaces_the_session_and_a_hostile_session_is_kept_as_text(wt):
    session = "s\n\x1b[2J free"
    env = {"CLAUDE_CODE_SESSION_ID": session}
    assert call(wt, "take", "other", "--holder", "x", env=env).returncode == 0
    assert "session" not in json.loads((wt / ".git" / "claim").read_text())
    assert call(wt, "release", "--force").returncode == 0
    orca = {**env, "ORCA_HOOK_AGENT_PID": str(os.getpid())}
    assert call(wt, "take", "other", "--holder", "x", pid=None, env=orca).returncode == 0
    assert len((wt / ".git" / "claim").read_text().splitlines()) == 1
    assert json.loads(call(wt, "show", "--json").stdout)["session"] == session
    other = {"CLAUDE_CODE_SESSION_ID": "s", "ORCA_HOOK_AGENT_PID": "x"}
    assert call(wt, "release", pid=None, env=other).returncode == 1
    assert answer(call(wt, "release", pid=None, env={**env, "ORCA_HOOK_AGENT_PID": "x"})) == (
        0,
        "released\n",
        "",
    )


# --- INV-2: the standard library only --------------------------------------------------------------


def test_inv_2_the_script_imports_the_bases_modules_less_typing_all_standard_library():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            modules.add(node.module.split(".")[0])
    assert modules == {
        "argparse",
        "collections",  # `Callable`, which the base took from `typing`
        "contextlib",
        "ctypes",
        "dataclasses",
        "fcntl",
        "getpass",
        "json",
        "msvcrt",
        "os",
        "pathlib",
        "re",
        "socket",
        "subprocess",
        "sys",
        "time",
    }
    assert modules <= sys.stdlib_module_names


# --- INV-3: the same path, name and command line ---------------------------------------------------


def base_parser():
    """The command line of the script as at 8f84c342, copied; the parser and its three commands."""
    parser = argparse.ArgumentParser(prog=SCRIPT.name, description="One writer per worktree.")
    parser.add_argument(
        "--worktree", default=".", help="the worktree (default: the current directory)"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    take = sub.add_parser("take")
    take.add_argument("kind", choices=("shape", "plan", "stage", "build", "other"))
    take.add_argument("--holder")
    take.add_argument("--task")
    release = sub.add_parser("release")
    release.add_argument("--holder")
    release.add_argument("--force", action="store_true")
    show = sub.add_parser("show")
    show.add_argument("--json", action="store_true")
    return parser, {"take": take, "release": release, "show": show}


@pytest.fixture
def plain_help(monkeypatch):
    """The same width and no colour, for the parser here and the child process alike."""
    monkeypatch.setenv("COLUMNS", "80")
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("PYTHON_COLORS", raising=False)


def test_inv_3_the_script_is_at_its_shipped_path():
    assert SCRIPT.relative_to(Path(__file__).resolve().parent.parent).as_posix() == (
        "skills/meaningfy-git-workflow/scripts/worktree_claim.py"
    )
    assert SCRIPT.read_text(encoding="utf-8").startswith("#!/usr/bin/env python3\n")


@pytest.mark.parametrize("command", [None, "take", "release", "show"])
@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_inv_3_the_help_text_is_the_bases(plain_help, tmp_path, command, flag):
    parser, commands = base_parser()
    expected = (commands[command] if command else parser).format_help()
    assert "{take,release,show}" in parser.format_help()
    result = call(tmp_path, *([command] if command else []), flag)
    assert answer(result) == (0, expected, "")


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["Take", "plan"],
        ["TAKE", "plan"],
        ["tak", "plan"],
        ["take ", "plan"],
        ["released"],
        ["Release"],
        ["rel"],
        ["sho"],
        ["take"],
        ["take", "Plan"],
        ["take", ""],
        ["take", "plan", "extra"],
        ["take", "--json", "plan"],
        ["take", "plan", "--holder"],
        ["release", "plan"],
        ["release", "--json"],
        ["show", "--force"],
        ["show", "take"],
        ["--worktree"],
    ],
)
def test_inv_3_a_bad_command_line_is_refused_as_the_base_refuses_it(plain_help, capsys, wt, argv):
    parser, _ = base_parser()
    with pytest.raises(SystemExit) as refused:
        parser.parse_args([f"--worktree={wt}", *argv])
    expected = capsys.readouterr().err
    assert refused.value.code == 2
    assert answer(call(wt, *argv)) == (2, "", expected)
    assert not (wt / ".git" / "claim").exists()
