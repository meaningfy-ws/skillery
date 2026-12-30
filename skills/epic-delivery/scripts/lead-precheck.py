#!/usr/bin/env python3
"""The roadmap lead's precheck: what, if anything, a lead session may start now (roadmap-lead D-4, D-5).

Usage: lead-precheck.py --repo <abs> --claim-script <path> [--base develop] [--max-per-day 3]
                        [--max-live 2] [--peek] [--attempts-log <file>] [--roadmap-cmd <cmd>]

Prints one line and exits 0: `<id> plan <pr> plan` for an eligible plan PR, else `<id> <stage> <task>
<kind>` from the roadmap's `next` (the base's `tools.roadmap`, else the installed `skillery_roadmap`,
else `--roadmap-cmd`, to which `next --json` is appended): started EPICs first, the last merged stage's before
the others. An EPIC's `tasks.md` and hand-over are read from its pushed `feature/<id>` where that is ahead of the base. With no item left, `<id> blocked <reason>[,<reason>] blocked` for an EPIC held back until a person
acts, once a day per EPIC (`--peek` prints it only when it is the last line logged today). Exit 1 prints nothing to start (a red base, the daily
cap, at which `--peek` still prints the last line logged today while that item is free, no item left) and, when EPICs were held back, names on stderr each one, `<id> live: <reason>[, <reason>]`; exit 2 is a failure of git, gh, the archive, `next` or the claim script, one stderr line.
It never writes to the repository: it reads, and appends the printed line to the attempts log (not
with `--peek`). The session claims. Standard library plus PyYAML (the roadmap's own).
"""

import argparse
import importlib.util
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

_NT = "nt"  # `os.name` on Windows
WINDOWS = os.name == _NT
if WINDOWS:
    import msvcrt
else:
    import fcntl
_LOCK_AT = 1 << 30  # Windows locks a byte range: one far past the log's text never blocks a reader
# Tools speak UTF-8. On Windows a Python child does so only when told, and a tool's stray byte in the
# code page must not end the reading of its error line.
_TEXT = {
    "capture_output": True,
    "text": True,
    "encoding": "utf-8",
    "errors": "replace" if WINDOWS else "strict",
}

LIVE_REASONS = ("pr", "dirty", "claim", "open", "held", "delivering")
_CHANGE = re.compile(r"openspec/changes/([a-z0-9][a-z0-9-]*)")
_OPEN = re.compile(r"^## Open\s*$(.*?)(?=^## |\Z)", re.M | re.S)
_TICKED = re.compile(r"^\s*-\s+\[[xX]\]", re.M)
_TICKED_ID = re.compile(r"^\s*-\s+\[[xX]\]\s+(\d+\.\d+)\b", re.M)
_OPEN_BOX = re.compile(r"^(\s*-\s+\[) (\]\s+)(\d+\.\d+)\b", re.M)
_ANSWERED = "closing round · answered"
_NONE = "none"  # an `## Open` with no question
_CLOSE = "close"  # an item's kind: a stage to merge
_READY = "ready"  # an item's kind: an EPIC not started yet
_CLAIM = "claim"  # a live reason: a session holds the worktree


class FailureError(Exception):
    """A tool the precheck depends on failed: exit 2 with one line."""


Failure = FailureError  # the name the raise sites and the tests use


def run(cmd, cwd=None) -> str:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"} if WINDOWS else None
    try:
        proc = subprocess.run(cmd, cwd=cwd, env=env, **_TEXT)
    except OSError as exc:
        raise Failure(f"{cmd[0]} cannot run: {exc}") from exc
    if proc.returncode:
        last = (proc.stderr.strip().splitlines() or ["failed"])[-1]
        raise Failure(f"{' '.join(cmd[:3])} failed ({proc.returncode}): {last}")
    return proc.stdout


def run_json(cmd, cwd=None):
    out = run(cmd, cwd)
    try:
        return json.loads(out)
    except ValueError as exc:
        raise Failure(f"{' '.join(cmd[:3])} printed no JSON") from exc


def base_is_red(repo: Path, base: str) -> bool:
    """D-4 step 1: a failed or timed-out run on the base head. A pending or absent run is not red."""
    run(["git", "fetch", "-q", "origin", base], repo)
    head = run(["git", "rev-parse", f"origin/{base}"], repo).strip()
    runs = run_json(["gh", "run", "list", "--commit", head, "--json", "conclusion"], repo)
    return any(r.get("conclusion") in ("failure", "timed_out") for r in runs)


def attempts_today(log: Path, repo: Path, today: str) -> list[str]:
    """D-4 step 2: the lines printed for this repo in the UTC day, oldest first."""
    try:
        lines = log.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    except OSError as exc:
        raise Failure(f"attempts log unreadable: {exc}") from exc
    return [
        ln.split(f" {repo} ", 1)[1] for ln in lines if ln.startswith(today) and f" {repo} " in ln
    ]


def cap_reached(printed: list[str], max_per_day: int) -> bool:
    """A blocked line starts no work, so it does not count."""
    return sum(not ln.endswith(" blocked") for ln in printed) >= max_per_day


def append_attempt(log: Path, repo: Path, line: str, max_per_day: int) -> bool:
    """Log the line, unless another start took the last place of the day since the cap was read."""
    log.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    counted = not line.endswith(" blocked")
    try:
        with open(log, "a", encoding="utf-8") as fh:
            if WINDOWS:  # waits up to 10 s, then OSError
                os.lseek(fh.fileno(), _LOCK_AT, os.SEEK_SET)
                msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
            else:
                fcntl.flock(fh, fcntl.LOCK_EX)
            free = not (counted and cap_reached(attempts_today(log, repo, stamp[:10]), max_per_day))
            if free:
                fh.write(f"{stamp} {repo} {line}\n")
            if WINDOWS:
                fh.flush()
                os.lseek(fh.fileno(), _LOCK_AT, os.SEEK_SET)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    except OSError as exc:
        raise Failure(f"attempts log unwritable: {exc}") from exc
    return free


def archive_tree(repo: Path, base: str, dest: Path) -> None:
    """The base's files, extracted into `dest`."""
    proc = subprocess.run(["git", "archive", f"origin/{base}"], cwd=repo, capture_output=True)
    if proc.returncode:
        raise Failure(f"git archive failed: {proc.stderr.decode(errors='replace').strip()[-120:]}")
    tmp = dest / "base.tar"
    tmp.write_bytes(proc.stdout)
    with tarfile.open(tmp) as tar:
        tar.extractall(dest, filter="data")
    tmp.unlink()


def vendors_roadmap(tree: Path) -> bool:
    """A base that carries its own `tools/roadmap` (skillery itself); any other uses the installed package."""
    return (tree / "tools" / "roadmap").is_dir()


def run_next(repo: Path, tree: Path, roadmap_cmd: str | None = None) -> dict:
    """D-4 step 5: `next --json` in the extracted base, with the repo's own interpreter when it has one.

    The roadmap command is `--roadmap-cmd`, else the base's `tools.roadmap`, else the installed
    `skillery_roadmap` package (S-7).
    """
    if roadmap_cmd:
        words = shlex.shlex(roadmap_cmd, posix=True, punctuation_chars=False)  # as shlex.split
        words.whitespace_split, words.commenters = True, ""
        if WINDOWS:
            words.escape = ""  # a backslash there is a path separator
        cmd = list(words)
    else:
        cmd = [
            roadmap_python(repo),
            "-m",
            "tools.roadmap" if vendors_roadmap(tree) else "skillery_roadmap",
        ]
    return run_json([*cmd, "next", "--json"], tree)


def roadmap_python(repo: Path) -> str:
    """The repo's own interpreter, else `python3`; on Windows, where `python3` may be the Store stub,
    the interpreter running the precheck."""
    venv = repo / ".venv" / ("Scripts/python.exe" if WINDOWS else "bin/python")
    if venv.is_file():
        return str(venv)
    return sys.executable if WINDOWS else "python3"


def open_questions(tree: Path) -> set[str]:
    """Ids whose note in `tree` has an `## Open` that is not `none`."""
    found = set()
    for note in (tree / "openspec" / "changes").glob("*/handover.md"):
        m = _OPEN.search(note.read_text(encoding="utf-8"))
        body = " ".join(m.group(1).split()).rstrip(".") if m else ""
        if body and body.lower() != _NONE:
            found.add(note.parent.name)
    return found


def held_stages(tree: Path, archived: set[str], known: set[str]) -> tuple[set[str], set[str]]:
    """Ids whose note in `tree` holds the next stage until a change that is not archived yet (#971), and
    those whose hold could never end, because a line names no change, an unknown one or the note's own."""
    sys.dont_write_bytecode = True  # as in load_derive
    spec = importlib.util.spec_from_file_location(
        "check_handover_script", Path(__file__).with_name("check-handover.py")
    )
    handover = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(handover)
    held, endless = set(), set()
    for note in (tree / "openspec" / "changes").glob("*/handover.md"):
        waits_for = {id_ for _, id_ in handover.holds(note.read_text(encoding="utf-8"))} - archived
        if waits_for:
            (held if waits_for <= known - {note.parent.name} else endless).add(note.parent.name)
    return held, endless


def worktree_reasons(repo: Path, claim_script: str) -> dict[str, set[str]]:
    """Ids of `feature/<id>` worktrees that are dirty or hold a live claim."""
    reasons: dict[str, set[str]] = {}
    path = None
    # `splitlines` would also cut a path at a form feed or U+2028, and read its worktree as pruned.
    for line in run(["git", "worktree", "list", "--porcelain"], repo).split("\n"):
        if line.startswith("worktree "):
            path = line[len("worktree ") :]
        elif (
            line.startswith("branch refs/heads/feature/") and path and os.path.isdir(path)
        ):  # a pruned one is gone
            id_ = line[len("branch refs/heads/feature/") :]
            if run(["git", "-C", path, "status", "--porcelain"]).strip():
                reasons.setdefault(id_, set()).add("dirty")
            claim = run_json([sys.executable, claim_script, "--worktree", path, "show", "--json"])
            if claim and claim_is_live(claim, claim_script, path):
                reasons.setdefault(id_, set()).add("claim")
    return reasons


def claim_is_live(
    claim: dict, claim_script: str | None = None, worktree: str | None = None
) -> bool:
    """Unreleased, and on this host its pid runs or, by the claim script, an agent is at work on it
    (a lead ends its turn while its workers run, #741); no pid or another host reads live.

    On Windows `os.kill(pid, 0)` would send Ctrl+C, so the claim script's own check decides."""
    if WINDOWS:
        return _windows_claim_is_live(claim, claim_script)
    if claim.get("host") != os.uname().nodename or not isinstance(claim.get("pid"), int):
        return True
    try:
        os.kill(claim["pid"], 0)
    except (ProcessLookupError, OverflowError):  # gone, or a number no pid can be
        wc = _load_claim_script(claim_script)
        # an older claim script has no such check: the pid alone decides
        return hasattr(wc, "agent_at_work") and wc.agent_at_work(wc.Claim(**claim), worktree)
    except OSError:
        return True
    return True


def _load_claim_script(claim_script: str | None):
    sys.dont_write_bytecode = True  # as in load_derive
    spec = importlib.util.spec_from_file_location("worktree_claim_script", claim_script)
    wc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wc)
    return wc


def _windows_claim_is_live(claim: dict, claim_script: str | None) -> bool:
    if claim.get("host") != socket.gethostname() or not isinstance(claim.get("pid"), int):
        return True
    try:
        wc = _load_claim_script(claim_script)
        return wc.claim_live(wc.Claim(**claim))
    except Exception as exc:  # an older claim script without the Windows check, or none
        raise Failure(f"the claim script cannot judge a claim on Windows: {exc}") from exc


def load_derive(tree: Path):
    """The roadmap code of the extracted base, never of the checkout, which may be behind.

    A base without `tools/roadmap` is served by the installed `skillery_roadmap` package (S-7).
    """
    sys.dont_write_bytecode = True  # the precheck writes nothing into the repository
    if vendors_roadmap(tree):
        sys.path.insert(0, str(tree))
        try:
            from tools.roadmap import derive
        except ImportError as exc:
            raise Failure(f"cannot import tools.roadmap from the base: {exc}") from exc
        return derive
    try:
        from skillery_roadmap import derive
    except ImportError as exc:
        raise Failure(
            f"no tools/roadmap in the base and skillery_roadmap is not installed: {exc}"
        ) from exc
    return derive


def pr_head_file(repo: Path, sha: str, path: str) -> str | None:
    entry = subprocess.run(["git", "ls-tree", sha, "--", path], cwd=repo, **_TEXT).stdout
    if not entry.startswith("100644 blob "):  # absent, a symlink or a directory
        return None
    proc = subprocess.run(["git", "show", f"{sha}:{path}"], cwd=repo, **_TEXT)
    return proc.stdout if proc.returncode == 0 else None


def branch_tasks(repo: Path, base: str, sha: str, fork: str, path: str) -> str | None:
    """The branch's tasks when only it changed them since the fork, else the base's with the branch's
    ticks added. A tick the base has had since the fork is the base's to keep or to revert."""
    ours, theirs = (pr_head_file(repo, ref, path) for ref in (f"origin/{base}", sha))
    if ours is None or theirs is None:
        return None
    since = run(
        ["git", "log", "--first-parent", "--format=%H", f"{fork}..origin/{base}", "--", path], repo
    ).split()
    if not since:
        return theirs
    had = {
        t
        for commit in [fork, *since]
        for t in _TICKED_ID.findall(pr_head_file(repo, commit, path) or "")
    }
    added = set(_TICKED_ID.findall(theirs)) - had
    return _OPEN_BOX.sub(lambda m: f"{m[1]}x{m[2]}{m[3]}" if m[3] in added else m[0], ours)


def branch_note(repo: Path, base: str, sha: str, fork: str, path: str) -> str | None:
    """The branch's hand-over, unless the base changed it last."""
    theirs = pr_head_file(repo, sha, path)
    if run(
        ["git", "log", "--first-parent", "--format=%H", f"{fork}..origin/{base}", "--", path], repo
    ).strip():
        ours_at, theirs_at = (
            int(run(["git", "log", "-1", "--format=%ct", ref, "--", path], repo).strip() or 0)
            for ref in (f"origin/{base}", sha)
        )
        return theirs if theirs_at > ours_at else None
    return theirs


def overlay_branches(
    repo: Path, base: str, tree: Path, ids: set[str]
) -> dict[str, dict[Path, str | None]]:
    """Put the progress of each pushed `feature/<id>`, its `tasks.md` and `handover.md`, into `tree` (#725).

    Gives, for each EPIC with a task ticked only on its branch, the base's text of the two files.
    """
    started = {}
    heads = [
        ln.split("\t")
        for ln in run(["git", "ls-remote", "origin", "refs/heads/feature/*"], repo).splitlines()
    ]
    folders = {i: tree / "openspec" / "changes" / i for i in ids}
    heads = [
        (sha, ref, id_)
        for sha, ref in heads
        if (id_ := ref[len("refs/heads/feature/") :]) in ids
        and (folders[id_] / "tasks.md").is_file()
    ]
    if heads:  # an empty refmap: no remote-tracking branch of the owner's checkout moves
        run(
            [
                "git",
                "fetch",
                "-q",
                "--refmap=",
                "--no-write-fetch-head",
                "origin",
                *(ref for _, ref, _ in heads),
            ],
            repo,
        )
    for sha, _, id_ in heads:
        try:
            fork = run(["git", "merge-base", f"origin/{base}", sha], repo).strip()
        except Failure:  # unrelated history: not this EPIC's work
            continue
        path = f"openspec/changes/{id_}"
        try:
            theirs = {
                folders[id_] / "tasks.md": branch_tasks(repo, base, sha, fork, f"{path}/tasks.md"),
                folders[id_] / "handover.md": branch_note(
                    repo, base, sha, fork, f"{path}/handover.md"
                ),
            }
        except UnicodeDecodeError:  # one unreadable branch does not stop the other EPICs
            continue
        ours = {
            file: file.read_text(encoding="utf-8") if file.is_file() else None for file in theirs
        }
        for file, text in theirs.items():
            if text is not None:
                file.write_text(text, encoding="utf-8")
        before, after = (
            _TICKED_ID.findall(side[folders[id_] / "tasks.md"] or "") for side in (ours, theirs)
        )
        if set(after) - set(before):
            started[id_] = ours
    return started


def mid_stage(tree: Path, started: dict, result: dict) -> list[dict]:
    """The first open task, from stage 1 on, of each EPIC in delivery on its branch that got no item."""
    got = {i["id"] for i in result.get("startable", [])}
    items = []
    for id_ in started:
        tasks = (tree / "openspec" / "changes" / id_ / "tasks.md").read_text(encoding="utf-8")
        stages = re.findall(
            r"^##\s+[1-9]\d*\..*?(?=^##\s|\Z)", tasks, re.M | re.S
        )  # never a `## Roadmap` line
        task = next((m[3] for stage in stages if (m := _OPEN_BOX.search(stage))), None)
        if task and id_ not in got and id_ in result.get("delivering", []):
            items.append(
                {"id": id_, "stage": int(task.split(".")[0]), "task": task, "kind": "next"}
            )
    return items


def next_with_branches(repo: Path, tree: Path, roadmap_cmd: str | None, started: dict) -> dict:
    """`next --json` over the overlaid tree. An EPIC started on its branch is delivering, its item a
    `next`: its first open task when the note, written at the end of a stage, names none. One with its
    close, or with no open task, has a stage to merge, so the base's item stands."""
    result = run_next(repo, tree, roadmap_cmd)
    unnamed = mid_stage(tree, started, result)
    going_on = {i["id"] for i in [*result.get("startable", []), *unnamed] if i["kind"] != _CLOSE}
    unmerged = [i for i in started if i not in going_on]
    for id_ in unmerged:
        for file, text in started[id_].items():
            file.unlink(missing_ok=True) if text is None else file.write_text(
                text, encoding="utf-8"
            )
    if unmerged:
        result = run_next(repo, tree, roadmap_cmd)
    for item in result.get("startable", []):
        if item["kind"] == _READY and item["id"] in started:
            item["kind"] = "next"
            result.setdefault("delivering", []).append(item["id"])
    result["startable"] = [*unnamed, *result.get("startable", [])]  # a started EPIC goes first
    return result


def eligible_plan(repo: Path, pr: dict, derive) -> str | None:
    """D-5: the id of a plan PR that passes every check on its fetched head, else None."""
    if pr.get("isDraft") or pr.get(
        "isCrossRepository"
    ):  # a fork's head would run its code on the lead's host
        return None
    head = pr.get("headRefName", "")
    if not head.startswith("feature/"):
        return None
    id_ = head[len("feature/") :]
    if id_ not in _CHANGE.findall(pr.get("body") or "") or not re.fullmatch(
        r"[a-z0-9][a-z0-9-]*", id_
    ):
        return None
    run(["git", "fetch", "-q", "origin", f"pull/{pr['number']}/head"], repo)
    sha = run(["git", "rev-parse", "FETCH_HEAD"], repo).strip()
    folder = f"openspec/changes/{id_}"
    design, tasks = (pr_head_file(repo, sha, f"{folder}/{n}") for n in ("design.md", "tasks.md"))
    gate = pr_head_file(repo, sha, f"{folder}/evidence/clarity-gate.md")
    decisions = pr_head_file(repo, sha, f"{folder}/evidence/decisions-log.md")
    if design is None or tasks is None or gate is None or decisions is None:
        return None
    if _TICKED.search(tasks):  # a plan PR plans only: a ticked task is a stage PR
        return None
    if not derive._gate_score(gate.splitlines()):
        return None
    if not any(_ANSWERED in ln for ln in decisions.splitlines()):
        return None
    listed = pr_head_file(repo, sha, derive.ROADMAP_FILE)
    if listed is None or not listed_outside_deferred(listed, id_, derive):
        return None
    return id_


def listed_outside_deferred(text: str, id_: str, derive) -> bool:
    import yaml

    try:
        doc = yaml.safe_load(text)
        if derive.validate(doc):  # an unknown group or a broken graph is no listing
            return False
        return any(
            e["id"] == id_ and derive.epic_group(init, e) != derive.DEFERRED_GROUP
            for init in doc["initiatives"]
            for e in init["epics"]
        )
    except (yaml.YAMLError, KeyError, TypeError):
        return False


def live_set(
    repo: Path, claim_script: str, prs: list[dict], asked: set[str], delivering: list[str]
) -> dict[str, set[str]]:
    """D-4 step 3: every live EPIC and why."""
    live = worktree_reasons(repo, claim_script)
    for pr in prs:
        for id_ in set(_CHANGE.findall(pr.get("body") or "")):
            live.setdefault(id_, set()).add("pr")
    for id_ in asked:
        live.setdefault(id_, set()).add("open")
    for id_ in delivering:
        live.setdefault(id_, set()).add("delivering")
    return live


def roadmap_ids(tree: Path, derive) -> set[str]:
    """The EPICs the base roadmap lists: only these hold the live cap, not a PR of an unlisted change."""
    import yaml

    try:
        doc = yaml.safe_load((tree / derive.ROADMAP_FILE).read_text(encoding="utf-8"))
        return {e["id"] for init in doc["initiatives"] for e in init["epics"]}
    except (OSError, yaml.YAMLError, KeyError, TypeError) as exc:
        raise Failure(f"base roadmap unreadable: {' '.join(str(exc).split())}") from exc


def _waits(why: set[str]) -> bool:
    """Live only for an `## Open` question or a `## Held until` (and its started tasks): no PR, claim or
    dirty worktree. Such an EPIC lets another move, so it does not count toward `--max-live`."""
    return bool(why & {"open", "held"}) and why <= {"open", "held", "delivering"}


def _needs_a_person(why: set[str]) -> bool:
    """An open question or uncommitted work, with no live session on it: no later run clears that (#708)."""
    return bool(why & {"open", "dirty"}) and _CLAIM not in why


def blocked_item(stuck: dict[str, set[str]], printed: list[str], peek: bool) -> str | None:
    """The first EPIC of `stuck` not yet printed as blocked today; a peek, run by the session that
    a printed line started, only repeats that line's EPIC, so nobody is told twice."""
    told = [
        ln.split(" ", 1)[0] for ln in (printed[-1:] if peek else printed) if ln.endswith(" blocked")
    ]
    id_ = next((i for i in stuck if (i in told) == peek), None)
    return f"{id_} blocked {','.join(sorted(stuck[id_]))} blocked" if id_ else None


def finish_first(repo: Path, base: str, items: list[dict]) -> list[dict]:
    """Started EPICs before `ready` ones, the EPIC whose hand-over was merged last first (P-0015, #747)."""
    names = run(
        [
            "git",
            "log",
            "-m",
            "--first-parent",
            "--name-only",
            "--format=",
            f"origin/{base}",
            "--",
            "openspec/changes/*/handover.md",
        ],
        repo,
    ).splitlines()
    newest = list(dict.fromkeys(Path(n).parent.name for n in names if n))
    rank = {id_: n for n, id_ in enumerate(newest)}
    return sorted(
        items, key=lambda i: (1, 0) if i["kind"] == _READY else (0, rank.get(i["id"], len(rank)))
    )


@dataclass(frozen=True)
class _Ask:
    """What `main` asks `choose`: the repository, its base and the limits of the run."""

    repo: Path
    claim_script: str
    base: str
    max_live: int
    roadmap_cmd: str | None
    only: str | None = None  # give this line or none


def _plan_line(
    repo: Path, prs: list[dict], derive, live: dict[str, set[str]], only: str | None
) -> str | None:
    """The line of the first eligible plan PR that nothing else holds, else None."""
    for pr in prs:  # plan PRs first; their own PR is no live reason, others are
        id_ = eligible_plan(repo, pr, derive)
        if id_ is None:
            continue
        others = [
            p
            for p in prs
            if p["number"] != pr["number"] and id_ in _CHANGE.findall(p.get("body") or "")
        ]
        if live.get(id_, set()) - {"pr"} or others:
            continue
        line = f"{id_} plan {pr['number']} plan"
        if only in (None, line):
            return line
    return None


def choose(ask: _Ask, blocked=None, stuck=None) -> str | None:
    """The item line to start, else None; `blocked` (a list) gets `<id> live: <reasons>` per EPIC held
    back, and `stuck` (a dict) the reasons of each one that only a person can free."""
    repo, base, max_live = ask.repo, ask.base, ask.max_live
    prs = run_json(
        [
            "gh",
            "pr",
            "list",
            "--state",
            "open",
            "--limit",
            "200",
            "--json",
            "number,body,headRefName,isDraft,isCrossRepository",
        ],
        repo,
    )
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp)
        archive_tree(repo, base, tree)
        derive = load_derive(tree)
        listed = roadmap_ids(tree, derive)
        started = overlay_branches(repo, base, tree, listed)
        asked = open_questions(tree)  # before a finished build gets the base's note back
        found = derive.changes(tree)
        held, endless = held_stages(tree, set(found.archived), listed | set(found.open))
        asked |= endless  # only a person can correct the line
        result = next_with_branches(repo, tree, ask.roadmap_cmd, started)
        live = live_set(repo, ask.claim_script, prs, asked, result.get("delivering", []))
        for id_ in held:
            live.setdefault(id_, set()).add("held")
        holding = {i: w for i, w in live.items() if i in listed and not _waits(w)}
        line = _plan_line(repo, prs, derive, live, ask.only)
        if line is not None:
            return line
        for item in finish_first(repo, base, result.get("startable", [])):
            why = live.get(item["id"], set())
            if why and not (item["kind"] in ("next", "close") and why == {"delivering"}):
                if blocked is not None:
                    blocked.append(f"{item['id']} live: {', '.join(sorted(why))}")
                continue
            if item["kind"] == _READY and len(holding) >= max_live:
                if blocked is not None:
                    held_by = ", ".join(
                        f"{i} ({', '.join(sorted(w))})" for i, w in sorted(holding.items())
                    )
                    blocked.append(f"{item['id']} held: live cap {max_live} full: {held_by}")
                continue
            line = f"{item['id']} {item['stage']} {item['task']} {item['kind']}"
            if ask.only in (None, line):
                return line
    if (
        stuck is not None
    ):  # a delivering EPIC whose Next names no task has no item, and stalls the same
        ids = [i["id"] for i in result.get("startable", [])] + result.get("delivering", [])
        stuck.update({i: live[i] for i in ids if _needs_a_person(live.get(i, set()))})
    return None


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="What the roadmap lead may start now.")
    p.add_argument("--repo", required=True, type=Path)
    p.add_argument("--claim-script", required=True)
    p.add_argument("--base", default="develop")
    p.add_argument("--max-per-day", type=int, default=3)
    p.add_argument("--max-live", type=int, default=2)
    p.add_argument("--peek", action="store_true")
    p.add_argument("--attempts-log", type=Path)
    p.add_argument(
        "--roadmap-cmd",
        help="the roadmap command, run in the extracted base with `next --json` "
        "appended (default: the base's tools.roadmap, else the installed skillery_roadmap)",
    )
    args = p.parse_args(argv)
    if args.base.startswith("-"):  # git would read it as its own option, and may run a command
        p.error("--base must be a branch name, not an option")
    state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state")
    log = args.attempts_log or state / "skillery-lead" / "attempts"
    repo = args.repo.resolve()
    try:
        if base_is_red(repo, args.base):
            print("base head is red")
            return 1
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        printed = attempts_today(log, repo, today)
        blocked: list[str] = []
        stuck: dict[str, set[str]] = {}
        capped = cap_reached(printed, args.max_per_day)
        # at the cap a peek gives the last line only: its session was counted when that was printed
        only = "".join(printed[-1:]) if args.peek and capped else None
        ask = _Ask(repo, args.claim_script, args.base, args.max_live, args.roadmap_cmd, only)
        line = choose(ask, blocked, stuck)
        if line is None:
            for entry in blocked:  # stderr tells a stall from nothing to do
                print(entry, file=sys.stderr)
            line = blocked_item(stuck, printed, args.peek)
        elif capped and not args.peek:
            return 1
        if line is None:
            return 1
        # an attempt counts toward the cap before anything is printed
        if not args.peek and not append_attempt(log, repo, line, args.max_per_day):
            return 1
        print(line)
        return 0
    except Failure as exc:
        print(f"lead-precheck: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # unreadable input of any kind is a failed tool, never a traceback
        print(
            f"lead-precheck: unexpected {type(exc).__name__}: {' '.join(str(exc).split())[:120]}",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    sys.exit(main())
