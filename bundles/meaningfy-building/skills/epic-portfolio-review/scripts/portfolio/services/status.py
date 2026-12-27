"""Checks of a change's status text against its own files: PF-1 (header behind the facts)."""

import re

from portfolio.models import Flag, Skip, Unavailable

_DATE = r"\d{4}-\d{2}-\d{2}"
_WAITING = re.compile(r"not\s+(yet\s+)?gated|gate\s+(run\s+\d+\s+)?waits?", re.IGNORECASE)
_RUN = re.compile(rf"run\s+\d+,\s*{_DATE}")
_SCORE = re.compile(r"\d+(?:\.\d+)?/10|\bunscored\b")  # `unscored`: the one pass of a TINY PLAN
_VERDICT = re.compile(r"\b(pass|fail)\b")
_PASS = "pass"  # the verdict of a passed gate run


def _passed(text):
    """The last run line of a gate log says pass (as `derive._gate_score`)."""
    run = _RUN.search(text)
    score = _SCORE.search(text, run.end()) if run else None
    verdict = _VERDICT.search(text, score.end()) if score else None
    return bool(verdict and verdict.group(1) == _PASS)


def _phrase_line(header):
    """The first waiting phrase of the header and the line it starts on, or None."""
    text = "\n".join(line.text for line in header)
    match = _WAITING.search(text)
    if not match:
        return None
    start = 0
    for line in header:
        end = start + len(line.text) + 1
        if match.start() < end:
            return match.group(), line
        start = end
    return None


def pf1(spine, history, roadmap):
    """The header says the gate waits while the last run line of the gate log is a pass (D-3)."""
    flags = []
    for change in spine.changes():
        run = spine.last_run_line(change)
        found = _phrase_line(spine.header(change)) if run and _passed(run.text) else None
        if found:
            phrase, line = found
            flags.append(
                Flag(
                    "PF-1",
                    change,
                    f"{line.where}; {run.where}",
                    f"header says “{' '.join(phrase.split())}”; gate log: {run.text}",
                )
            )
    return flags


_TASK_TOKEN = re.compile(
    r"(?<![\d.])(\d+\.\d+[a-z]?)(?!\w|\.\d)"
)  # 3.0a is its own task, 4.2.1 is no task


def pf6(spine, history, roadmap):
    """A folder under `changes/` without a `proposal.md` (D-7)."""
    return [
        Flag("PF-6", name, f"openspec/changes/{name}/", "folder has no proposal.md")
        for name in spine.folders_without_proposal()
    ]


def pf8(spine, history, roadmap):
    """The hand-over's `## Next` names a task that is already ticked (D-7)."""
    flags = []
    for change in spine.changes():
        ticks = spine.ticks(change)
        for line in spine.handover_next(change):
            for task in dict.fromkeys(_TASK_TOKEN.findall(line.text)):
                if ticks.get(task):
                    flags.append(
                        Flag("PF-8", change, line.where, f"hand-over Next names ticked task {task}")
                    )
    return flags


def _last_task_line(spine, change, task):
    pattern = re.compile(rf"^\s*-\s+\[[xX]\]\s*{re.escape(task)}\b")
    found = [
        line
        for line in spine.scope_text(change)
        if line.path.endswith("/tasks.md") and pattern.match(line.text)
    ]
    return found[-1].where if found else f"openspec/changes/{change}/tasks.md"


def pf2(spine, history, roadmap):
    """Work landed in an open folder: every task ticked, or no task ticked and a trace commit touched code (D-5)."""
    flags, commit_half = [], True
    for change in spine.changes():
        ticks = spine.ticks(change)
        if ticks and all(ticks.values()):
            flags.append(
                Flag(
                    "PF-2",
                    change,
                    _last_task_line(spine, change, list(ticks)[-1]),
                    f"all {len(ticks)} tasks ticked; the change is still open",
                )
            )
        elif commit_half and not any(ticks.values()):
            try:
                flags += [
                    Flag(
                        "PF-2",
                        change,
                        f"{c.hash} {c.path}",
                        f"no task ticked; commit {c.hash} (Refs) touched {c.path}",
                    )
                    for c in history.trace_commits(change)
                ]
            except Unavailable as gone:  # the tasks half still ran
                commit_half = False
                flags.append(Skip("PF-2", f"commit half: {gone.reason}"))
    return flags
