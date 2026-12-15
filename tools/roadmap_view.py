"""The derived view of the roadmap: plain data, no logic that reads files or renders.

`tools/roadmap.py` builds it from openspec/roadmap.yaml and the change folders; a presenter such as
`tools/roadmap_page.py` renders it. Neither depends on the other: both depend on this module.
"""
from __future__ import annotations

from dataclasses import dataclass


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

    @property
    def epics(self) -> list[EpicRow]:
        return [e for block in self.initiatives for e in block.epics]

    @property
    def epics_total(self) -> int:
        return len(self.epics)
