"""The Mermaid texts of the roadmap page: pure functions of the view."""

from __future__ import annotations

from datetime import date, timedelta
from functools import cache

from .view import EpicRow, View

# Gantt units per appetite (DEC-8); no appetite gives 1
UNITS = {"TINY": 1, "SMALL": 2, "MEDIUM": 3, "LARGE": 5, "VERY LARGE": 8, "HUGE": 13}
_DEFERRED_GROUP = (
    "deferred-epics"  # as derive.DEFERRED_GROUP; derive is not imported, it sits above the page
)
_DAY_ONE = date(
    2001, 1, 1
)  # a Monday: Mermaid's Gantt knows calendar input only; one unit is one day
_DAILY_TICKS_UP_TO = 28  # units; a longer chart ticks weekly
_DELIVERED = "delivered"  # the position of an EPIC whose every task is ticked
_BUILD = "build"  # the state of the chip of a stage being built


def _lanes(view: View) -> list[tuple[str, list[EpicRow]]]:
    """The title and EPICs of each section that has an initiative and at least one EPIC: the groups' in
    order, then the implemented ones."""
    lanes = [
        (s.initiative.title, [e for g in s.groups for e in g.epics] + s.implemented)
        for s in view.sections
        if s.initiative
    ]
    return [(title, epics) for title, epics in lanes if epics]


def dependency_graph(view: View) -> str:
    """One subgraph per lane, one node per EPIC and one edge per `after` id."""
    lanes = _lanes(view)
    epics = [e for _, rows in lanes for e in rows]
    node = {e.id: f"n{i}" for i, e in enumerate(epics)}
    out = ["flowchart LR"]
    for s, (title, rows) in enumerate(lanes):
        out.append(f'  subgraph g{s}["{title.replace(chr(34), chr(39))}"]')
        out += [f'    {node[e.id]}["{e.id}<br/>{e.position}"]' for e in rows]
        out.append("  end")
    out += [f"  {node[d]} --> {node[e.id]}" for e in epics for d in e.after]
    return "\n".join(out)


def bar_length(row: EpicRow) -> int:
    """The units of the appetite plus one per stage, done or not."""
    return UNITS.get(row.appetite or "", 1) + row.stages_total


def _tag(row: EpicRow) -> str:
    if row.implemented:
        return "done, "
    if row.position == _DELIVERED or any(c.state == _BUILD for c in row.chips):
        return "active, "
    return ""


def epic_gantt(view: View) -> str:
    """One section per lane and one bar per EPIC, which starts where the last EPIC it waits for ends."""
    lanes = _lanes(view)
    rows = {e.id: e for _, epics in lanes for e in epics}
    deferred = {
        e.id for s in view.sections for g in s.groups if g.id == _DEFERRED_GROUP for e in g.epics
    }

    @cache
    def start(id_: str) -> int:
        return max((start(d) + bar_length(rows[d]) for d in rows[id_].after), default=0)

    longest = max((start(i) + bar_length(row) for i, row in rows.items()), default=0)
    daily = longest <= _DAILY_TICKS_UP_TO
    ticks = ["  tickInterval 1day"] if daily else ["  tickInterval 1week", "  weekday monday"]
    out = ["gantt", "  dateFormat YYYY-MM-DD", "  axisFormat %-j", *ticks, "  todayMarker off"]
    number = {id_: i for i, id_ in enumerate(rows)}
    for title, epics in lanes:
        out.append(f"  section {title}")
        for e in epics:
            mark = (
                ", deferred" if e.id in deferred and not e.position.startswith("deferred") else ""
            )
            day = _DAY_ONE + timedelta(days=start(e.id))
            out.append(
                f"  {e.id} · {e.position}{mark} :{_tag(e)}t{number[e.id]}, {day}, {bar_length(e)}d"
            )
    return "\n".join(out)
