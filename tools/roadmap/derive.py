#!/usr/bin/env python3
"""Roadmap spine: read openspec/roadmap.yaml, check it, derive each EPIC's position.

The yaml holds the order and the grouping only (INV-1). Positions come from the changes under
openspec/changes/ (design.md D-2 to D-4 of the roadmap-spine change). Deterministic: reads the
working tree only, no git, clock or network (INV-6).
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TypedDict

import yaml

from . import page
from . import view as model

SCHEMA_FILE = "roadmap-schema.yaml"
_SCHEMA_HOMES = (
    Path(__file__).with_name("schemas"),  # installed: the wheel carries openspec/schemas/ here
    Path(__file__).resolve().parents[2] / "openspec" / "schemas",  # this repo: the one source
)
SCHEMA_PATH = next(
    (h / SCHEMA_FILE for h in _SCHEMA_HOMES if (h / SCHEMA_FILE).is_file()),
    _SCHEMA_HOMES[1] / SCHEMA_FILE,
)
DEFAULT_BASE = "../../"  # from docs/development/ to the repo root: where the committed pages sit
ROADMAP_FILE = "openspec/roadmap.yaml"
DEFERRED_GROUP = "deferred-epics"  # an EPIC in this group reads `deferred`, not `delivering`
DELIVERING = "delivering"  # the Position.kind of an EPIC being built


class RoadmapError(Exception):
    """The roadmap file cannot be read."""


class _ListedEpic(TypedDict):
    id: str
    starts_after: list[str]


class Epic(_ListedEpic, total=False):
    """One EPIC of the roadmap file."""

    group: str
    summary: str
    appetite: str


class _ListedInitiative(TypedDict):
    id: str
    title: str
    epics: list[Epic]


class Initiative(_ListedInitiative, total=False):
    """One initiative of the roadmap file."""

    group: str
    branch: str
    notes: list[str]


class Group(TypedDict):
    """One priority group of the roadmap file."""

    id: str
    title: str
    kind: str


class _ListedIssue(TypedDict):
    id: str
    title: str
    group: str


class Issue(_ListedIssue, total=False):
    """One ticket of the roadmap file."""

    initiative: str
    number: int


class _ListedDoc(TypedDict):
    schema: str
    groups: list[Group]
    initiatives: list[Initiative]


class Doc(_ListedDoc, total=False):
    """The parsed roadmap file, as `roadmap-schema.yaml` describes it."""

    repository: str
    issues: list[Issue]


def load(repo: Path) -> Doc:
    """The parsed `openspec/roadmap.yaml` of `repo`."""
    path = Path(repo) / ROADMAP_FILE
    try:
        doc: Doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        return doc
    except (OSError, yaml.YAMLError) as exc:
        raise RoadmapError(
            f"{ROADMAP_FILE}: cannot read — fix: restore a valid yaml file ({exc})"
        ) from exc


def _epics(doc: Doc) -> list[Epic]:
    return [e for init in doc["initiatives"] for e in init["epics"]]


def epic_group(initiative: Initiative, epic: Epic) -> str | None:
    """The group of an EPIC: its own `group`, else its initiative's."""
    return epic.get("group") or initiative.get("group")


def _group_kinds(doc: Doc) -> tuple[list[str], dict[str, str]]:
    """An error per group id met again, and the kind of each group id (the first one met)."""
    errors: list[str] = []
    kinds: dict[str, str] = {}
    for group in doc["groups"]:
        if group["id"] in kinds:
            errors.append(
                f"{ROADMAP_FILE}: duplicate group id {group['id']} — fix: keep one group per id"
            )
        kinds.setdefault(group["id"], group["kind"])
    return errors, kinds


def _group_errors(doc: Doc) -> list[str]:
    """Every EPIC resolves to a group of kind epics, every issue to one of kind issues; group ids are unique."""
    errors, kinds = _group_kinds(doc)

    def check(what: str, name: str, group: str | None, kind: str) -> None:
        if group is None:
            errors.append(
                f"{ROADMAP_FILE}: {what} {name} has no group — fix: set `group` on it or on its initiative"
            )
        elif group not in kinds:
            errors.append(
                f"{ROADMAP_FILE}: {what} {name} is in unknown group {group} — fix: add the group or name another"
            )
        elif kinds[group] != kind:
            errors.append(
                f"{ROADMAP_FILE}: {what} {name} is in group {group} (kind {kinds[group]}) — fix: a group of kind {kind} holds it"
            )

    for init in doc["initiatives"]:
        for epic in init["epics"]:
            check("EPIC", epic["id"], epic_group(init, epic), "epics")
    initiatives = {i["id"] for i in doc["initiatives"]}
    for issue in doc.get("issues", []):
        check("issue", issue["id"], issue["group"], "issues")
        named = issue.get("initiative")
        if named is not None and named not in initiatives:
            errors.append(
                f"{ROADMAP_FILE}: issue {issue['id']} is in unknown initiative {named} "
                "— fix: add the initiative or name another"
            )
    return errors


def _graph_errors(doc: Doc) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    # one id namespace: initiatives, EPICs and issues
    for entry in [*doc["initiatives"], *_epics(doc), *doc.get("issues", [])]:
        if entry["id"] in seen:
            errors.append(
                f"{ROADMAP_FILE}: duplicate id {entry['id']} — fix: keep one entry per id"
            )
        seen.add(entry["id"])
    errors.extend(_group_errors(doc))
    epic_ids = {e["id"] for e in _epics(doc)}
    deps: dict[str, list[str]] = {}
    for epic in _epics(doc):
        deps.setdefault(epic["id"], epic["starts_after"])
        for dep in epic["starts_after"]:
            if dep not in epic_ids:
                errors.append(
                    f"{ROADMAP_FILE}: {epic['id']} starts after unknown id {dep} — fix: add {dep} or remove the edge"
                )
    errors.extend(_cycle_errors(deps))
    return errors


def _cycle_errors(deps: dict[str, list[str]]) -> list[str]:
    errors: list[str] = []
    done: set[str] = set()

    def visit(node: str, path: list[str]) -> None:
        if node in path:
            errors.append(
                f"{ROADMAP_FILE}: cycle {' → '.join([*path[path.index(node) :], node])} — fix: remove one starts_after edge"
            )
            return
        if node in done or node not in deps:
            return
        for dep in deps[node]:
            visit(dep, [*path, node])
        done.add(node)

    for node in deps:
        visit(node, [])
    return errors


def validate(doc: Doc) -> list[str]:
    """Schema errors; when the schema holds, also duplicate, unknown dependency and cycle errors."""
    errors = schema_errors(doc)
    return errors if errors else _graph_errors(doc)


def waves(doc: Doc) -> dict[str, int]:
    """Wave of each EPIC id: 1 + the deepest wave of its `starts_after`, none gives 1 (global).

    `doc` must have passed `validate`: on a cycle this never ends.
    """
    deps = {e["id"]: e["starts_after"] for e in _epics(doc)}
    memo: dict[str, int] = {}

    def wave(node: str) -> int:
        if node not in memo:
            memo[node] = 1 + max((wave(d) for d in deps.get(node, [])), default=0)
        return memo[node]

    return {node: wave(node) for node in deps}


SIZES = ("VERY LARGE", "TINY", "SMALL", "MEDIUM", "LARGE", "HUGE")  # VERY LARGE tried before LARGE

_ARCHIVE_DIR = "archive"
_DATE = r"\d{4}-\d{2}-\d{2}"
_NUMBERED = re.compile(r"^##\s+(\d+)\.")
_ANY_H2 = re.compile(r"^##\s")
_TASK = re.compile(r"^\s*-\s+\[([ xX])\]")
_TRAILING_PARENS = re.compile(
    r"\s*\((?:[^()]|\([^()]*\))*\)\s*$"
)  # one level of nesting: `([DEC-1](a.md#b))`
_DECISION_REF = re.compile(r"\bD(?:EC)?-\d")
_RUN = re.compile(rf"run\s+(\d+),\s*({_DATE})")
_SCORE = re.compile(r"(\d+(?:\.\d+)?)/10|\b(unscored)\b")  # `unscored`: the one pass of a TINY PLAN
_VERDICT = re.compile(r"\b(pass|fail)\b")
_PASS = "pass"
_DECISION_PREFIX = "DEC-"
_UNCHECKED = " "
_DELIVERED = "delivered"
_DONE, _BUILD, _READY = "done", "build", "ready"  # the chip states that are counted


@dataclass(frozen=True)
class Changes:
    """The change folders of a repo: open ones and archived ones, by id."""

    open: dict[str, Path] = field(default_factory=dict)
    archived: dict[str, tuple[str, Path]] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    base: str = DEFAULT_BASE  # prefix of every link into the repo, from the page to the repo root


@dataclass(frozen=True)
class Position:
    label: str
    note: str | None = None
    kind: str = ""  # DELIVERING only when the EPIC is being built; set for that one position, the others keep their label


def changes(repo: Path) -> Changes:
    """D-2: open = `changes/<id>/proposal.md`; archived = `changes/archive/<date>-<id>/`."""
    base = Path(repo) / "openspec" / "changes"
    opened: dict[str, Path] = {}
    archived: dict[str, tuple[str, Path]] = {}
    errors: list[str] = []
    if base.is_dir():
        for folder in sorted(base.iterdir()):
            if (
                folder.is_dir()
                and folder.name != _ARCHIVE_DIR
                and (folder / "proposal.md").is_file()
            ):
                opened[folder.name] = folder
    arch = base / _ARCHIVE_DIR
    if arch.is_dir():
        for folder in sorted(arch.iterdir()):
            m = re.fullmatch(rf"({_DATE})-(.+)", folder.name)
            if folder.is_dir() and m:
                if m.group(2) in archived:
                    errors.append(
                        f"openspec/changes/{_ARCHIVE_DIR}: {m.group(2)} is archived twice "
                        f"({archived[m.group(2)][1].name} and {folder.name}) — fix: rename or remove one of the two folders"
                    )
                archived[m.group(2)] = (m.group(1), folder)
    for id_ in sorted(opened.keys() & archived.keys()):
        errors.append(
            f"openspec/changes: {id_} is both open ({opened[id_].name}) and archived "
            f"({_ARCHIVE_DIR}/{archived[id_][1].name}) — fix: remove one of the two folders"
        )
    return Changes(opened, archived, errors)


def listing_errors(doc: Doc, found: Changes) -> list[str]:
    """INV-4: every open change has an entry (an entry without a folder is a candidate)."""
    listed = {e["id"] for e in _epics(doc)}
    return [
        f"openspec/changes/{id_}: open change not listed in {ROADMAP_FILE} — fix: add an entry for {id_}"
        for id_ in sorted(found.open)
        if id_ not in listed
    ]


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def _sections(tasks: list[str]) -> list[tuple[int, str, list[bool]]]:
    """Per numbered `## <n>.` section: its number, its heading text and the checked flag of each task line.

    Other sections never count.
    """
    sections: list[tuple[int, str, list[bool]]] = []
    current: list[bool] | None = None
    for line in tasks:
        if m := _NUMBERED.match(line):
            current = []
            sections.append((int(m.group(1)), line, current))
        elif _ANY_H2.match(line):
            current = None
        elif current is not None and (m := _TASK.match(line)):
            current.append(m.group(1) != _UNCHECKED)
    return sections


def _stage_checks(tasks: list[str]) -> list[list[bool]]:
    """Per numbered `## <n>.` section, the checked flag of each task line."""
    return [flags for _, _, flags in _sections(tasks)]


@dataclass(frozen=True)
class Stage:
    """One numbered section of a change's tasks.md: a stage and how many of its tasks are ticked."""

    number: int
    title: str
    done: int
    total: int

    @property
    def complete(self) -> bool:
        """Every task ticked; a stage with no task counts as complete, as `position` counts it."""
        return self.done == self.total


def _stage_title(heading: str) -> str:
    """The heading without its number, its `Stage n:` prefix and its last `(DEC-…)` reference.

    A heading that is nothing but a reference is called `Stage n`.
    """
    number = _NUMBERED.match(heading)
    text = re.sub(r"^##\s+\d+\.\s*(?:Stage\s+\d+\s*[:.\-–—]\s*)?", "", heading)
    tail = _TRAILING_PARENS.search(text)
    if tail and _DECISION_REF.search(tail.group()):
        text = text[: tail.start()]
    return text.strip() or f"Stage {number.group(1) if number else '?'}"


def _folder(id_: str, found: Changes) -> Path | None:
    """The folder of an open or archived change; none for a candidate."""
    return found.open.get(id_) or (found.archived[id_][1] if id_ in found.archived else None)


def stages(repo: Path, id_: str, found: Changes) -> list[Stage]:
    """The stages of an open or archived change, in file order; none without a tasks.md."""
    folder = _folder(id_, found)
    if folder is None:
        return []
    return [
        Stage(number, _stage_title(heading), sum(flags), len(flags))
        for number, heading, flags in _sections(_lines(folder / "tasks.md"))
    ]


def _gate_score(log: list[str]) -> str | None:
    """The score of the last run line when its verdict is pass, or fail with DEC gaps accepted at or after it."""
    runs = [(i, run) for i, line in enumerate(log) if (run := _RUN.search(line))]
    if not runs:
        return None
    last, run = runs[-1]
    line = log[last]
    score = _SCORE.search(line, run.end())
    verdict = _VERDICT.search(line, score.end()) if score else None
    if not score or not verdict:
        return None
    if verdict.group(1) == _PASS or _accepted_dec_gap(log[last:]):
        return score.group(1) or score.group(2)
    return ""  # read, but not gated


def _accepted_dec_gap(log: list[str]) -> bool:
    for i, line in enumerate(log):
        if line.lstrip("- ").startswith("Accepted gaps:"):
            paragraph = [line]
            for nxt in log[i + 1 :]:
                if not nxt.strip():
                    break
                paragraph.append(nxt)
            return _DECISION_PREFIX in " ".join(paragraph)
    return False


def position(
    repo: Path, id_: str, found: Changes, *, deferred: bool = False, after: Sequence[str] = ()
) -> Position:
    """D-3, first match wins. With a checked task, `deferred` and an unarchived `after` predecessor
    qualify `delivering`; deferred wins over waiting. A gated EPIC without a hand-over note has merged
    no stage: its checked tasks were done at planning, and it stays `gated` (#748)."""
    if id_ in found.archived:
        return Position(f"archived {found.archived[id_][0]}")
    folder = found.open.get(id_)
    if folder is None:
        return Position("candidate")
    sections = _stage_checks(_lines(folder / "tasks.md"))
    flat = [c for s in sections for c in s]
    if flat and all(flat):
        return Position(_DELIVERED)
    gate_file = folder / "evidence" / "clarity-gate.md"
    log = _lines(gate_file)
    score = _gate_score(log) if log else None
    if any(flat) and not (score and not (folder / "handover.md").is_file()):
        first_open = next(n for n, s in enumerate(sections, 1) if not all(s))
        stage = f"stage {first_open} of {len(sections)}"
        if deferred:
            return Position(f"deferred, {stage}")
        waiting = [d for d in after if d not in found.archived]
        if waiting:
            return Position(f"waiting for {', '.join(waiting)}, {stage}")
        return Position(f"delivering {stage}", kind=DELIVERING)
    if score:
        return Position(f"gated {score}")
    if (folder / "design.md").is_file() and (folder / "tasks.md").is_file():
        return Position(
            "planned", "gate log unread" if gate_file.is_file() and score is None else None
        )
    proposal = "\n".join(_lines(folder / "proposal.md"))
    if re.search(r"^## No-gos\b", proposal, re.M):
        return Position("shaped")
    return Position("sliced")


def _positions(repo: Path, doc: Doc, found: Changes) -> dict[str, Position]:
    """The position of every EPIC, knowing its group (deferred) and its predecessors (waiting)."""
    return {
        e["id"]: position(
            repo,
            e["id"],
            found,
            deferred=epic_group(init, e) == DEFERRED_GROUP,
            after=e["starts_after"],
        )
        for init in doc["initiatives"]
        for e in init["epics"]
    }


def _sized(text: str, marks: str = "") -> str | None:
    """The size word `text` starts with, after any of `marks`; the longest name first."""
    return next((s for s in SIZES if re.match(rf"{marks}{s}\b", text)), None)


def _stated_size(proposal: str) -> str | None:
    """D-11: under `## Appetite`, HTML comments aside, the size word that starts the text, else the one the
    first bold text starts with."""
    section = re.search(r"^## Appetite\b(.*?)(?=^## |\Z)", proposal, re.M | re.S)
    if not section:
        return None
    heading, _, body = re.sub(r"<!--.*?-->", "", section.group(1), flags=re.S).partition("\n")
    bold = re.search(r"\*\*(.+?)\*\*", f"{heading}\n{body}", re.S)
    return _sized(body.lstrip(), r"[*`]*") or (_sized(bold.group(1)) if bold else None)


def appetite(repo: Path, epic: Epic, found: Changes) -> tuple[str | None, list[str]]:
    """D-4: the size the proposal's `## Appetite` states, else the yaml's, else none."""
    id_ = epic["id"]
    folder = _folder(id_, found)
    size = _stated_size("\n".join(_lines(folder / "proposal.md"))) if folder is not None else None
    yaml_size = epic.get("appetite")
    if size and yaml_size:
        return size, [
            f"{ROADMAP_FILE}: {id_} appetite is typed in the proposal and in the yaml — fix: remove it from the yaml"
        ]
    return size or yaml_size, []


def epic_title(epic: Epic, found: Changes) -> str:
    """D-10: the proposal's `# EPIC:` title, open or archived; else the yaml `summary`; else empty."""
    folder = _folder(epic["id"], found)
    for line in _lines(folder / "proposal.md") if folder else []:
        if line.startswith("# EPIC:") and (title := line.removeprefix("# EPIC:").strip()):
            return title
    return epic.get("summary", "")


def starts_after_line(proposal: str) -> list[str] | None:
    """D-5: ids of the proposal's `**Starts after:**` paragraph (blockquote `> ` stripped); None without one."""
    lines = [re.sub(r"^\s*>\s?", "", line) for line in proposal.splitlines()]
    for i, line in enumerate(lines):
        start = line.find("**Starts after:**")
        if start < 0:
            continue
        paragraph = [line[start + len("**Starts after:**") :]]
        for nxt in lines[i + 1 :]:
            if not nxt.strip():
                break
            paragraph.append(nxt)
        return re.findall(r"`([^`]+)`\s+archived\b", " ".join(paragraph))
    return None


def starts_after_errors(repo: Path, doc: Doc, found: Changes) -> list[str]:
    """INV-5: each proposal's `Starts after:` ids equal the entry's `starts_after`; no line, unchecked."""
    errors: list[str] = []
    for epic in _epics(doc):
        id_ = epic["id"]
        folder = _folder(id_, found)
        if folder is None:
            continue
        copied = starts_after_line("\n".join(_lines(folder / "proposal.md")))
        if copied is not None and set(copied) != set(epic["starts_after"]):
            errors.append(
                f"openspec/changes/{id_}/proposal.md: Starts after {sorted(set(copied))} but "
                f"{ROADMAP_FILE} says {sorted(set(epic['starts_after']))} — fix: align the yaml or the line"
            )
    return errors


HTML_PAGE = "docs/development/roadmap.html"


def _chips(
    stage_list: list[Stage], pos: Position, *, archived: bool, ready: bool
) -> list[model.Chip]:
    """One chip per stage; an EPIC without stages is one chip of its position.

    A stage is done when every task is ticked (or the EPIC is archived). The first open stage is being
    built once delivery has started, ready when the EPIC is gated and everything it waits for is
    finished; every other stage waits.
    """
    if not stage_list:
        return [model.Chip(_DONE if archived else "wait", "", pos.label)]
    chips: list[model.Chip] = []
    open_seen = False
    for stage in stage_list:
        detail = (
            "" if archived else f"{stage.done}/{stage.total} tasks"
        )  # an archived change is done, ticked or not
        if archived or stage.complete:
            state = _DONE
        elif open_seen:
            state = "wait"
        else:
            open_seen = True
            state = _BUILD if pos.kind == DELIVERING else _READY if ready else "wait"
        chips.append(model.Chip(state, f"s{stage.number}", stage.title, detail))
    return chips


def _href(id_: str, found: Changes) -> str | None:
    """A link relative to the page; a candidate has no folder and no link."""
    if id_ in found.archived:
        return f"{found.base}openspec/changes/{_ARCHIVE_DIR}/{found.archived[id_][1].name}/"
    return f"{found.base}openspec/changes/{id_}/proposal.md" if id_ in found.open else None


_STATE_LIMIT = 200
_DONE_HEADING = re.compile(r"^##\s+Done\s*$")


def handover_state(folder: Path | None) -> str:
    """The first paragraph of the hand-over's `## Done`, on one line and cut at a word; empty without one."""
    paragraph, inside = [], False
    for line in _lines(folder / "handover.md") if folder else []:
        if _DONE_HEADING.match(line):
            inside = True
        elif inside and line.startswith("#"):
            break
        elif inside and line.strip():
            paragraph.append(line.strip())
        elif inside and paragraph:
            break
    text = " ".join(paragraph)
    if len(text) <= _STATE_LIMIT:
        return text
    return text[:_STATE_LIMIT].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"


def _log(doc: Doc, found: Changes) -> list[model.Entry]:
    """The archive as a log: the date is the folder's, so nothing is typed (INV-1)."""
    titles = {e["id"]: epic_title(e, found) for e in _epics(doc)}
    entries = [
        model.Entry(
            date,
            id_,
            titles.get(id_, ""),
            f"{found.base}openspec/changes/{_ARCHIVE_DIR}/{folder.name}/",
        )
        for id_, (date, folder) in found.archived.items()
    ]
    return sorted(
        sorted(entries, key=lambda e: e.id), key=lambda e: e.date, reverse=True
    )  # newest first, ties A to Z


def _issue_row(issue: Issue, repository: str | None) -> model.IssueRow:
    """An issue links to GitHub only when the file names the repository and the issue's number."""
    number = issue.get("number")
    href = f"https://github.com/{repository}/issues/{number}" if repository and number else None
    return model.IssueRow(issue["id"], issue["title"], number, href)


def _branch(id_: str, found: Changes, repository: str | None) -> tuple[str | None, str | None]:
    """The EPIC's branch and the link to its pull requests; neither once archived, no link without a repository."""
    if id_ in found.archived:
        return None, None
    href = (
        f"https://github.com/{repository}/pulls?q=is%3Apr+head%3Afeature%2F{id_}"
        if repository
        else None
    )
    return f"feature/{id_}", href


@dataclass(frozen=True)
class _Rows:
    """What every EPIC row of one view is built from."""

    repo: Path
    found: Changes
    finished: set[str]
    repository: str | None


def _epic_row(rows: _Rows, epic: Epic, wave: int, pos: Position) -> model.EpicRow:
    """One EPIC of the view: its position, its appetite, its branch and one chip per stage."""
    repo, found, finished, repository = rows.repo, rows.found, rows.finished, rows.repository
    id_ = epic["id"]
    branch, branch_href = _branch(id_, found, repository)
    listed = stages(repo, id_, found)
    ready = pos.label.startswith("gated") and set(epic["starts_after"]) <= finished
    chips = _chips(listed, pos, archived=id_ in found.archived, ready=ready)
    return model.EpicRow(
        id=id_,
        summary=epic_title(epic, found),
        wave=wave,
        appetite=appetite(repo, epic, found)[0],
        position=pos.label,
        note=pos.note,
        href=_href(id_, found),
        after=list(epic["starts_after"]),
        chips=chips,
        stages_done=sum(c.state == _DONE for c in chips) if listed else 0,
        stages_total=len(listed),
        implemented=id_ in found.archived,
        state=handover_state(_folder(id_, found)),
        branch=branch,
        branch_href=branch_href,
    )


def _groups(
    doc: Doc, rows: list[tuple[str | None, model.EpicRow]], issues: list[Issue]
) -> list[model.Group]:
    """Every group of the file, in file order, with the EPIC rows and issues of one section.

    An implemented EPIC is left out: its section lists it apart. Empty groups stay; the page hides them.
    """
    return [
        model.Group(
            g["id"],
            g["title"],
            g["kind"],
            [r for gid, r in rows if gid == g["id"] and not r.implemented],
            [_issue_row(i, doc.get("repository")) for i in issues if i["group"] == g["id"]],
        )
        for g in doc["groups"]
    ]


def view(repo: Path, doc: Doc, found: Changes | None = None) -> model.View:
    """The derived view of the roadmap: what the HTML page shows, from the file and the change folders."""
    found = found or changes(repo)
    wave = waves(doc)
    pos = _positions(repo, doc, found)
    finished = {i for i, p in pos.items() if i in found.archived or p.label == _DELIVERED}
    issues = doc.get("issues", [])
    context = _Rows(repo, found, finished, doc.get("repository"))
    sections: list[model.Section] = []
    every: list[model.EpicRow] = []
    for init in doc["initiatives"]:
        rows = [  # (group id, row), in file order
            (epic_group(init, e), _epic_row(context, e, wave[e["id"]], pos[e["id"]]))
            for e in init["epics"]
        ]
        every += [r for _, r in rows]
        mine = [i for i in issues if i.get("initiative") == init["id"]]
        sections.append(
            model.Section(
                model.Initiative(
                    init["id"], init["title"], init.get("notes", []), init.get("branch")
                ),
                _groups(doc, rows, mine),
                [r for _, r in rows if r.implemented],
            )
        )
    loose = [i for i in issues if i.get("initiative") is None]
    if loose:
        sections.append(model.Section(None, _groups(doc, [], loose), []))
    counted = [c for r in every if r.stages_total for c in r.chips]
    return model.View(
        sections=sections,
        waves=max(wave.values(), default=1),
        stages_done=sum(c.state == _DONE for c in counted),
        stages_total=len(counted),
        stages_building=sum(c.state == _BUILD for c in counted),
        stages_ready=sum(c.state == _READY for c in counted),
        epics_archived=sum(r.implemented for r in every),
        log=_log(doc, found),
        name=str(doc.get("repository") or "").rsplit("/", 1)[-1],
    )


def render_html(repo: Path, doc: Doc, found: Changes | None = None) -> str:
    """The HTML roadmap page, a pure function of the file and the change folders (INV-6)."""
    return page.render_html(view(repo, doc, found))


def _source_errors(repo: Path) -> tuple[Doc | None, list[str]]:
    """The document and every error of the source: file, schema, graph, changes, appetite, copy."""
    try:
        doc = load(repo)
    except RoadmapError as exc:
        return None, [str(exc)]
    errors = validate(doc)
    if errors:
        return doc, errors
    found = changes(repo)
    errors = [*found.errors, *listing_errors(doc, found)]
    for epic in _epics(doc):
        errors += appetite(repo, epic, found)[1]
        if not epic_title(epic, found):
            errors.append(
                f"{ROADMAP_FILE}: {epic['id']} has no `# EPIC:` title and no summary — fix: add a `summary`"
            )
    errors += starts_after_errors(repo, doc, found)
    return doc, errors


def drift_errors(repo: Path) -> list[str]:
    """D-7: `<file>: <message> — fix: <fix>` per problem; a stale page comes last."""
    repo = Path(repo)
    doc, errors = _source_errors(repo)
    if errors or doc is None:
        return errors
    current = _read(repo / HTML_PAGE)
    if current == _page(repo, doc):
        return []
    return [f"{HTML_PAGE}{' (missing)' if current is None else ''}: stale — fix: run make roadmap"]


def _page(repo: Path, doc: Doc, base: str = DEFAULT_BASE) -> str:
    """The expected text of the page. `base` prefixes every link into the repo; the default fits the committed page."""
    return render_html(repo, doc, replace(changes(repo), base=base))


def _read(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.is_file() else None


def main(repo: Path | None = None, out: Path | None = None, base: str = DEFAULT_BASE) -> int:
    """Write the page; on any source error print it, exit 1 and write nothing. Never writes the source.

    `out` is the file to write; without it the page goes to its place in the repo.
    """
    repo = Path(repo) if repo else Path.cwd()
    doc, errors = _source_errors(repo)
    if errors or doc is None:
        print("\n".join(errors))
        return 1
    target = Path(out) if out else repo / HTML_PAGE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(_page(repo, doc, base), encoding="utf-8")
    print(f"wrote {out or HTML_PAGE}")
    return 0


def schema_errors(doc: object) -> list[str]:
    """Errors of `doc` against roadmap-schema.yaml, one per violation, sorted by path."""
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        return [
            f"{ROADMAP_FILE}: jsonschema is not installed — fix: pip install -r requirements-dev.txt"
        ]
    schema = yaml.safe_load(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = []
    for err in sorted(validator.iter_errors(doc), key=lambda e: [str(p) for p in e.absolute_path]):
        path = "/".join(str(p) for p in err.absolute_path) or "(root)"
        errors.append(f"{ROADMAP_FILE}: {path}: {err.message} — fix: match {SCHEMA_FILE}")
    return errors
