"""The derived view of the roadmap: plain data, no logic that reads files or renders.

`tools/roadmap/derive.py` builds it from openspec/roadmap.yaml and the change folders; a presenter such as
`tools/roadmap/page.py` renders it. Neither depends on the other: both depend on this module.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Chip:
    """One stage (or the placeholder of an EPIC without stages) in one of four states:
    `done`, `build`, `ready` or `wait`."""

    state: str
    label: str  # "s2"; empty for a placeholder
    title: str
    detail: str = ""


@dataclass(frozen=True)
class EpicRow:
    id: str
    summary: str
    wave: int
    appetite: str | None
    position: str
    href: str | None  # relative to the page; a candidate has none
    after: list[str]
    chips: list[Chip]
    stages_done: int
    stages_total: int
    past: bool  # archived: the page can hide it
    state: str = ""  # what the change's hand-over says was done; empty without one


@dataclass(frozen=True)
class Entry:
    """One archived change, dated by its folder name."""

    date: str
    id: str
    summary: str  # from the roadmap file; empty when the roadmap no longer lists it
    href: str  # relative to the page


@dataclass(frozen=True)
class Block:
    """One initiative of the roadmap file."""

    id: str
    title: str
    notes: list[str]
    branch: str | None
    epics: list[EpicRow]


@dataclass(frozen=True)
class View:
    initiatives: list[Block]
    waves: int
    stages_done: int
    stages_total: int
    stages_building: int
    stages_ready: int
    epics_archived: int
    log: list[Entry] = field(default_factory=list)  # newest first

    @property
    def epics(self) -> list[EpicRow]:
        return [e for block in self.initiatives for e in block.epics]

    @property
    def epics_total(self) -> int:
        return len(self.epics)
