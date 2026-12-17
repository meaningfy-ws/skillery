"""Builds the report: one row per open change, then the flags and skips of the checks (D-2)."""
import re

from portfolio.models import Change, Flag, Report, Skip
from portfolio.services import references, status, tickets

CHECKS = (status.pf1, status.pf2, references.pf3, references.pf4, tickets.pf5, status.pf6, references.pf7, status.pf8)  # each: (spine, history, roadmap) -> list of Flag and Skip


def _collapse(lines):
    return re.sub(r"\s+", " ", " ".join(line.text for line in lines)).strip()


def _row(change, spine, history, roadmap):
    ticks = spine.ticks(change)
    run = spine.last_run_line(change)
    return Change(
        id=change,
        shaped=history.shaped(change) or "",
        last_touch=history.last_touch(change) or "",
        ticked=sum(ticks.values()),
        tasks=len(ticks),
        last_run=run.text if run else "",
        recommended=len(spine.recommendation_lines(change)),
        position=roadmap.position(change) if roadmap else "",
        header=_collapse(spine.header(change)),
    )


def build_report(spine, history, roadmap):
    changes = tuple(sorted(_row(c, spine, history, roadmap) for c in spine.changes()))
    found = [item for check in CHECKS for item in check(spine, history, roadmap)]
    return Report(changes=changes, flags=tuple(i for i in found if isinstance(i, Flag)),
                  skips=tuple(i for i in found if isinstance(i, Skip)), trace_lines=history.trace_count())
