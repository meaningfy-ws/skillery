#!/usr/bin/env python3
"""UserPromptSubmit hook: tell a coordinator its stage's hand-over (hook-driven-sessions, D-1, D-2).

Usage: stage-feed.py --repo <owner/name>   (the hook JSON arrives on stdin, field `prompt`)

Acts only on a prompt holding `[Orca event: GitHub · pr merged` and, after it, a first `Link:` to a pull request
of `--repo`. For a merged stage PR it prints the hand-over's Prompt, Next, Open and any Held until sections (at most
60 lines and 8000 characters), plus a line per problem saying that no stage may start. Anything else prints nothing; a
failed read adds one `stage-feed: <reason>` line on stderr. After the text, for any merge of `--repo`, it
prints the branch census summary (`meaningfy-git-workflow/scripts/census.py --summary`, 20 s timeout);
a census error or timeout is one stderr line. Exit 0 always. `gh` reads only (INV-3);
the note rules are `check-handover.py`'s, imported by path (INV-2). Standard library only.
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CENSUS_TIMEOUT = 20  # seconds
MARKER = "[Orca event: GitHub · pr merged"
MAX_LINES = 60
MAX_CHARS = 8000  # one line of a note can be of any length
MAX_PROBLEM = 500  # characters of one problem line, which may quote the note
MAX_PROBLEMS = 6000  # characters of all problem lines together
CUT = "(cut: read the note for the rest)"
SECTIONS = ("Prompt", "Next", "Open", "Held until")
OPTIONAL_SECTION = "Held until"
MERGED = "MERGED"  # the state of a merged pull request
ARGUMENTS = 2  # `--repo` and its value
REPO_FLAG = "--repo"


def pr_number(prompt: str, repo: str) -> int | None:
    """The number of the event's first `Link:` pull request when the prompt is a merge event of `repo`."""
    link = re.search(r"Link: (https://github\.com/\S+)", prompt.partition(MARKER)[2])
    if not link:
        return None
    m = re.fullmatch(rf"https://github\.com/{re.escape(repo)}/pull/(\d+)", link.group(1))
    return int(m.group(1)) if m else None


def render(change: str, pr: int, note: str | None, problems: list[str], section) -> str:
    """The text told to the session, cut to MAX_LINES and MAX_CHARS, with a line that says so; no problem line is
    dropped, a long one is shortened."""
    width = min(MAX_PROBLEM, MAX_PROBLEMS // max(len(problems), 1))
    tail = [f"Problem: {p}"[:width] for p in problems]
    if tail:
        tail.append("No stage may start until the hand-over is fixed.")
    head = [f"Stage hand-over of openspec/changes/{change} from PR #{pr}:"]
    body: list[str] = []
    for name in SECTIONS if note is not None else ():
        text = section(note, name).strip()
        if text or name != OPTIONAL_SECTION:  # the one optional section
            body += [f"## {name}", *text.splitlines()]
    room = max(MAX_LINES - len(head) - len(tail), 0)
    chars = MAX_CHARS - len("\n".join([*head, CUT, *tail]))
    text = "\n".join(body)
    if len(body) > room or len(text) > chars:
        text = "\n".join([*"\n".join(body[: max(room - 1, 0)])[: max(chars, 0)].splitlines(), CUT])
    return "\n".join([*head, *text.splitlines(), *tail])


def feed(prompt: str, repo: str, handover) -> str:
    """The text to print for this prompt; OSError when GitHub cannot be read."""
    pr = pr_number(prompt, repo)
    if pr is None:
        return ""
    view = handover.pr_view(pr, repo)
    if view.state != MERGED:
        return ""
    found, problems = handover.check_pr(pr, repo, view)
    return (
        render(found.change, pr, found.note, problems, handover.section) if found.is_stage else ""
    )


# The same function is in stop-gate.py: `python3 -I` leaves the script's folder out of `sys.path`, so a shared
# module would need this loader too.
def load_handover():
    path = Path(__file__).parent / "check-handover.py"
    spec = importlib.util.spec_from_file_location("check_handover_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def census_line() -> str:
    """The branch census summary of the current repository; RuntimeError, OSError or TimeoutExpired on failure.

    The script belongs to `meaningfy-git-workflow`, a sibling skill that may sit in another plugin
    bundle: `STAGE_FEED_CENSUS` overrides its path, a missing script is an error the caller reports.
    """
    default = Path(__file__).resolve().parents[2] / "meaningfy-git-workflow/scripts/census.py"
    script = Path(os.environ.get("STAGE_FEED_CENSUS", default))
    if not script.is_file():
        raise RuntimeError(f"census script not found: {script}")
    timeout = float(os.environ.get("STAGE_FEED_CENSUS_TIMEOUT", CENSUS_TIMEOUT))
    done = subprocess.run(
        [sys.executable, str(script), "--summary"],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    if done.returncode != 0:
        raise RuntimeError(f"census failed with exit {done.returncode}")
    return done.stdout.rstrip("\n")


def main(argv: list[str], stdin) -> int:
    try:
        if len(argv) != ARGUMENTS or argv[0] != REPO_FLAG:
            raise ValueError("usage: stage-feed.py --repo <owner/name>")
        prompt = json.load(stdin).get("prompt", "")
        if not isinstance(prompt, str) or MARKER not in prompt:
            return 0
        text = feed(prompt, argv[1], load_handover())
        if text:
            print(text)
        if pr_number(prompt, argv[1]) is not None:
            try:
                line = census_line()
            except subprocess.TimeoutExpired:
                raise RuntimeError("census timed out") from None
            if line:
                print(line)
    except Exception as err:  # a hook never raises (INV-5)
        print(f"stage-feed: {err}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")  # the hook speaks UTF-8 whatever the locale (Windows)
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:], sys.stdin))
