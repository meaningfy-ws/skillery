#!/usr/bin/env python3
"""Stop hook: hold the session that merged a stage once when its hand-over is not valid (hook-driven-sessions, D-3, D-4).

Usage: stop-gate.py --repo <owner/name>   (the hook JSON arrives on stdin: session_id, transcript_path,
                                           stop_hook_active)

Armed only when the session's transcript holds a Bash call running `merge-ready.sh ci <n>` or
`merge-ready.sh local-gates <n> ...`; the last such call names the pull request. For a stage PR whose
hand-over has problems the first Stop of the session prints `{"decision": "block", "reason": ...}` naming
every problem and writes one marker file; any later Stop of the session, or one with `stop_hook_active`,
prints a `systemMessage` with the remaining problems instead (INV-4). When GitHub or the input cannot be
read it prints a `systemMessage` and never blocks (INV-5). Exit 0 always. `gh` reads only (INV-3); the
note rules are `check-handover.py`'s, imported by path (INV-2). The marker is the only write.
Standard library only.
"""

import importlib.util
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

MAX_LINE = 1_000_000  # transcript lines longer than this are skipped, never held in memory
MERGE_CALL = re.compile(r"merge-ready\.sh[\"']?\s+(?:ci|local-gates)(?:\s+(\S+))?")
SAFE_SESSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")


def bash_commands(lines):
    """Every Bash command of the assistant tool calls in the JSONL `lines` (malformed lines are skipped)."""
    for line in lines:
        if "merge-ready.sh" not in line:
            continue
        try:
            content = json.loads(line)["message"]["content"]
            items = [i for i in content if i["type"] == "tool_use" and i["name"] == "Bash"]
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
            last = call.group(1)
    return int(last) if last is not None and last.isascii() and last.isdigit() else None


def marker_path(session: str, create: bool) -> Path | None:
    """The session's marker path under a private per-user folder; None when the folder cannot be trusted."""
    if not SAFE_SESSION.fullmatch(session) or session in (".", ".."):
        return None
    folder = Path(tempfile.gettempdir()) / f"stage-gate-{os.getuid()}"
    try:
        if create:
            try:
                folder.mkdir(mode=0o700)
            except FileExistsError:
                pass
        info = folder.lstat()
    except OSError:
        return None
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid():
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
        os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600))
    except OSError:
        return False
    return True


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
        return {"systemMessage": f"stage gate: could not read GitHub for PR #{pr}, no decision ({err})"}
    if not found.is_stage or not problems:
        return {}
    listed = "\n".join(f"- {p}" for p in problems)
    session = event.get("session_id")
    if not isinstance(session, str):
        return {"systemMessage": f"stage gate: could not decide, no session id; hand-over of PR #{pr}:\n{listed}"}
    if event.get("stop_hook_active") or has_marker(session):
        return {"systemMessage": f"stage gate: the hand-over of PR #{pr} still has problems:\n{listed}"}
    if not write_marker(session):
        return {"systemMessage": f"stage gate: could not decide, no safe marker; hand-over of PR #{pr}:\n{listed}"}
    return {
        "decision": "block",
        "reason": (
            f"The hand-over of the merged stage PR #{pr} is not valid. Fix it in one commit that changes only "
            f"the hand-over note, push it, then end:\n{listed}"
        ),
    }


def main(argv: list[str], stdin) -> int:
    try:
        if len(argv) != 2 or argv[0] != "--repo":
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
    sys.exit(main(sys.argv[1:], sys.stdin))
