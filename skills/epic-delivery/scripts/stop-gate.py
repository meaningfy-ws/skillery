#!/usr/bin/env python3
"""Stop hook: hold the session that merged a stage once when its hand-over is not valid (hook-driven-sessions, D-3, D-4).

Usage: stop-gate.py --repo <owner/name>   (the hook JSON arrives on stdin: session_id, transcript_path,
                                           stop_hook_active)

Armed only when the session's transcript holds a Bash call running `merge-ready.sh ci <n>` or
`merge-ready.sh local-gates <n> ...`; the last such call names the pull request. A mention in an echo, grep, git
or gh command does not count. Accepted, since it holds once at most: a call that failed, or whose merge then
failed, and a mention in a heredoc or after a `;` inside quotes arm it too. For a stage PR whose
hand-over has problems the first Stop of the session prints `{"decision": "block", "reason": ...}` naming
every problem and writes one marker file; any later Stop of the session, or one with `stop_hook_active`,
prints a `systemMessage` with the remaining problems instead (INV-4). When GitHub or the input cannot be
read it prints a `systemMessage` and never blocks (INV-5). Exit 0 always. `gh` reads only (INV-3); the
note rules are `check-handover.py`'s, imported by path (INV-2). The marker is the only write; it is in
`~/.local/state/skillery-stage-gate/`, as a temporary directory may be cleaned while the session lives.
Standard library only.
"""

import contextlib
import importlib.util
import json
import os
import re
import stat
import sys
from pathlib import Path

MAX_LINE = 1_000_000  # transcript lines longer than this are skipped, never held in memory
SCRIPT_NAME = "merge-ready.sh"  # a transcript line without it holds no merge call
TOOL_USE = "tool_use"
BASH = "Bash"
WINDOWS = "nt"  # the value of `os.name` there
ARGUMENTS = 2  # `--repo` and its value
REPO_FLAG = "--repo"
# Any call counts, whatever wraps it, unless the command it stands in is one that only names the script: a missed
# merge ends unchecked in silence, a false one holds the session once.
MERGE_CALL = re.compile(
    r"merge-ready\.sh[\"']?\s+(?:ci|local-gates)(?:\s+[\"']?([^\s;&|()`\"']+))?"
)
MENTION = re.compile(r"[\s({]*(?:echo|printf|grep|rg|git|gh)\s")
COMMAND_START = re.compile(r"[\n;&|]|\$\(")
SUBSTITUTION = re.compile(
    r"\$\([^()\n]*\)"
)  # a closed one before the call is part of its path or a value
LOOK_BACK = 2000  # characters read before a call to find the command it stands in
SAFE_SESSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")


def bash_commands(lines):
    """Every Bash command of the assistant tool calls in the JSONL `lines` (malformed lines are skipped)."""
    for line in lines:
        if SCRIPT_NAME not in line:
            continue
        try:
            content = json.loads(line)["message"]["content"]
            items = [i for i in content if i["type"] == TOOL_USE and i["name"] == BASH]
            yield from (str(i["input"]["command"]) for i in items)
        except (ValueError, KeyError, TypeError):
            continue


def bounded_lines(path: str):
    """The lines of the file, those over MAX_LINE dropped without being held; OSError when unreadable."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        while chunk := handle.readline(MAX_LINE + 1):
            if len(chunk) > MAX_LINE and not chunk.endswith("\n"):
                while (rest := handle.readline(MAX_LINE)) and not rest.endswith("\n"):
                    pass
                continue
            yield chunk


def merged_pr(path: str) -> int | None:
    """The pull request of the last merge-ready.sh call of the transcript; None when none or no number."""
    last = None
    for command in bash_commands(bounded_lines(path)):
        for call in MERGE_CALL.finditer(command):
            before = SUBSTITUTION.sub("", command[max(call.start() - LOOK_BACK, 0) : call.start()])
            if not MENTION.match(COMMAND_START.split(before)[-1]):
                last = call.group(1)
    return int(last) if last is not None and last.isascii() and last.isdigit() else None


def _windows_sids() -> tuple[str, str]:
    """The SIDs of this process's user and of the default owner of what it creates (Administrators when elevated)."""
    import ctypes
    from ctypes import wintypes

    advapi, kernel = ctypes.WinDLL("advapi32", use_last_error=True), ctypes.WinDLL("kernel32")
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    advapi.OpenProcessToken.argtypes = (
        wintypes.HANDLE,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.HANDLE),
    )
    advapi.GetTokenInformation.argtypes = (
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    )
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    token = wintypes.HANDLE()
    if not advapi.OpenProcessToken(
        kernel.GetCurrentProcess(), 0x8, ctypes.byref(token)
    ):  # TOKEN_QUERY
        raise OSError("cannot read the process token")
    try:
        sids = []
        for info_class in (1, 4):  # TokenUser, TokenOwner: each starts with the SID pointer
            buf, size = ctypes.create_string_buffer(256), wintypes.DWORD()
            if not advapi.GetTokenInformation(token, info_class, buf, 256, ctypes.byref(size)):
                raise OSError("cannot read the process token")
            sids.append(_sid_text(ctypes.cast(buf, ctypes.POINTER(ctypes.c_void_p))[0]))
        return sids[0], sids[1]
    finally:
        kernel.CloseHandle(token)


def _sid_text(psid) -> str:
    import ctypes
    from ctypes import wintypes

    advapi, kernel = ctypes.WinDLL("advapi32"), ctypes.WinDLL("kernel32")
    advapi.ConvertSidToStringSidW.argtypes = (ctypes.c_void_p, ctypes.POINTER(wintypes.LPWSTR))
    kernel.LocalFree.argtypes = (ctypes.c_void_p,)
    text = wintypes.LPWSTR()
    if not advapi.ConvertSidToStringSidW(psid, ctypes.byref(text)):
        raise OSError("cannot read a SID")
    try:
        return text.value
    finally:
        kernel.LocalFree(ctypes.cast(text, ctypes.c_void_p))


def owned_by_user(path: Path, info=None) -> bool:
    """Whether this user owns `path`: its uid, or on Windows its owner SID."""
    if os.name != WINDOWS:
        return (info or path.lstat()).st_uid == os.getuid()
    import ctypes
    from ctypes import wintypes

    advapi, kernel = ctypes.WinDLL("advapi32"), ctypes.WinDLL("kernel32")
    advapi.GetNamedSecurityInfoW.argtypes = (
        wintypes.LPCWSTR,
        ctypes.c_int,
        wintypes.DWORD,
        *[ctypes.POINTER(ctypes.c_void_p)] * 4,
        ctypes.POINTER(ctypes.c_void_p),
    )
    kernel.LocalFree.argtypes = (ctypes.c_void_p,)
    owner, descriptor = ctypes.c_void_p(), ctypes.c_void_p()
    # SE_FILE_OBJECT, OWNER_SECURITY_INFORMATION
    if advapi.GetNamedSecurityInfoW(
        str(path), 1, 1, ctypes.byref(owner), None, None, None, ctypes.byref(descriptor)
    ):
        return False
    try:
        return _sid_text(owner) in _windows_sids()
    finally:
        kernel.LocalFree(descriptor)


def marker_path(session: str, create: bool) -> Path | None:
    """The session's marker path under a private folder of the user's state; None when the folder cannot be trusted."""
    if not SAFE_SESSION.fullmatch(session):
        return None
    try:
        folder = Path.home() / ".local" / "state" / "skillery-stage-gate"
        if create:
            with contextlib.suppress(FileExistsError):
                folder.mkdir(
                    mode=0o700, parents=True
                )  # on Windows, Python 3.13+ makes it private to the user too
        info = folder.lstat()
        # a junction or other reparse point is never trusted, as a symlink is not
        if (
            not stat.S_ISDIR(info.st_mode)
            or getattr(info, "st_reparse_tag", 0)
            or not owned_by_user(folder, info)
        ):
            return None
    except (OSError, RuntimeError):  # RuntimeError: no home folder
        return None
    return folder / session


def has_marker(session: str) -> bool:
    path = marker_path(session, create=False)
    return path is not None and os.path.lexists(path)


def write_marker(session: str) -> bool:
    """Create the marker without following links; False when it cannot be written."""
    path = marker_path(session, create=True)
    if path is None:
        return False
    try:
        os.close(
            os.open(
                path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600
            )
        )
    except OSError:
        return False
    return True


# The same function is in stage-feed.py, which says why.
def load_handover():
    path = Path(__file__).parent / "check-handover.py"
    spec = importlib.util.spec_from_file_location("check_handover_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def decide(event: dict, repo: str, handover) -> dict:
    """The hook's JSON answer for this Stop event; {} when nothing is to be said."""
    transcript = event.get("transcript_path")
    if not isinstance(transcript, str):
        return {}
    try:
        pr = merged_pr(transcript)
    except OSError:
        return {}
    if pr is None:
        return {}
    try:
        found, problems = handover.check_pr(pr, repo)
    except OSError as err:
        return {
            "systemMessage": f"stage gate: could not read GitHub for PR #{pr}, no decision ({err})"
        }
    if not found.is_stage or not problems:
        return {}
    listed = "\n".join(f"- {p}" for p in problems)
    session = event.get("session_id")
    if not isinstance(session, str):
        return {
            "systemMessage": f"stage gate: could not decide, no session id; hand-over of PR #{pr}:\n{listed}"
        }
    if event.get("stop_hook_active") or has_marker(session):
        return {
            "systemMessage": f"stage gate: the hand-over of PR #{pr} still has problems:\n{listed}"
        }
    if not write_marker(session):
        return {
            "systemMessage": f"stage gate: could not decide, no safe marker; hand-over of PR #{pr}:\n{listed}"
        }
    return {
        "decision": "block",
        "reason": (
            f"The hand-over of the merged stage PR #{pr} is not valid. Fix it in one commit that changes only "
            f"the hand-over note, bring it to the base branch, then end:\n{listed}"
        ),
    }


def main(argv: list[str], stdin) -> int:
    try:
        if len(argv) != ARGUMENTS or argv[0] != REPO_FLAG:
            raise ValueError("usage: stop-gate.py --repo <owner/name>")
        event = json.load(stdin)
        if not isinstance(event, dict):
            raise ValueError("hook input is not a JSON object")
        answer = decide(event, argv[1], load_handover())
    except Exception as err:  # a hook never raises (INV-5)
        answer = {"systemMessage": f"stage gate: could not decide ({err})"}
    if answer:
        print(json.dumps(answer))
    return 0


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")  # the hook JSON is UTF-8 whatever the locale (Windows)
    sys.exit(main(sys.argv[1:], sys.stdin))
