#!/usr/bin/env python3
"""`worktree_claim.py`: one writer per worktree (`branch-discipline` D-11; `roadmap-lead` D-2, INV-4).

`take <kind>`, `release` and `show [--json]` keep one claim per worktree in its private git directory
(`<git-dir>/claim`), read and written under `flock` on `claim.lock`. `read_claim(worktree)` reads
without the lock and has no side effect. Exit codes: 0 done, 1 refused (one line naming the holder),
2 environment failure (not a repository, lock not granted in 10 s). Standard library only.

A claim records its session's id where the runtime gives one: the process of a session may end between
turns and be resumed under another pid. A claim whose pid is dead still lives while a `claude` process
of its session, or one working in its worktree, runs on this host (read from `/proc`, so Linux only).

On Windows the lock is `msvcrt.locking`, the process facts come from the Win32 API, and a claim also
records its process's start time (`started`): a pid reused by a later process is then neither the
holder nor alive. A process that cannot be read counts as alive.
"""

import argparse
import getpass
import json
import math
import os
import re
import socket
import subprocess
import sys
import time
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path

_NT = "nt"  # `os.name` on Windows
WINDOWS = os.name == _NT
if WINDOWS:
    import ctypes
    import msvcrt
    from ctypes import wintypes
else:
    import fcntl

KINDS = ("shape", "plan", "stage", "build", "other")
STRICT_KINDS = ("plan", "stage")  # a dead holder is taken over only over a clean tree
LOCK_TIMEOUT = 10.0
UNKNOWN = "unknown"


class ClaimError(RuntimeError):
    """The environment failed: not a repository, or the lock was not granted (exit 2)."""


@dataclass(frozen=True)
class Claim:
    kind: str
    holder: str
    pid: int | None
    host: str
    time: float
    task: str | None = None
    started: int | None = None  # Windows only: the process creation time, in 100 ns ticks
    session: str | None = None  # the runtime's session id, which outlives the pid


# --- pids ----------------------------------------------------------------------------------------

_QUERY_LIMITED = 0x1000  # PROCESS_QUERY_LIMITED_INFORMATION
_STILL_ACTIVE = 259
_NO_SUCH_PROCESS = 87  # ERROR_INVALID_PARAMETER from OpenProcess
_ZOMBIE = "Z"  # the state field of `/proc/<pid>/stat` for an ended process not yet reaped
_CLAUDE = "claude"  # the process name of a session's runtime


def _kernel32():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    k.OpenProcess.restype = wintypes.HANDLE
    k.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
    k.GetProcessTimes.argtypes = (wintypes.HANDLE, *[ctypes.POINTER(wintypes.FILETIME)] * 4)
    k.CloseHandle.argtypes = (wintypes.HANDLE,)
    k.CreateToolhelp32Snapshot.argtypes = (wintypes.DWORD, wintypes.DWORD)
    k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    return k


def _win_process(pid: int) -> tuple[bool | None, int | None]:
    """(alive, start) of `pid` on Windows; None for what cannot be read."""
    k = _kernel32()
    handle = k.OpenProcess(_QUERY_LIMITED, False, pid)
    if not handle:
        return (False if ctypes.get_last_error() == _NO_SUCH_PROCESS else None), None
    try:
        code = wintypes.DWORD()
        if not k.GetExitCodeProcess(handle, ctypes.byref(code)):
            return None, None
        if code.value != _STILL_ACTIVE:  # exited, its handle still held by someone
            return False, None
        times = [wintypes.FILETIME() for _ in range(4)]
        if not k.GetProcessTimes(handle, *map(ctypes.byref, times)):
            return True, None
        return True, (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
    finally:
        k.CloseHandle(handle)


def pid_started(pid: int) -> int | None:
    """The process start time on Windows; None elsewhere or when it cannot be read."""
    return _win_process(pid)[1] if WINDOWS else None


def pid_alive(pid: int, started: int | None = None) -> bool:
    """Whether `pid` runs; on Windows, with `started`, whether it is still that process."""
    if WINDOWS:
        alive, start = _win_process(pid)
        if alive is None or (alive and started is not None and start is None):
            return True  # unknown is never free
        return alive and (started is None or start == started)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except (PermissionError, OverflowError):  # another user's, or a number no pid can be
        return True
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
    except (OSError, IndexError):
        return True
    return state != _ZOMBIE


def _proc_field(pid: int, name: str) -> str | None:
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith(name + ":"):
                return line.split(":", 1)[1].strip()
    except OSError:
        return None
    return None


def _is_claude(pid: int) -> bool:
    if (_proc_field(pid, "Name") or "") == _CLAUDE:
        return True
    try:
        argv0 = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")[0].decode(errors="replace")
    except OSError:
        return False
    return Path(argv0).name == _CLAUDE


def _claude_ancestor(pid: int, table: dict[int, tuple[int, str, int]]) -> int | None:
    """The first `claude` ancestor of `pid` in `table` (pid: parent, image name, start); a parent that
    started after its child holds a reused pid, so the walk stops there."""
    for _ in range(64):
        row = table.get(pid)
        parent = table.get(row[0]) if row else None
        if parent is None or parent[2] > row[2]:
            return None
        pid = row[0]
        if parent[1].lower() in ("claude.exe", "claude"):
            return pid
    return None


def _win_process_table() -> dict[int, tuple[int, str, int]]:
    """Every process with its parent, image name and start; one whose start cannot be read is left out."""

    class Entry(ctypes.Structure):  # PROCESSENTRY32W
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", ctypes.c_long),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", ctypes.c_wchar * 260),
        ]

    k = _kernel32()
    k.Process32FirstW.argtypes = k.Process32NextW.argtypes = (
        wintypes.HANDLE,
        ctypes.POINTER(Entry),
    )
    snap = k.CreateToolhelp32Snapshot(0x2, 0)  # TH32CS_SNAPPROCESS
    if snap in (None, wintypes.HANDLE(-1).value):
        return {}
    rows = []
    try:
        entry = Entry()
        entry.dwSize = ctypes.sizeof(entry)
        ok = k.Process32FirstW(snap, ctypes.byref(entry))
        while ok:
            rows.append((entry.th32ProcessID, entry.th32ParentProcessID, entry.szExeFile))
            ok = k.Process32NextW(snap, ctypes.byref(entry))
    finally:
        k.CloseHandle(snap)
    table = {}
    for pid, parent, name in rows:
        start = pid_started(pid)
        if start is not None:
            table[pid] = (parent, name, start)
    return table


def caller_pid() -> int | None:
    """`WORKTREE_CLAIM_PID` (a number, or `none`), else `ORCA_HOOK_AGENT_PID`, else the first `claude` ancestor."""
    for var in ("WORKTREE_CLAIM_PID", "ORCA_HOOK_AGENT_PID"):
        value = os.environ.get(var)
        if value:
            try:
                return int(value) if value.isdecimal() else None
            except ValueError:  # more digits than `int` reads
                return None
    if WINDOWS:
        return _claude_ancestor(os.getpid(), _win_process_table())
    pid = os.getppid()
    for _ in range(64):
        if pid <= 1:
            return None
        if _is_claude(pid):
            return pid
        parent = _proc_field(pid, "PPid")
        if parent is None or not parent.isdigit():
            return None
        pid = int(parent)
    return None


# --- sessions -------------------------------------------------------------------------------------

SESSION_VAR = "CLAUDE_CODE_SESSION_ID"  # a nested `claude` sets its own; it would inherit Orca's id


def caller_session() -> str | None:
    """The caller's session id; none under `WORKTREE_CLAIM_PID`, which replaces the whole identity."""
    return None if os.environ.get("WORKTREE_CLAIM_PID") else os.environ.get(SESSION_VAR) or None


def _of_session(proc: Path, session: str) -> bool:
    """Whether a `claude` process resumed `session` (`--resume=<id>`), or was started from within it."""
    args = (proc / "cmdline").read_bytes().split(b"\0")
    env = (proc / "environ").read_bytes().split(b"\0")
    sid = session.encode()
    return (
        any(a == sid or a.endswith(b"=" + sid) for a in args)
        or f"{SESSION_VAR}={session}".encode() in env
    )


def _checkout(path: Path) -> Path | None:
    """The root of the git checkout around `path`; None when the folder is gone or in no checkout."""
    if not path.is_dir():
        return None
    return next((p for p in (path, *path.parents) if (p / ".git").exists()), None)


def _own_processes() -> set[int]:
    """This process and its ancestors: the asking session is not a worker of the claim it asks about."""
    pids, pid = set(), os.getpid()
    while pid > 1 and pid not in pids:
        pids.add(pid)
        parent = _proc_field(pid, "PPid")
        pid = int(parent) if parent and parent.isdigit() else 0
    return pids


def agent_at_work(claim: Claim, worktree) -> bool:
    """Whether another `claude` process on this host is of the claim's session, or works in `worktree`
    or in one of its task worktrees (`<worktree>--t<n>-<m>`). False without `/proc`."""
    root = _checkout(Path(worktree).resolve())
    own = _own_processes()
    for entry in Path("/proc").glob("[0-9]*"):
        pid = int(entry.name)
        if pid in own or not _is_claude(pid):
            continue
        try:
            if claim.session and _of_session(entry, claim.session):
                return True
            at = _checkout(Path(os.readlink(entry / "cwd")))
        except OSError:  # it ended, or it is another user's
            continue
        if (
            root
            and at
            and (at == root or re.fullmatch(re.escape(str(root)) + r"--t\d+-\d+", str(at)))
        ):
            return True
    return False


# --- the decision ---------------------------------------------------------------------------------


def is_live(claim: Claim, host: str, alive: Callable[[int], bool]) -> bool:
    """Unreleased and, on this host, its pid runs; no pid or another host is live until released.

    A pid whose process started at another time than the claim records (Windows) is a reused one."""
    if claim.host != host or claim.pid is None:
        return True
    if claim.started is not None and pid_started(claim.pid) not in (None, claim.started):
        return False
    return alive(claim.pid)


def decide(
    existing: Claim | None,
    *,
    caller_pid: int | None,
    holder: str,
    kind: str,
    host: str,
    dirty: bool,
    alive: Callable[[int], bool] = pid_alive,
    caller_started: int | None = None,
    caller_session: str | None = None,
) -> tuple[bool, str]:
    """Whether `take` succeeds, and why not. Pure: the facts are arguments.

    A claim that records its process's start (Windows) is the caller's only when the starts match too."""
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
    if is_live(existing, host, alive):
        return False, f"held by {existing.holder} ({existing.kind})"
    strict = kind in STRICT_KINDS or existing.kind in STRICT_KINDS
    if not dirty:
        return True, "dead holder, clean tree"
    if not strict and existing.holder == holder:
        return True, "own, resumed"
    return False, f"stale claim of {existing.holder} ({existing.kind}) over a dirty tree"


# --- files ----------------------------------------------------------------------------------------


def git_dir(worktree: Path) -> Path:
    r = subprocess.run(
        ["git", "-C", str(worktree), "rev-parse", "--absolute-git-dir"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if r.returncode != 0:
        raise ClaimError(f"not a git worktree: {worktree}")
    return Path(r.stdout.strip())


def is_dirty(worktree: Path) -> bool:
    r = subprocess.run(
        ["git", "-C", str(worktree), "status", "--porcelain"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if r.returncode != 0:
        raise ClaimError(f"git status failed in {worktree}")
    return bool(r.stdout.strip())


def _parse(path: Path) -> Claim | None:
    try:
        text = path.read_text()
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError):
        return Claim("other", UNKNOWN, None, UNKNOWN, 0.0)
    try:
        d = json.loads(text)
        if not math.isfinite(float(d["time"])):
            raise ValueError("time is not a finite number")
        pid, started = d.get("pid"), d.get("started")
        return Claim(
            str(d["kind"]),
            str(d["holder"]),
            int(pid) if pid is not None else None,
            str(d["host"]),
            float(d["time"]),
            d.get("task"),
            int(started) if started is not None else None,
            str(d["session"]) if d.get("session") else None,
        )
    except (
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        OverflowError,
        RecursionError,
    ):  # Python 3.11 raises RecursionError on "[" * 5000
        return Claim("other", UNKNOWN, None, UNKNOWN, 0.0)


def read_claim(worktree) -> Claim | None:
    """The worktree's claim, or None when free. Unreadable reads as live, holder "unknown". No lock."""
    return _parse(git_dir(Path(worktree)) / "claim")


def _as_dict(claim: Claim) -> dict:
    """The claim's fields; `started` and `session` only when recorded, so other claims are unchanged."""
    return {
        k: v for k, v in asdict(claim).items() if v is not None or k not in ("started", "session")
    }


def _write(path: Path, claim: Claim) -> None:
    tmp = path.with_name(f"claim.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(_as_dict(claim)))
    os.replace(tmp, path)


def _try_lock(fh) -> None:
    """Lock `fh` without waiting; OSError when another holds it."""
    if WINDOWS:
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)


def _unlock(fh) -> None:
    if WINDOWS:
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        fcntl.flock(fh, fcntl.LOCK_UN)


@contextmanager
def locked(gdir: Path, timeout: float = LOCK_TIMEOUT):
    try:
        lock = open(gdir / "claim.lock", "a")  # noqa: SIM115 - closed by the `with` below
    except OSError as error:
        raise ClaimError(f"claim lock cannot be opened: {error}") from error
    with lock as fh:
        deadline = time.monotonic() + timeout
        while True:
            try:
                _try_lock(fh)
                break
            except OSError as error:
                if time.monotonic() >= deadline:
                    raise ClaimError("claim lock not granted in 10 s") from error
                time.sleep(0.02)
        try:
            yield
        finally:
            _unlock(fh)


# --- commands -------------------------------------------------------------------------------------

_TAKE = "take"  # the subcommand names `main` compares
_RELEASE = "release"


def default_holder(kind: str) -> str:
    return f"{getpass.getuser()}@{socket.gethostname()}:{kind}"


def take(worktree: Path, kind: str, holder: str | None, task: str | None) -> tuple[int, str]:
    gdir = git_dir(worktree)
    holder = holder or default_holder(kind)
    host = socket.gethostname()
    pid, session = caller_pid(), caller_session()
    started = None
    if WINDOWS and pid is not None:
        alive, started = _win_process(pid)
        if alive is None or (
            alive and started is None
        ):  # a live process the claim could not tell apart
            return 1, f"worktree claim refused: process {pid} cannot be read"
    with locked(gdir):
        existing = _parse(gdir / "claim")
        ok, why = decide(
            existing,
            caller_pid=pid,
            holder=holder,
            kind=kind,
            host=host,
            dirty=is_dirty(worktree) if existing is not None else False,
            alive=lambda p: pid_alive(p, existing.started) or agent_at_work(existing, worktree),
            caller_started=started,
            caller_session=session,
        )
        if not ok:
            return 1, f"worktree claim refused: {why}"
        _write(gdir / "claim", Claim(kind, holder, pid, host, time.time(), task, started, session))
    return 0, f"claimed {kind} as {holder}"


def release(worktree: Path, holder: str | None, force: bool) -> tuple[int, str]:
    gdir = git_dir(worktree)
    pid, session = caller_pid(), caller_session()
    with locked(gdir):
        existing = _parse(gdir / "claim")
        if existing is None:
            return 0, "no claim"
        # A holder string alone is not identity (bot sessions share one): it counts only when the
        # recorded pid is dead or unknown, never against a live other pid.
        by_pid = (
            pid is not None and existing.pid == pid and existing.started in (None, pid_started(pid))
        )
        by_holder = (
            holder is not None
            and existing.holder == holder
            and (existing.pid is None or not pid_alive(existing.pid, existing.started))
        )
        by_session = session is not None and existing.session == session
        mine = by_pid or by_session or by_holder
        if not (force or mine):
            return (
                1,
                f"worktree claim held by {existing.holder} ({existing.kind}); release --force is a person's",
            )
        (gdir / "claim").unlink()
    return 0, "released"


def claim_live(claim: Claim, worktree=None) -> bool:
    """`is_live` on this host with the claim's own process check and, given its worktree, the agents
    at work there (the precheck's check)."""
    return is_live(
        claim,
        socket.gethostname(),
        lambda p: (
            pid_alive(p, claim.started) or (worktree is not None and agent_at_work(claim, worktree))
        ),
    )


def show(worktree: Path, as_json: bool) -> str:
    claim = read_claim(worktree)
    if as_json:
        return json.dumps(_as_dict(claim) if claim else None)
    if claim is None:
        return "free"
    age = int(time.time() - claim.time)
    task = f" task={claim.task}" if claim.task else ""
    return f"{claim.kind} {claim.holder} pid={claim.pid} host={claim.host} age={age}s{task}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="One writer per worktree.")
    parser.add_argument(
        "--worktree", default=".", help="the worktree (default: the current directory)"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("take")
    t.add_argument("kind", choices=KINDS)
    t.add_argument("--holder")
    t.add_argument("--task")
    r = sub.add_parser("release")
    r.add_argument("--holder")
    r.add_argument("--force", action="store_true")
    s = sub.add_parser("show")
    s.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    wt = Path(args.worktree)
    try:
        if args.command == _TAKE:
            code, line = take(wt, args.kind, args.holder, args.task)
        elif args.command == _RELEASE:
            code, line = release(wt, args.holder, args.force)
        else:
            code, line = 0, show(wt, args.json)
    except ClaimError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(line, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
