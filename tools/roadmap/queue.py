"""The queue of startable items: what the lead may start now (`roadmap-lead` D-3, INV-1).

Pure over the roadmap document and the change folders; it writes nothing. It reuses the positions of
`derive` and keeps its own set of archived ids: a delivered EPIC does not unlock a dependent.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from . import derive

READY, NEXT, CLOSE = "ready", "next", "close"
_TASK_ID = re.compile(r"\b(\d+)\.(\d+)\b")
_UNCHECKED = re.compile(r"^\s*-\s+\[ \]\s+(\d+\.\d+)\b", re.M)
_NEXT_SECTION = re.compile(r"^## Next\s*$(.*?)(?=^## |\Z)", re.M | re.S)


@dataclass(frozen=True)
class Item:
    id: str
    stage: int | str  # a number, or `close`
    task: str  # `n.m`, or `-` for a close item
    kind: str

    def line(self) -> str:
        return f"{self.id} {self.stage} {self.task} {self.kind}"


@dataclass(frozen=True)
class Queue:
    items: list[Item] = field(default_factory=list)
    delivering: list[str] = field(default_factory=list)  # every EPIC being built, startable or not


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _next_section(folder: Path) -> str:
    m = _NEXT_SECTION.search(_read(folder / "handover.md"))
    return m.group(1) if m else ""


def _ready_task(tasks: str) -> str | None:
    """The first unchecked task of stage 1."""
    m = re.search(r"^## 1\..*?(?=^## |\Z)", tasks, re.M | re.S)
    found = _UNCHECKED.search(m.group(0)) if m else None
    return found.group(1) if found else None


def _next_task(folder: Path) -> str | None:
    """The first task id the note's `## Next` names that `tasks.md` shows unchecked."""
    unchecked = set(_UNCHECKED.findall(_read(folder / "tasks.md")))
    for m in _TASK_ID.finditer(_next_section(folder)):
        if m.group(0) in unchecked:
            return m.group(0)
    return None


def _first_task_without_note(folder: Path) -> str | None:
    """A gated EPIC with a task ticked at planning (a spike) and no hand-over yet: its first unchecked task."""
    if (folder / "handover.md").is_file():
        return None
    if not derive._gate_score(_read(folder / "evidence" / "clarity-gate.md").splitlines()):
        return None
    stages = re.findall(r"^##\s+\d+\..*?(?=^##\s|\Z)", _read(folder / "tasks.md"), re.M | re.S)
    found = next((m for s in stages if (m := _UNCHECKED.search(s))), None)  # never a `## Roadmap` line
    return found.group(1) if found else None


def startable(repo: Path, doc, found: derive.Changes) -> Queue:
    """The items to start, started EPICs first, then in group and yaml order, and the EPICs being built."""
    positions = derive._positions(repo, doc, found)
    archived = set(found.archived)
    order = {g["id"]: n for n, g in enumerate(doc["groups"])}
    rows = [
        (order.get(group, len(order)), group, e)
        for init in doc["initiatives"]
        for e in init["epics"]
        for group in [derive.epic_group(init, e)]
    ]
    rows.sort(key=lambda r: r[0])  # stable: yaml order within a group
    items, delivering = [], []
    for _, group, epic in rows:
        id_, pos = epic["id"], positions[epic["id"]]
        folder = found.open.get(id_)
        if pos.kind == derive.DELIVERING:
            delivering.append(id_)
            task = _next_task(folder) or _first_task_without_note(folder)
            if task:
                items.append(Item(id_, int(task.split(".")[0]), task, NEXT))
        elif pos.label == "delivered" and folder:  # every step after the build, whatever the note's Next says (#750)
            items.append(Item(id_, "close", "-", CLOSE))
        elif pos.label.startswith("gated") and group != derive.DEFERRED_GROUP and set(epic["starts_after"]) <= archived:
            task = _ready_task(_read(folder / "tasks.md"))
            if task:
                items.append(Item(id_, 1, task, READY))
    items.sort(key=lambda i: i.kind == READY)  # stable: a started EPIC is finished first (#747)
    return Queue(items, delivering)
