"""Checks of a change's status text against its own files: PF-1 (header behind the facts)."""
import re

from portfolio.models import Flag

_DATE = r"\d{4}-\d{2}-\d{2}"
_WAITING = re.compile(r"not\s+(yet\s+)?gated|gate\s+(run\s+\d+\s+)?waits?", re.IGNORECASE)
_RUN = re.compile(rf"run\s+\d+,\s*{_DATE}")
_SCORE = re.compile(r"\d+(?:\.\d+)?/10")
_VERDICT = re.compile(r"\b(pass|fail)\b")


def _passed(text):
    """The last run line of a gate log says pass (as `derive._gate_score`)."""
    run = _RUN.search(text)
    score = _SCORE.search(text, run.end()) if run else None
    verdict = _VERDICT.search(text, score.end()) if score else None
    return bool(verdict and verdict.group(1) == "pass")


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
            flags.append(Flag("PF-1", change, f"{line.where}; {run.where}",
                              f"header says “{' '.join(phrase.split())}”; gate log: {run.text}"))
    return flags
