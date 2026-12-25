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
    implemented: bool  # archived: its section lists it in the implemented group, not in its own
    state: str = ""  # what the change's hand-over says was done; empty without one
    branch: str | None = None  # `feature/<id>`; none once archived
    branch_href: str | None = (
        None  # the branch's pull requests on GitHub, when the file names the repository
    )
    note: str | None = None  # a remark on the position, for the row only, not for the diagrams


@dataclass(frozen=True)
class Entry:
    """One archived change, dated by its folder name."""

    date: str
    id: str
    summary: str  # the proposal's title, else the yaml summary; empty when the roadmap no longer lists it
    href: str  # relative to the page


@dataclass(frozen=True)
class IssueRow:
    """A ticket of the roadmap file; it has no change folder, so no position."""

    id: str
    title: str
    number: int | None
    href: str | None  # the GitHub issue, when the file names the repository and the number


@dataclass(frozen=True)
class Group:
    """One priority group, in file order. A group of kind `epics` holds EPIC rows (not the implemented
    ones), a group of kind `issues` holds issue rows."""

    id: str
    title: str
    kind: str
    epics: list[EpicRow]
    issues: list[IssueRow]


@dataclass(frozen=True)
class Initiative:
    """One initiative of the roadmap file: what it says about its EPICs."""

    id: str
    title: str
    notes: list[str]
    branch: str | None


@dataclass(frozen=True)
class Section:
    """One initiative with its priority groups (every group of the file, in file order, some empty) and
    its implemented EPICs. A section with no initiative holds the issues that name none."""

    initiative: Initiative | None
    groups: list[Group]
    implemented: list[EpicRow]


@dataclass(frozen=True)
class View:
    sections: list[Section]
    waves: int
    stages_done: int
    stages_total: int
    stages_building: int
    stages_ready: int
    epics_archived: int
    log: list[Entry] = field(default_factory=list)  # newest first
    name: str = (
        ""  # the repository's name (the part of `repository:` after the slash); empty without one
    )

    @property
    def epics(self) -> list[EpicRow]:
        return [e for s in self.sections for g in s.groups for e in g.epics] + [
            e for s in self.sections for e in s.implemented
        ]

    @property
    def epics_total(self) -> int:
        return len(self.epics)
