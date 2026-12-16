#!/usr/bin/env python3
"""`worktree_claim.py`: one writer per worktree (`branch-discipline` D-11; `roadmap-lead` D-2, INV-4).

`take <kind>`, `release` and `show [--json]` keep one claim per worktree in its private git directory
(`<git-dir>/claim`), read and written under `flock` on `claim.lock`. `read_claim(worktree)` reads
without the lock and has no side effect. Exit codes: 0 done, 1 refused (one line naming the holder),
2 environment failure (not a repository, lock not granted in 10 s). Standard library only.
"""

import argparse
import fcntl
import getpass
import json
import os
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Optional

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
    pid: Optional[int]
    host: str
    time: float
    task: Optional[str] = None


# --- pids ----------------------------------------------------------------------------------------

def pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
    except (OSError, IndexError):
        return True
    return state != "Z"


def _proc_field(pid: int, name: str) -> Optional[str]:
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith(name + ":"):
                return line.split(":", 1)[1].strip()
    except OSError:
        return None
    return None


def _is_claude(pid: int) -> bool:
    if (_proc_field(pid, "Name") or "") == "claude":
        return True
    try:
        argv0 = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")[0].decode(errors="replace")
    except OSError:
        return False
    return Path(argv0).name == "claude"


def caller_pid() -> Optional[int]:
    """`WORKTREE_CLAIM_PID` (a number, or `none`), else `ORCA_HOOK_AGENT_PID`, else the first `claude` ancestor."""
    for var in ("WORKTREE_CLAIM_PID", "ORCA_HOOK_AGENT_PID"):
        value = os.environ.get(var)
        if value:
            return int(value) if value.isdigit() else None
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


# --- the decision ---------------------------------------------------------------------------------

def is_live(claim: Claim, host: str, alive: Callable[[int], bool]) -> bool:
    """Unreleased and, on this host, its pid runs; no pid or another host is live until released."""
    return claim.host != host or claim.pid is None or alive(claim.pid)


def decide(
    existing: Optional[Claim],
    *,
    caller_pid: Optional[int],
    holder: str,
    kind: str,
    host: str,
    dirty: bool,
    alive: Callable[[int], bool] = pid_alive,
) -> tuple[bool, str]:
    """Whether `take` succeeds, and why not. Pure: the facts are arguments."""
    if existing is None:
        return True, "free"
    if caller_pid is not None and existing.pid == caller_pid:
        return True, "own"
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
    r = subprocess.run(["git", "-C", str(worktree), "rev-parse", "--absolute-git-dir"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise ClaimError(f"not a git worktree: {worktree}")
    return Path(r.stdout.strip())


def is_dirty(worktree: Path) -> bool:
    r = subprocess.run(["git", "-C", str(worktree), "status", "--porcelain"], capture_output=True, text=True)
    if r.returncode != 0:
        raise ClaimError(f"git status failed in {worktree}")
    return bool(r.stdout.strip())


def _parse(path: Path) -> Optional[Claim]:
    try:
        text = path.read_text()
    except FileNotFoundError:
        return None
    except OSError:
        return Claim("other", UNKNOWN, None, UNKNOWN, 0.0)
    try:
        d = json.loads(text)
        pid = d.get("pid")
        return Claim(str(d["kind"]), str(d["holder"]), int(pid) if pid is not None else None,
                     str(d["host"]), float(d["time"]), d.get("task"))
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):  # Python 3.11 raises RecursionError on "[" * 5000
        return Claim("other", UNKNOWN, None, UNKNOWN, 0.0)


def read_claim(worktree) -> Optional[Claim]:
    """The worktree's claim, or None when free. Unreadable reads as live, holder "unknown". No lock."""
    return _parse(git_dir(Path(worktree)) / "claim")


def _write(path: Path, claim: Claim) -> None:
    tmp = path.with_name(f"claim.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(asdict(claim)))
    os.replace(tmp, path)


@contextmanager
def locked(gdir: Path, timeout: float = LOCK_TIMEOUT):
    with open(gdir / "claim.lock", "a") as fh:
        deadline = time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise ClaimError("claim lock not granted in 10 s")
                time.sleep(0.02)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


# --- commands -------------------------------------------------------------------------------------

def default_holder(kind: str) -> str:
    return f"{getpass.getuser()}@{socket.gethostname()}:{kind}"


def take(worktree: Path, kind: str, holder: Optional[str], task: Optional[str]) -> tuple[int, str]:
    gdir = git_dir(worktree)
    holder = holder or default_holder(kind)
    host = socket.gethostname()
    pid = caller_pid()
    with locked(gdir):
        existing = _parse(gdir / "claim")
        ok, why = decide(existing, caller_pid=pid, holder=holder, kind=kind, host=host,
                         dirty=is_dirty(worktree) if existing is not None else False)
        if not ok:
            return 1, f"worktree claim refused: {why}"
        _write(gdir / "claim", Claim(kind, holder, pid, host, time.time(), task))
    return 0, f"claimed {kind} as {holder}"


def release(worktree: Path, holder: Optional[str], force: bool) -> tuple[int, str]:
    gdir = git_dir(worktree)
    pid = caller_pid()
    with locked(gdir):
        existing = _parse(gdir / "claim")
        if existing is None:
            return 0, "no claim"
        # A holder string alone is not identity (bot sessions share one): it counts only when the
        # recorded pid is dead or unknown, never against a live other pid.
        by_pid = pid is not None and existing.pid == pid
        by_holder = (holder is not None and existing.holder == holder
                     and (existing.pid is None or not pid_alive(existing.pid)))
        mine = by_pid or by_holder
        if not (force or mine):
            return 1, f"worktree claim held by {existing.holder} ({existing.kind}); release --force is a person's"
        (gdir / "claim").unlink()
    return 0, "released"


def show(worktree: Path, as_json: bool) -> str:
    claim = read_claim(worktree)
    if as_json:
        return json.dumps(asdict(claim) if claim else None)
    if claim is None:
        return "free"
    age = int(time.time() - claim.time)
    task = f" task={claim.task}" if claim.task else ""
    return f"{claim.kind} {claim.holder} pid={claim.pid} host={claim.host} age={age}s{task}"


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="One writer per worktree.")
    parser.add_argument("--worktree", default=".", help="the worktree (default: the current directory)")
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
        if args.command == "take":
            code, line = take(wt, args.kind, args.holder, args.task)
        elif args.command == "release":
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
