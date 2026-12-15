#!/usr/bin/env python3
"""Roadmap spine: read openspec/roadmap.yaml, check it, derive each EPIC's position.

The yaml holds the order and the grouping only (INV-1). Positions come from the changes under
openspec/changes/ (design.md D-2 to D-4 of the roadmap-spine change). Deterministic: reads the
working tree only, no git, clock or network (INV-6).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "skills" / "spec-stewardship" / "assets" / "roadmap.schema.yaml"
ROADMAP_FILE = "openspec/roadmap.yaml"


class RoadmapError(Exception):
    """The roadmap file cannot be read."""


def load(repo: Path):
    """The parsed `openspec/roadmap.yaml` of `repo`."""
    path = Path(repo) / ROADMAP_FILE
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise RoadmapError(f"{ROADMAP_FILE}: cannot read — fix: restore a valid yaml file ({exc})") from exc


def _epics(doc):
    return [e for init in doc["initiatives"] for e in init["epics"]]


def _graph_errors(doc) -> list[str]:
    errors, seen = [], set()
    # one id namespace: initiatives and EPICs
    for entry in [*doc["initiatives"], *_epics(doc)]:
        if entry["id"] in seen:
            errors.append(f"{ROADMAP_FILE}: duplicate id {entry['id']} — fix: keep one entry per id")
        seen.add(entry["id"])
    epic_ids = {e["id"] for e in _epics(doc)}
    deps = {}
    for epic in _epics(doc):
        deps.setdefault(epic["id"], epic["starts_after"])
        for dep in epic["starts_after"]:
            if dep not in epic_ids:
                errors.append(f"{ROADMAP_FILE}: {epic['id']} starts after unknown id {dep} — fix: add {dep} or remove the edge")
    errors.extend(_cycle_errors(deps))
    return errors


def _cycle_errors(deps: dict[str, list[str]]) -> list[str]:
    errors, done = [], set()

    def visit(node, path):
        if node in path:
            errors.append(f"{ROADMAP_FILE}: cycle {' -> '.join([*path[path.index(node):], node])} — fix: remove one starts_after edge")
            return
        if node in done or node not in deps:
            return
        for dep in deps[node]:
            visit(dep, [*path, node])
        done.add(node)

    for node in deps:
        visit(node, [])
    return errors


def validate(doc) -> list[str]:
    """Schema errors; when the schema holds, also duplicate, unknown dependency and cycle errors."""
    errors = schema_errors(doc)
    return errors if errors else _graph_errors(doc)


def waves(doc) -> dict[str, int]:
    """Wave of each EPIC id: 1 + the deepest wave of its `starts_after`, none gives 1 (global)."""
    deps = {e["id"]: e["starts_after"] for e in _epics(doc)}
    memo: dict[str, int] = {}

    def wave(node):
        if node not in memo:
            memo[node] = 1 + max((wave(d) for d in deps.get(node, [])), default=0)
        return memo[node]

    return {node: wave(node) for node in deps}


SIZES = ("VERY LARGE", "TINY", "SMALL", "MEDIUM", "LARGE", "HUGE")  # VERY LARGE tried before LARGE
# display scale of the bars, not an estimate (DEC-5)
_UNITS = {"TINY": 1, "SMALL": 2, "MEDIUM": 3, "LARGE": 5, "VERY LARGE": 8, "HUGE": 13}

_ARCHIVE_DIR = "archive"
_DATE = r"\d{4}-\d{2}-\d{2}"
_NUMBERED = re.compile(r"^##\s+(\d+)\.")
_ANY_H2 = re.compile(r"^##\s")
_TASK = re.compile(r"^\s*-\s+\[([ xX])\]")
_RUN = re.compile(rf"run\s+(\d+),\s*({_DATE})")
_SCORE = re.compile(r"(\d+(?:\.\d+)?)/10")
_VERDICT = re.compile(r"\b(pass|fail)\b")


@dataclass(frozen=True)
class Changes:
    """The change folders of a repo: open ones and archived ones, by id."""

    open: dict[str, Path] = field(default_factory=dict)
    archived: dict[str, tuple[str, Path]] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Position:
    label: str
    note: str | None = None


def units(size: str | None) -> int:
    """Display units of a bar; no appetite gives 1."""
    return _UNITS.get(size, 1)


def changes(repo: Path) -> Changes:
    """D-2: open = `changes/<id>/proposal.md`; archived = `changes/archive/<date>-<id>/`."""
    base = Path(repo) / "openspec" / "changes"
    opened, archived, errors = {}, {}, []
    if base.is_dir():
        for folder in sorted(base.iterdir()):
            if folder.is_dir() and folder.name != _ARCHIVE_DIR and (folder / "proposal.md").is_file():
                opened[folder.name] = folder
    arch = base / _ARCHIVE_DIR
    if arch.is_dir():
        for folder in sorted(arch.iterdir()):
            m = re.fullmatch(rf"({_DATE})-(.+)", folder.name)
            if folder.is_dir() and m:
                archived[m.group(2)] = (m.group(1), folder)
    for id_ in sorted(opened.keys() & archived.keys()):
        errors.append(
            f"openspec/changes: {id_} is both open ({opened[id_].name}) and archived "
            f"({_ARCHIVE_DIR}/{archived[id_][1].name}) — fix: remove one of the two folders"
        )
    return Changes(opened, archived, errors)


def listing_errors(doc, found: Changes) -> list[str]:
    """INV-4: every open change has an entry (an entry without a folder is a candidate)."""
    listed = {e["id"] for e in _epics(doc)}
    return [
        f"openspec/changes/{id_}: open change not listed in {ROADMAP_FILE} — fix: add an entry for {id_}"
        for id_ in sorted(found.open)
        if id_ not in listed
    ]


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def _stage_checks(tasks: list[str]) -> list[list[bool]]:
    """Per numbered `## <n>.` section, the checked flag of each task line; other sections never count."""
    sections: list[list[bool]] = []
    current = None
    for line in tasks:
        if _NUMBERED.match(line):
            current = []
            sections.append(current)
        elif _ANY_H2.match(line):
            current = None
        elif current is not None and (m := _TASK.match(line)):
            current.append(m.group(1) != " ")
    return sections


def _gate_score(log: list[str]) -> str | None:
    """The score of the last run line when its verdict is pass, or fail with DEC gaps accepted at or after it."""
    runs = [i for i, line in enumerate(log) if _RUN.search(line)]
    if not runs:
        return None
    line = log[runs[-1]]
    score = _SCORE.search(line, _RUN.search(line).end())
    verdict = _VERDICT.search(line, score.end()) if score else None
    if not verdict:
        return None
    if verdict.group(1) == "pass" or _accepted_dec_gap(log[runs[-1] :]):
        return score.group(1)
    return ""  # read, but not gated


def _accepted_dec_gap(log: list[str]) -> bool:
    for i, line in enumerate(log):
        if line.lstrip("- ").startswith("Accepted gaps:"):
            paragraph = [line]
            for nxt in log[i + 1 :]:
                if not nxt.strip():
                    break
                paragraph.append(nxt)
            return "DEC-" in " ".join(paragraph)
    return False


def position(repo: Path, id_: str, found: Changes) -> Position:
    """D-3, first match wins."""
    if id_ in found.archived:
        return Position(f"archived {found.archived[id_][0]}")
    folder = found.open.get(id_)
    if folder is None:
        return Position("candidate")
    sections = _stage_checks(_lines(folder / "tasks.md"))
    flat = [c for s in sections for c in s]
    if flat and all(flat):
        return Position("delivered")
    if any(flat):
        first_open = next(n for n, s in enumerate(sections, 1) if not all(s))
        return Position(f"delivering stage {first_open} of {len(sections)}")
    gate_file = folder / "evidence" / "clarity-gate.md"
    log = _lines(gate_file)
    score = _gate_score(log) if log else None
    if score:
        return Position(f"gated {score}")
    if (folder / "design.md").is_file() and (folder / "tasks.md").is_file():
        return Position("planned", "gate log unread" if gate_file.is_file() and score is None else None)
    proposal = "\n".join(_lines(folder / "proposal.md"))
    if re.search(r"^## No-gos\b", proposal, re.M):
        return Position("shaped")
    return Position("sliced")


def appetite(repo: Path, epic: dict, found: Changes) -> tuple[str | None, list[str]]:
    """D-4: the size the proposal's `## Appetite` bold text starts with, else the yaml's, else none."""
    id_ = epic["id"]
    folder = found.open.get(id_) or (found.archived[id_][1] if id_ in found.archived else None)
    size = None
    if folder is not None:
        text = "\n".join(_lines(folder / "proposal.md"))
        section = re.search(r"^## Appetite\b(.*?)(?=^## |\Z)", text, re.M | re.S)
        bold = re.search(r"\*\*(.+?)\*\*", section.group(1), re.S) if section else None
        if bold:
            size = next((s for s in SIZES if re.match(rf"{s}\b", bold.group(1))), None)
    yaml_size = epic.get("appetite")
    if size and yaml_size:
        return size, [
            f"{ROADMAP_FILE}: {id_} appetite is typed in the proposal and in the yaml — fix: remove it from the yaml"
        ]
    return size or yaml_size, []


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


def starts_after_errors(repo: Path, doc, found: Changes) -> list[str]:
    """INV-5: each proposal's `Starts after:` ids equal the entry's `starts_after`; no line, unchecked."""
    errors = []
    for epic in _epics(doc):
        id_ = epic["id"]
        folder = found.open.get(id_) or (found.archived[id_][1] if id_ in found.archived else None)
        if folder is None:
            continue
        copied = starts_after_line("\n".join(_lines(folder / "proposal.md")))
        if copied is not None and set(copied) != set(epic["starts_after"]):
            errors.append(
                f"openspec/changes/{id_}/proposal.md: Starts after {sorted(set(copied))} but "
                f"{ROADMAP_FILE} says {sorted(set(epic['starts_after']))} — fix: align the yaml or the line"
            )
    return errors


PAGE = "docs/development/roadmap.md"


def _cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _ids(ids: list[str]) -> str:
    return ", ".join(f"`{i}`" for i in ids) or "none"


def _epic_link(id_: str, found: Changes) -> str:
    """EPIC cell, a link relative to the page where a folder exists; a candidate is plain text."""
    if id_ in found.archived:
        date, folder = found.archived[id_]
        return f"[`{id_}`](../../openspec/changes/{_ARCHIVE_DIR}/{folder.name}/)"
    if id_ in found.open:
        return f"[`{id_}`](../../openspec/changes/{id_}/proposal.md)"
    return f"`{id_}`"


def render(repo: Path, doc, found: Changes | None = None) -> str:
    """D-6: the roadmap page, a pure function of the file and the change folders (INV-6)."""
    found = found or changes(repo)
    epics = _epics(doc)
    wave = waves(doc)
    pos = {e["id"]: position(repo, e["id"], found) for e in epics}
    size = {e["id"]: appetite(repo, e, found)[0] for e in epics}
    index = {e["id"]: i for i, e in enumerate(epics)}
    out = [
        "# Roadmap",
        "",
        f"Generated by `make roadmap` from `{ROADMAP_FILE}`; do not edit.",
        "",
        "Waves are derived from the dependencies. Bars show order and relative appetite, not time.",
        "",
    ]
    for init in doc["initiatives"]:
        out += [f"## {init['title']}", ""]
        if init.get("branch"):
            out += [f"Branch: `{init['branch']}`", ""]
        out += [f"- {_cell(n)}" for n in init.get("notes", [])]
        out += [""] if init.get("notes") else []
        out += [
            "| Wave | EPIC | Appetite | Starts after | Position | Branch | Summary |",
            "|---|---|---|---|---|---|---|",
        ]
        for e in init["epics"]:
            i = e["id"]
            branch = f"`{e['branch']}`" if e.get("branch") else "—"
            out.append(
                f"| {wave[i]} | {_epic_link(i, found)} | {size[i] or '—'} | {_ids(e['starts_after'])} "
                f"| {pos[i].label} | {branch} | {_cell(e['summary'])} |"
            )
        out.append("")
    out += ["## Dependencies", "", "```mermaid", "flowchart LR"]
    for g, init in enumerate(doc["initiatives"]):
        out.append(f'  subgraph g{g}["{init["title"].replace(chr(34), chr(39))}"]')
        out += [f'    n{index[e["id"]]}["{e["id"]}<br/>{pos[e["id"]].label}"]' for e in init["epics"]]
        out.append("  end")
    out += [f"  n{index[d]} --> n{index[e['id']]}" for e in epics for d in e["starts_after"]]
    out += ["```", "", "## Relative appetite", "", "Bars show order and relative appetite, not time.", "", "```mermaid", "gantt"]
    out += ["  title Relative appetite, in display units", "  dateFormat X", "  axisFormat %j", "  todayMarker off"]
    start: dict[str, int] = {}
    deps = {e["id"]: e["starts_after"] for e in epics}

    def begin(node):
        if node not in start:
            start[node] = max((begin(d) + units(size[d]) for d in deps[node]), default=0)
        return start[node]

    for init in doc["initiatives"]:
        out.append(f"  section {init['title']}")
        for e in init["epics"]:
            i = e["id"]
            label = pos[i].label
            tag = "done, " if label.startswith("archived") else "active, " if label.startswith(("delivering", "delivered")) else ""
            out.append(f"  {i} · {label} :{tag}t{index[i]}, {begin(i) * 86400}, {units(size[i])}d")
    out += ["```", ""]
    return "\n".join(out)


def _source_errors(repo: Path):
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
    errors += starts_after_errors(repo, doc, found)
    return doc, errors


def drift_errors(repo: Path) -> list[str]:
    """D-7: `<file>: <message> — fix: <fix>` per problem; a stale page comes last."""
    repo = Path(repo)
    doc, errors = _source_errors(repo)
    if errors:
        return errors
    page = repo / PAGE
    if not page.is_file():
        return [f"{PAGE}: missing — fix: run make roadmap"]
    if page.read_text(encoding="utf-8") != render(repo, doc):
        return [f"{PAGE}: stale — fix: run make roadmap"]
    return []


def main(repo: Path | None = None) -> int:
    """Write the page; on any source error print it, exit 1 and write nothing. Never writes the source."""
    repo = Path(repo) if repo else Path(__file__).resolve().parents[1]
    doc, errors = _source_errors(repo)
    if errors:
        print("\n".join(errors))
        return 1
    (repo / PAGE).parent.mkdir(parents=True, exist_ok=True)
    (repo / PAGE).write_text(render(repo, doc), encoding="utf-8")
    print(f"wrote {PAGE}")
    return 0


def schema_errors(doc) -> list[str]:
    """Errors of `doc` against roadmap.schema.yaml, one per violation, sorted by path."""
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        return [f"{ROADMAP_FILE}: jsonschema is not installed — fix: pip install -r requirements-dev.txt"]
    schema = yaml.safe_load(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = []
    for err in sorted(validator.iter_errors(doc), key=lambda e: [str(p) for p in e.absolute_path]):
        path = "/".join(str(p) for p in err.absolute_path) or "(root)"
        errors.append(f"{ROADMAP_FILE}: {path}: {err.message} — fix: match skills/spec-stewardship/assets/roadmap.schema.yaml")
    return errors


if __name__ == "__main__":
    raise SystemExit(main())
