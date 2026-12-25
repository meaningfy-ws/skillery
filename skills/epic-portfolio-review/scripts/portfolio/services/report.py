"""Builds the report: one row per open change, then the flags and skips of the checks (D-2, D-8)."""

import re

from portfolio.models import Change, Flag, Report, Skip, Unavailable
from portfolio.services import references, status, tickets

# each check: (spine, history, roadmap) -> list of Flag and Skip; Unavailable skips the whole check
CHECKS = (
    ("PF-1", status.pf1),
    ("PF-2", status.pf2),
    ("PF-3", references.pf3),
    ("PF-4", references.pf4),
    ("PF-5", tickets.pf5),
    ("PF-6", status.pf6),
    ("PF-7", references.pf7),
    ("PF-8", status.pf8),
)


def _collapse(lines):
    return re.sub(r"\s+", " ", " ".join(line.text for line in lines)).strip()


def _or(default, call, *args):
    """A column whose adapter is unavailable stays empty; the checks that need it list the skip."""
    try:
        return call(*args) or default
    except Unavailable:
        return default


def _row(change, spine, history, roadmap, skips):
    ticks = spine.ticks(change)
    run = spine.last_run_line(change)
    try:
        position = roadmap.position(change)
    except Unavailable as gone:
        position = ""
        skips.add(Skip("position", gone.reason))
    return Change(
        id=change,
        shaped=_or("", history.shaped, change),
        last_touch=_or("", history.last_touch, change),
        ticked=sum(ticks.values()),
        tasks=len(ticks),
        last_run=run.text if run else "",
        recommended=len(spine.recommendation_lines(change)),
        position=position,
        header=_collapse(spine.header(change)),
    )


def build_report(spine, history, roadmap):
    skips = set()
    changes = tuple(sorted(_row(c, spine, history, roadmap, skips) for c in spine.changes()))
    found = []
    for check, run in CHECKS:
        try:
            found += run(spine, history, roadmap)
        except Unavailable as gone:
            skips.add(Skip(check, gone.reason))
    skips |= {i for i in found if isinstance(i, Skip)}
    return Report(
        changes=changes,
        flags=tuple(i for i in found if isinstance(i, Flag)),
        skips=tuple(sorted(skips)),
        trace_lines=_or((0, 0), history.trace_count),
    )
