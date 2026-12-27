#!/usr/bin/env python3
"""The one definition of a valid hand-over note (epic-delivery, D-1, D-12).

Usage: check-handover.py <change-dir>
       check-handover.py --pr <n> --repo <owner/name>

Prints one problem per line. Exit 0: the note is valid (or the pull request is not a stage PR, printed
as `not a stage PR: #<n>`); 1: problems found; 2: usage error, an unreadable change folder or a
pull request that cannot be read (`cannot read PR #<n>: ...`). `--pr` reads GitHub with `gh`, read
calls only; a merged pull request is judged on its base branch, as its head can no longer change.
On a pull request that archives a change, `--pr` checks the archived note, when there is one (#1134).
Standard library only; tests and hooks import this file by path.
"""

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from urllib.parse import quote

HEADINGS = ["Done", "Decided since the PLAN", "Open", "Next", "Prompt"]
# Optional, right after Open: what the next stage waits for. It never blocks the merge of this one (#971).
HOLD = "Held until"
_HOLD_SECTION = re.compile(
    r"^## held\b[^\n]*$(.*?)(?=^## |\Z)", re.M | re.S | re.I
)  # a misspelt heading holds too
_HOLD_LINE = re.compile(r"(?:[-*]\s+)?`?([a-z0-9][a-z0-9-]*)`? archived(?:\s*\([^)]*\))?\.?")
LOG = "evidence/decisions-log.md"
# The page `make roadmap` regenerates from the note goes in the note's commit (stage loop, merge-ready.sh).
ROADMAP_PAGE = "docs/development/roadmap.html"


# `## Open` lists blockers only: what the stage's own merge resolves, or a pointer to a tasks.md todo, is none.
_NOT_A_BLOCKER = re.compile(
    r"\bstages? \d+ (?:is|are) not merged\b|\bopen its PR\b|\btasks\.md\b.*\bOpen todos\b|\bOpen todos\b.*\btasks\.md\b",
    re.I,
)


def headings(text: str) -> list[str]:
    return re.findall(r"^## (.+?)\s*$", text, flags=re.M)


def section(text: str, name: str) -> str:
    m = re.search(rf"^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    return m.group(1) if m else ""


def holds(text: str) -> list[tuple[str, str | None]]:
    """Each line of `## Held until` with the change it waits for, None when it names none."""
    lines = [
        line.strip()
        for body in _HOLD_SECTION.findall(text)
        for line in body.splitlines()
        if line.strip()
    ]
    if [line.rstrip(".").lower() for line in lines] == ["none"]:
        return []
    return [(line, m.group(1) if (m := _HOLD_LINE.fullmatch(line)) else None) for line in lines]


def _starts_with_accept(next_section: str) -> bool:
    """The last stage's note names the acceptance instead of a task (D-12 a)."""
    first = next((line.strip() for line in next_section.splitlines() if line.strip()), "")
    return first.startswith("Accept")


_UNTICKED = " "


def _delivered(tasks: str) -> bool:
    """Every task box under a numbered `## <n>.` stage is ticked: Next names a step after the build (#750).
    Parsed as the roadmap's `delivered` position parses it (`tools/roadmap/derive.py`, `_sections`)."""
    stages = re.findall(r"^##\s+\d+\..*?(?=^##\s|\Z)", tasks, flags=re.M | re.S)
    boxes = [box for s in stages for box in re.findall(r"^\s*-\s+\[([ xX])\]", s, re.M)]
    return bool(boxes) and _UNTICKED not in boxes


def check_texts(change: str | None, text: str, tasks: str, design: str, log: str) -> list[str]:
    """The one definition of the note rules, applied to the texts of note, tasks.md, design.md and the log.

    A `D-n` is a PLAN decision (`### D-n` or `**D-n ` in design.md) or a delivery decision (`· D-n ·` in
    evidence/decisions-log.md); `log` is empty when the change has no decisions log. `change` is
    None for an archived change: no session follows, so the Prompt is free text.
    """
    problems = []
    after_open = HEADINGS.index("Open") + 1
    if headings(text) not in (HEADINGS, [*HEADINGS[:after_open], HOLD, *HEADINGS[after_open:]]):
        problems.append(f"headings {headings(text)} are not {HEADINGS}")
    for line, waits_for in holds(text):
        if waits_for is None:
            problems.append(f"{HOLD} holds a line that is not `<change-id> archived`: {line}")
    task_ids = set(re.findall(r"^- \[[ x]\] (\d+\.\d+)\b", tasks, re.M))
    next_section = section(text, "Next")
    named = re.findall(r"\btask (\d+\.\d+)\b", next_section)
    if not (_starts_with_accept(next_section) or _delivered(tasks)) and (
        not named or not set(named) <= task_ids
    ):
        problems.append(f"Next names no existing task: {named}")
    for line in section(text, "Open").splitlines():
        if _NOT_A_BLOCKER.search(line):
            problems.append(
                f"Open holds a line that is not a blocker (its own merge or a tasks.md todo): {line.strip()}"
            )
    if change is not None and f"openspec/changes/{change}" not in section(text, "Prompt"):
        problems.append("Prompt does not name the change folder")
    for d in sorted(set(re.findall(r"\bD-\d+\b", text))):
        in_design = f"**{d} " in design or re.search(rf"^#+ {d}\b", design, re.M)
        if not in_design and f"· {d} ·" not in log:
            problems.append(f"{d} is in neither design.md nor {LOG}")
    return problems


def check_handover(change_dir: Path) -> list[str]:
    """Return the problems of the change's hand-over note; empty means it is valid.

    Raises OSError when `tasks.md` or `design.md` cannot be read.
    """
    note = change_dir / "handover.md"
    if not note.is_file():
        return [f"missing hand-over note: {note}"]
    log = change_dir / LOG
    return check_texts(
        change_dir.name,
        note.read_text(encoding="utf-8"),
        (change_dir / "tasks.md").read_text(encoding="utf-8"),
        (change_dir / "design.md").read_text(encoding="utf-8"),
        log.read_text(encoding="utf-8") if log.is_file() else "",
    )


GH_TIMEOUT = 15
_CHANGE_FILE = re.compile(r"^openspec/changes/(?!archive/)([^/]+)/")
_ARCHIVED_TASKS = re.compile(r"^(openspec/changes/archive/\d{4}-\d{2}-\d{2}-([^/]+))/tasks\.md$")
_HTTP_404 = "HTTP 404"
_ADDED = "added"
_MERGE_PARENTS = 2
_MERGED = "MERGED"


class NotFoundError(OSError):
    """GitHub answered 404 for a file."""


NotFound = NotFoundError  # the name before the rename


@dataclass(frozen=True)
class PrView:
    base: str  # the branch it merges into
    head: str
    state: str


@dataclass(frozen=True)
class PrChange:
    change: str
    is_stage: bool
    head: str
    tasks: str | None
    note: str | None  # read for a stage only
    archived: str | None = (
        None  # the one folder the pull request adds to the archive, of any change
    )


def _gh(*args: str) -> str:
    """Run one read-only `gh` call; raise OSError on failure, NotFound on a 404."""
    try:
        done = subprocess.run(
            ["gh", *args], capture_output=True, text=True, encoding="utf-8", timeout=GH_TIMEOUT
        )
    except subprocess.TimeoutExpired as err:
        raise OSError(f"gh timed out after {GH_TIMEOUT} s") from err
    except UnicodeDecodeError as err:
        raise OSError(f"the answer is not UTF-8: {err}") from err
    if done.returncode != 0:
        message = done.stderr.strip() or f"gh exited {done.returncode}"
        raise (NotFound if _HTTP_404 in message else OSError)(message)
    return done.stdout


def _json_values(text: str) -> list:
    """Every JSON value of `text` (`gh --paginate` prints one array per page)."""
    decoder, values, i = json.JSONDecoder(), [], 0
    while i < len(text):
        if text[i].isspace():
            i += 1
            continue
        value, i = decoder.raw_decode(text, i)
        values.append(value)
    return values


def _raw(repo: str, path: str, ref: str) -> str | None:
    """The file's text at `ref`, a commit or a branch, or None when it does not exist there."""
    try:
        return _gh(
            "api",
            "-H",
            "Accept: application/vnd.github.raw",
            f"repos/{repo}/contents/{path}?ref={quote(ref)}",
        )
    except NotFound:
        return None


def pr_view(pr: int, repo: str) -> PrView:
    """The pull request's base branch, head commit and state; OSError when it cannot be read."""
    try:
        fields = "baseRefName,headRefOid,state"
        view = json.loads(_gh("pr", "view", str(pr), "--repo", repo, "--json", fields))
        return PrView(view["baseRefName"], view["headRefOid"], view["state"])
    except (ValueError, KeyError, TypeError) as err:
        raise OSError(f"unexpected GitHub answer: {err}") from err


def _archived_folders(files: list[dict]) -> dict[str, str]:
    """Each archive folder whose tasks.md the pull request adds, or moves from an open change, with its change id."""
    return {
        m[1]: m[2]
        for f in files
        if (m := _ARCHIVED_TASKS.match(f["filename"]))
        and (f["status"] == _ADDED or _CHANGE_FILE.match(f.get("previous_filename", "")))
    }


def fetch_pr_change(pr: int, repo: str, head: str | None = None) -> PrChange:
    """Read the pull request's change folder and kind from GitHub, at `head` when the caller has read it;
    OSError when it cannot be read."""
    head = head or pr_view(pr, repo).head
    try:
        files = [
            f
            for page in _json_values(_gh("api", "--paginate", f"repos/{repo}/pulls/{pr}/files"))
            for f in page
        ]
        names = [f["filename"] for f in files]
        if not any(map(_CHANGE_FILE.match, names)):  # an archive move may be renames only (#1134)
            names = [f.get("previous_filename", "") for f in files]
        changes = {m.group(1) for name in names if (m := _CHANGE_FILE.match(name))}
        archived = _archived_folders(files)
        changes = changes or set(archived.values())  # none open: a change new in the archive
        if len(changes) != 1:
            raise OSError(f"{len(changes)} change folders outside archive/: {sorted(changes)}")
        (change,) = changes
        base = f"openspec/changes/{change}"
        adds_plan = any(
            f["filename"] in (f"{base}/tasks.md", f"{base}/design.md") and f["status"] == _ADDED
            for f in files
        )
    except (ValueError, KeyError, TypeError) as err:
        raise OSError(f"unexpected GitHub answer: {err}") from err
    tasks = _raw(repo, f"{base}/tasks.md", head)
    is_stage = tasks is not None and not adds_plan
    note = _raw(repo, f"{base}/handover.md", head) if is_stage else None
    folder = next(iter(archived)) if len(archived) == 1 else None
    return PrChange(change, is_stage, head, tasks, note, folder)


def _last_commit_files(pr: int, repo: str, head: str) -> list[str]:
    """The files of the pull request's last commit that is not a merge: the base branch may be merged in
    after the note (#1090)."""
    try:
        commit = json.loads(_gh("api", f"repos/{repo}/commits/{head}"))
        if len(commit["parents"]) > 1:
            pages = _json_values(_gh("api", "--paginate", f"repos/{repo}/pulls/{pr}/commits"))
            own = [c["sha"] for page in pages for c in page if len(c["parents"]) < _MERGE_PARENTS]
            if own:
                commit = json.loads(_gh("api", f"repos/{repo}/commits/{own[-1]}"))
        return sorted(f["filename"] for f in commit["files"])
    except (ValueError, KeyError, TypeError) as err:
        raise OSError(f"unexpected GitHub answer: {err}") from err


def check_pr(pr: int, repo: str, view: PrView | None = None) -> tuple[PrChange, list[str]]:
    """The PrChange and the problems of its hand-over; empty problems on a non-stage PR.

    The head of a merged pull request is frozen, so its texts are read on the base branch, where a later
    commit can correct them (#1090); a change that is no longer open there has no problem left.
    """
    view = view or pr_view(pr, repo)
    found = fetch_pr_change(pr, repo, view.head)
    if not found.is_stage:
        return found, []
    base = f"openspec/changes/{found.change}"
    ref, corrected = found.head, False
    if view.state == _MERGED:
        ref = view.base
        tasks = _raw(repo, f"{base}/tasks.md", ref)
        if tasks is None:
            return found, []
        note = _raw(repo, f"{base}/handover.md", ref)
        corrected = note != found.note
        found = replace(found, tasks=tasks, note=note)
    if found.note is None:
        return found, [f"missing hand-over note: {base}/handover.md"]
    design = _raw(repo, f"{base}/design.md", ref)
    if design is None:
        raise OSError(f"{base} lacks design.md at {ref}")
    problems = check_texts(
        found.change, found.note, found.tasks, design, _raw(repo, f"{base}/{LOG}", ref) or ""
    )
    if corrected:  # the note is newer than the head commit
        return found, problems
    changed = _last_commit_files(pr, repo, found.head)
    if [f for f in changed if f != ROADMAP_PAGE] != [f"{base}/handover.md"]:
        problems.append(
            f"last non-merge commit changes {changed}, not only {base}/handover.md and the roadmap page"
        )
    return found, problems


def check_archived(folder: str, repo: str, ref: str) -> list[str] | None:
    """The problems of the note in the archived `folder` at `ref`; None when it has no note or no tasks.md.

    The last-commit rule is not applied: the archive commit may carry the note (#1134).
    """
    tasks, note = (_raw(repo, f"{folder}/{name}", ref) for name in ("tasks.md", "handover.md"))
    if tasks is None or note is None:
        return None
    design = _raw(repo, f"{folder}/design.md", ref)
    if design is None:
        raise OSError(f"{folder} lacks design.md at {ref}")
    log = _raw(repo, f"{folder}/{LOG}", ref) or ""
    return check_texts(None, note, tasks, design, log)


def _main_pr(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="check-handover.py", exit_on_error=False)
    parser.add_argument("--pr", required=True)
    parser.add_argument("--repo", required=True)
    try:
        args = parser.parse_args(argv)
    except (argparse.ArgumentError, SystemExit):
        return 2
    if not args.pr.isdigit():
        print(f"usage: --pr must be a number, got {args.pr!r}", file=sys.stderr)
        return 2
    try:
        view = pr_view(int(args.pr), args.repo)
        found, problems = check_pr(int(args.pr), args.repo, view)
        if not found.is_stage:
            ref = view.base if view.state == _MERGED else found.head
            problems = check_archived(found.archived, args.repo, ref) if found.archived else None
    except OSError as err:
        print(f"cannot read PR #{args.pr}: {err}", file=sys.stderr)
        return 2
    if problems is None:
        print(f"not a stage PR: #{args.pr}")
        return 0
    for problem in problems:
        print(problem)
    return 1 if problems else 0


def main(argv: list[str]) -> int:
    if argv and argv[0].startswith("--"):
        return _main_pr(argv)
    if len(argv) != 1:
        print(
            "usage: check-handover.py <change-dir> | --pr <n> --repo <owner/name>", file=sys.stderr
        )
        return 2
    change_dir = Path(argv[0])
    if not change_dir.is_dir():
        print(f"not a change folder: {change_dir}", file=sys.stderr)
        return 2
    try:
        problems = check_handover(change_dir)
    except OSError as err:
        print(f"cannot read {change_dir}: {err}", file=sys.stderr)
        return 2
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
