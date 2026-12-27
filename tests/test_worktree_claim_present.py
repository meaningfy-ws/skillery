"""`worktree_claim.py` as it behaves today, for the lines that `own-code-shipped-scripts` task 10.2 changes (D-3).

The lines are the comparisons that decide live or dead (issue 741: a live claim is never read as
dead), the defaults on the annotation lines, the lock's refusal and the dispatch of `main`. No test
reads this machine's processes: the script's `/proc` is a folder under `tmp_path`, and every claim is
in a repository made there.
"""

import importlib
import inspect
import os
import subprocess
from pathlib import Path

import pytest
from test_worktree_claim import SCRIPT, wc

posix = pytest.mark.skipif(os.name == "nt", reason="the POSIX process checks read `/proc`")
OTHER = 4242  # the pid of the only other process in the fake `/proc`


class Proc:
    """A `/proc` under `tmp_path`: the script's `Path` is redirected to it for `/proc` alone."""

    def __init__(self, root: Path, monkeypatch):
        self.root = root / "proc"
        self.root.mkdir()

        def redirected(*parts):
            path = Path(*parts)
            if path.parts[:2] == ("/", "proc"):
                return self.root.joinpath(*path.parts[2:])
            return path

        monkeypatch.setattr(wc, "Path", redirected)

    def add(self, pid: int, *, name=None, argv0=None, state=None, cwd=None):
        entry = self.root / str(pid)
        entry.mkdir(exist_ok=True)
        if name is not None:
            (entry / "status").write_text(f"Name:\t{name}\nState:\tS (sleeping)\n")
        if argv0 is not None:
            (entry / "cmdline").write_bytes(argv0.encode() + b"\0--flag\0")
        if state is not None:
            (entry / "stat").write_text(f"{pid} (a name) with) {state} 1 2 3\n")
        if cwd is not None:
            (entry / "environ").write_text("A=1\0")
            (entry / "cwd").symlink_to(cwd)

    def join_session(self, pid: int, session: str):
        (self.root / str(pid) / "environ").write_text(f"A=1\0{wc.SESSION_VAR}={session}\0")


@pytest.fixture
def proc(tmp_path, monkeypatch):
    return Proc(tmp_path, monkeypatch)


@pytest.fixture
def wt(tmp_path):
    path = tmp_path / "wt"
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    return path


def dead_claim(proc: Proc, **fields) -> wc.Claim:
    """A claim on this host whose pid is this test's own, which the fake `/proc` shows as a zombie."""
    proc.add(os.getpid(), state="Z")
    return wc.Claim("stage", "bot", os.getpid(), wc.socket.gethostname(), 0.0, **fields)


# --- line 123: a zombie is dead, every other state is alive ---------------------------------------


@posix
@pytest.mark.parametrize(
    ("state", "alive"),
    [("Z", False), ("S", True), ("R", True), ("T", True), ("X", True), ("ZZ", True), ("z", True)],
)
def test_a_running_pid_is_alive_unless_its_state_is_exactly_z(proc, state, alive):
    proc.add(os.getpid(), state=state)
    assert wc.pid_alive(os.getpid()) is alive


@posix
def test_a_running_pid_whose_state_cannot_be_read_is_alive(proc):
    assert wc.pid_alive(os.getpid()) is True  # no `stat` file
    (proc.root / str(os.getpid())).mkdir()
    (proc.root / str(os.getpid()) / "stat").write_text("no closing bracket")
    assert wc.pid_alive(os.getpid()) is True


# --- lines 137 and 143: what counts as a `claude` process -----------------------------------------


@posix
@pytest.mark.parametrize(
    ("name", "argv0", "answer"),
    [
        ("claude", "/usr/bin/node", True),  # by the name alone
        ("claude", None, True),
        ("node", "/home/u/.local/bin/claude", True),  # by the command's file name alone
        (None, "claude", True),
        ("node", "/usr/bin/node", False),
        ("Claude", "/opt/Claude", False),  # the case counts
        ("claude-helper", "/opt/claude/node", False),  # the whole name, the last part of the path
        ("", "", False),
        (None, "", False),
        ("node", None, False),
        (None, None, False),  # nothing can be read
    ],
)
def test_a_process_is_claude_by_its_name_or_by_its_commands_file_name(proc, name, argv0, answer):
    proc.add(OTHER, name=name, argv0=argv0)
    assert wc._is_claude(OTHER) is answer


@posix
def test_a_process_with_no_entry_is_not_claude(proc):
    assert wc._is_claude(OTHER) is False


@posix
@pytest.mark.parametrize(
    ("name", "argv0", "live"),
    [
        ("claude", "/usr/bin/node", True),
        ("node", "/home/u/.local/bin/claude", True),
        ("node", "/usr/bin/node", False),
        ("", "", False),
    ],
)
def test_a_dead_holders_claim_lives_only_while_a_claude_process_works_in_its_worktree(
    proc, wt, name, argv0, live
):
    """Issue 741: the holder's pid is dead, and the claim is live exactly when the worker is `claude`."""
    claim = dead_claim(proc)
    proc.add(OTHER, name=name, argv0=argv0, cwd=wt)
    assert wc.pid_alive(claim.pid) is False
    assert wc.agent_at_work(claim, wt) is live
    assert wc.claim_live(claim, wt) is live
    assert wc.claim_live(claim) is False  # without the worktree only the pid is asked
    ok, why = wc.decide(
        claim,
        caller_pid=None,
        holder="another",
        kind="build",
        host=claim.host,
        dirty=False,
        alive=lambda p: wc.pid_alive(p) or wc.agent_at_work(claim, wt),
    )
    assert (ok, why) == (
        (False, "held by bot (stage)") if live else (True, "dead holder, clean tree")
    )


@posix
def test_a_claude_process_of_the_claims_session_keeps_it_live_from_any_folder(proc, wt, tmp_path):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    claim = dead_claim(proc, session="s-1")
    proc.add(OTHER, name="claude", argv0="node", cwd=elsewhere)
    proc.add(OTHER + 1, name="node", argv0="claude", cwd=elsewhere)
    assert wc.claim_live(claim, wt) is False
    proc.join_session(OTHER + 1, "s-1")
    assert wc.claim_live(claim, wt) is True
    (proc.root / str(OTHER + 1) / "cmdline").write_bytes(b"node\0")
    assert wc.claim_live(claim, wt) is False  # the same process, no longer `claude`


@posix
def test_the_asking_process_is_not_a_worker_of_the_claim(proc, wt):
    claim = dead_claim(proc)
    proc.add(os.getpid(), name="claude", argv0="claude", cwd=wt)
    assert wc.agent_at_work(claim, wt) is False


# --- lines 57, 59 and 310: the defaults -----------------------------------------------------------


def test_a_claim_made_without_task_start_and_session_holds_none_for_each():
    claim = wc.Claim("stage", "bot", 7, "h", 1.5)
    assert (claim.task, claim.started, claim.session) == (None, None, None)
    assert wc._as_dict(claim) == {
        "kind": "stage",
        "holder": "bot",
        "pid": 7,
        "host": "h",
        "time": 1.5,
        "task": None,
    }


def test_the_decision_takes_no_start_and_no_session_unless_given():
    defaults = {n: p.default for n, p in inspect.signature(wc.decide).parameters.items()}
    assert defaults["caller_started"] is None
    assert defaults["caller_session"] is None
    assert defaults["alive"] is wc.pid_alive
    assert [n for n, d in defaults.items() if d is inspect.Parameter.empty] == [
        "existing",
        "caller_pid",
        "holder",
        "kind",
        "host",
        "dirty",
    ]


# --- line 437: the lock that is not granted -------------------------------------------------------


@posix
def test_a_held_lock_is_refused_at_the_deadline_with_one_line(wt, monkeypatch, capsys):
    gdir = wc.git_dir(wt)
    locked = wc.locked
    monkeypatch.setenv("WORKTREE_CLAIM_PID", "none")
    with locked(gdir):
        with pytest.raises(wc.ClaimError) as caught, locked(gdir, timeout=0.0):
            pytest.fail("the second lock was granted")
        assert caught.value.args == ("claim lock not granted in 10 s",)
        monkeypatch.setattr(wc, "locked", lambda folder: locked(folder, timeout=0.0))
        assert wc.main(["--worktree", str(wt), "release"]) == 2
        out, err = capsys.readouterr()
        assert (out, err) == ("", "claim lock not granted in 10 s\n")
    assert not (gdir / "claim").exists()


# --- lines 552 and 554: `main` sends each command to its own function -----------------------------


@pytest.mark.parametrize(
    ("argv", "called"),
    [
        (["take", "plan", "--holder", "h", "--task", "t"], ("take", "plan", "h", "t")),
        (["take", "other"], ("take", "other", None, None)),
        (["release", "--holder", "h", "--force"], ("release", "h", True)),
        (["release"], ("release", None, False)),
        (["show", "--json"], ("show", True)),
        (["show"], ("show", False)),
    ],
)
def test_main_calls_the_function_of_its_command_and_no_other(
    tmp_path, monkeypatch, capsys, argv, called
):
    calls = []
    monkeypatch.setattr(wc, "take", lambda wt, *a: calls.append((wt, "take", *a)) or (0, "took"))
    monkeypatch.setattr(
        wc, "release", lambda wt, *a: calls.append((wt, "release", *a)) or (1, "kept")
    )
    monkeypatch.setattr(wc, "show", lambda wt, *a: calls.append((wt, "show", *a)) or "shown")
    code = wc.main(["--worktree", str(tmp_path), *argv])
    assert calls == [(tmp_path, *called)]
    expected = {"take": (0, "took\n", ""), "release": (1, "", "kept\n"), "show": (0, "shown\n", "")}
    assert (code, *capsys.readouterr()) == expected[called[0]]


# --- line 32: the Windows branch is taken by the name `nt` ----------------------------------------


@posix
def test_the_script_loads_its_windows_modules_exactly_when_the_os_name_is_nt(monkeypatch):
    """Here `msvcrt` does not exist, so loading under the name `nt` fails at its import."""
    assert wc.WINDOWS is False
    importlib.import_module("ctypes")  # loaded before the name changes: its import reads `os.name`
    code = compile(SCRIPT.read_text(encoding="utf-8"), str(SCRIPT), "exec")
    with monkeypatch.context() as patch:
        patch.setattr(os, "name", "nt")
        with pytest.raises(ModuleNotFoundError) as caught:
            exec(code, {"__name__": "worktree_claim_as_on_windows"})
    assert caught.value.name == "msvcrt"
