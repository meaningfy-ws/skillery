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
_DELIVERED = "delivered"  # the position of an EPIC whose every task is ticked
_TASK_ID = re.compile(r"\b(\d+)\.(\d+)\b")
_UNCHECKED = re.compile(r"^\s*-\s+\[ \]\s+(\d+\.\d+)\b", re.M)
_OPEN_TASK = re.compile(r"^\s*-\s+\[ \]\s+(.*)$", re.M)
_NEXT_SECTION = re.compile(r"^## Next\s*$(.*?)(?=^## |\Z)", re.M | re.S)
# A `## Next` that starts with a step after the build, a list or bold mark aside: "The EPIC close: ...".
_CLOSE_STEP = re.compile(
    r"[\s>*_-]*(?:\d+\.\s+)?[*_]*(?:on )?(?:the )?(?:epic )?"
    r"(?:accept|acceptance|(?:merge the )?archive|close(?:-?out)?(?! the (?!epic|change))|docs (?:stage|owed)|spec sync"
    r"|owner accepted|accepted(?= \d|[.,:]))\b(?! stage)",
    re.I,
)
_CLOSE_STAGE = re.compile(
    r"##\s+\d+\.\s+(?:stage \d+\W+)?(?:the )?(?:close|acceptance)\s*(?:$|\()", re.I | re.M
)
_CLOSE_WORK = re.compile(
    r"\b(?:accept|acceptance|archive|close|close-?out|docs stage|spec sync)\b", re.I
)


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
    """The first unchecked task from stage 1 on: a whole stage may be done at planning (a spike).

    Never a `## 0.` precondition nor a `## Roadmap` line."""
    stages = re.findall(r"^##\s+[1-9]\d*\..*?(?=^##\s|\Z)", tasks, re.M | re.S)
    found = next((m for s in stages if (m := _UNCHECKED.search(s))), None)
    return found.group(1) if found else None


def _next_task(folder: Path) -> str | None:
    """The first task id the note's `## Next` names that `tasks.md` shows unchecked."""
    unchecked = set(_UNCHECKED.findall(_read(folder / "tasks.md")))
    for m in _TASK_ID.finditer(_next_section(folder)):
        if m.group(0) in unchecked:
            return m.group(0)
    return None


def _awaits_close(folder: Path) -> bool:
    """Built, with a box left open for the close: the note's Next starts with a step after the build,
    and no stage waits to be built: untouched, not headed as the close, with an open box that names no
    such step (#765)."""
    if not _CLOSE_STEP.match(_next_section(folder)):
        return False
    stages = re.findall(r"^##\s+\d+\..*?(?=^##\s|\Z)", _read(folder / "tasks.md"), re.M | re.S)
    return all(
        re.search(r"^\s*-\s+\[[xX]\]", stage, re.M)
        or _CLOSE_STAGE.match(stage)
        or all(map(_CLOSE_WORK.search, _OPEN_TASK.findall(stage)))
        for stage in stages
    )


def startable(repo: Path, doc: derive.Doc, found: derive.Changes) -> Queue:
    """The items to start, started EPICs first, then in group and yaml order, and the EPICs being built."""
    positions = derive._positions(repo, doc, found)
    archived = set(found.archived)
    order: dict[str | None, int] = {g["id"]: n for n, g in enumerate(doc["groups"])}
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
        if pos.kind == derive.DELIVERING and folder is not None:
            delivering.append(id_)
            if task := _next_task(folder):
                items.append(Item(id_, int(task.split(".")[0]), task, NEXT))
            elif _awaits_close(folder):
                items.append(Item(id_, "close", "-", CLOSE))
        elif (
            pos.label == _DELIVERED and folder
        ):  # every step after the build, whatever the note's Next says (#750)
            items.append(Item(id_, "close", "-", CLOSE))
        elif (
            pos.label.startswith("gated")
            and folder is not None
            and group != derive.DEFERRED_GROUP
            and set(epic["starts_after"]) <= archived
        ):
            task = _ready_task(_read(folder / "tasks.md"))
            if task:
                items.append(Item(id_, int(task.split(".")[0]), task, READY))
    items.sort(key=lambda i: i.kind == READY)  # stable: a started EPIC is finished first (#747)
    return Queue(items, delivering)
