"""Lint the registry of a project's architecture artefacts and generate its overview page
(docs/modules/ROOT/pages/development/architecture-artefacts.adoc; artefact-governance D-1, D-2).

The registry is the file `project-setup` scaffolds; every cell that names something of the catalogue
is resolved against that thing's own file, and every records table and `make` check has its place.
DO NOT hand-edit the generated page; regenerate it with `make artefact-overview`.
`tests/test_artefact_overview.py` fails the build on drift.
"""

from __future__ import annotations

import ast
import csv
import json
import re
from collections.abc import Iterator
from pathlib import Path

import yaml

TEMPLATES = "skills/project-setup/assets/templates"
TABLE_FOLDER = "architecture/modules/architecture/examples"
REGISTRY = f"{TEMPLATES}/{TABLE_FOLDER}/artefacts.csv"
MAKEFILE = f"{TEMPLATES}/root/Makefile.tmpl"
CHECK_RECORDS = f"{TEMPLATES}/quality/check_records.py"
TIERS = "skills/assurance-profile/assets/tiers.tsv"
SCHEMA = "quality/architecture-records/records.yaml"
MANIFEST = "quality/setup-manifest.json"
SCAFFOLD_KEY = "product/standard"
SAMPLE = "tests/fixtures/sample-project"
OUTPUT = "docs/modules/ROOT/pages/development/architecture-artefacts.adoc"
# A page links to a file outside the site by its GitHub address (D-13).
SOURCE_URL = "https://github.com/meaningfy-ws/skillery/blob/develop"

# Who confirms a source, by its `read_back` (D-1); `expert` is read from the phase's opponent.
CONFIRMERS = {
    "row": "the person in the record's `+read_by+`",
    "page": "the reader in the page's read-back record",
    "line": "the reader in the `read-back:` line of the change's `inputs/qa.md`",
    "pull-request": "whoever approves the pull request",
}

READ_BACKS = ("row", "page", "line", "expert", "pull-request")
ALL_TABLES = "tables"  # in `derived_from`: every row whose file is a records table
# The `make` rows of tiers.tsv that check no artefact of the registry.
OTHER_CHECKS = (
    "ruff",
    "strict-types",
    "port-contract-tests",
    "bindings",
    "semgrep",
    "layout",
    "makefile",
    "spine",
    "tests",
    "features",
    "profile",
)
_MAKE = "make"
_TABLES = "TABLES"
_EXPERT = "expert"
_HUMAN = "human"
_RECORD = "Record"
_STAR = "*"
_UNDERSCORE = "_"


def _read(repo: Path, rel: str) -> str:
    return (repo / rel).read_text(encoding="utf-8")


def _rows(repo: Path) -> list[dict[str, str]]:
    with (repo / REGISTRY).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, restval=""))


def _tiers(repo: Path) -> dict[str, dict[str, str]]:
    """The `make` rows of tiers.tsv: id -> its three levels."""
    fields = ("id", "by", "target", "script", "standard", "critical")
    rows = (
        dict(zip(fields, line.split("\t"), strict=False))
        for line in _read(repo, TIERS).splitlines()
        if line.strip() and not line.startswith("#")
    )
    return {row["id"]: row for row in rows if row["by"] == _MAKE}


def _tables(repo: Path) -> dict[str, str]:
    """`check_records.TABLES`, read without running the script."""
    for node in ast.parse(_read(repo, CHECK_RECORDS)).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == _TABLES:
            tables: dict[str, str] = ast.literal_eval(node.value)
            return tables
    raise ValueError(f"no TABLES in {CHECK_RECORDS}")


def _workflows(repo: Path) -> dict[str, dict[str, dict[str, str]]]:
    """Workflow name -> phase id -> the phase's opponent, in the workflow's order."""
    found: dict[str, dict[str, dict[str, str]]] = {}
    for path in sorted((repo / "skills").glob("*/assets/workflows/*.workflow.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        found[data["name"]] = {phase["id"]: phase.get("opponent", {}) for phase in data["phases"]}
    return found


def _project_files(repo: Path) -> list[str]:
    """Every path a scaffold lays down or the sample project holds."""
    scaffold: list[str] = json.loads(_read(repo, MANIFEST))["files"][SCAFFOLD_KEY]
    sample = repo / SAMPLE
    return scaffold + [p.relative_to(sample).as_posix() for p in sample.rglob("*") if p.is_file()]


def _matches(pattern: str, path: str) -> bool:
    """A registry glob, where `*` stays inside one folder."""
    return re.fullmatch(re.escape(pattern).replace(r"\*", "[^/]*"), path) is not None


class _Catalogue:
    """What the registry's cells are resolved against."""

    def __init__(self, repo: Path, rows: list[dict[str, str]]) -> None:
        self.repo = repo
        self.ids = {row["id"] for row in rows}
        self.checks = _tiers(repo)
        self.workflows = _workflows(repo)
        self.targets = set(
            re.findall(r"^([A-Za-z0-9_-]+):(?!=)", _read(repo, MAKEFILE), re.MULTILINE)
        )
        self.files = _project_files(repo)

    def opponent(self, phase: str) -> dict[str, str] | None:
        workflow, _, name = phase.partition("/")
        return self.workflows.get(workflow, {}).get(name)


def _source_problems(row: dict[str, str], catalogue: _Catalogue) -> Iterator[tuple[str, str]]:
    """(column, reason) for the cells only a source has."""
    if row["command"]:
        yield "command", "a source has no command"
    if not row["phase"]:
        yield "phase", "a source names its phase"
    elif catalogue.opponent(row["phase"]) is None:
        yield "phase", f"no workflow has the phase {row['phase']}"
    if row["read_back"] not in READ_BACKS:
        yield "read_back", f"one of {', '.join(READ_BACKS)}"
    elif row["read_back"] == _EXPERT and _HUMAN not in (catalogue.opponent(row["phase"]) or {}):
        yield "read_back", "the phase's opponent is no person"
    if not any(_matches(row["path"], path) for path in catalogue.files):
        yield "path", f"no scaffold or sample project holds {row['path']}"


def _derived_problems(row: dict[str, str], catalogue: _Catalogue) -> Iterator[tuple[str, str]]:
    """(column, reason) for the cells of a derived artefact."""
    for column in ("phase", "read_back"):
        if row[column]:
            yield column, "a derived artefact has none"
    if not row["command"]:
        yield "command", "a derived artefact names its command"
    elif row["command"] not in catalogue.targets:
        yield "command", f"Makefile.tmpl has no target {row['command']}"
    for source in row["derived_from"].split():
        if source != ALL_TABLES and source not in catalogue.ids - {row["id"]}:
            yield "derived_from", f"no other row is {source}"


def _row_problems(row: dict[str, str], catalogue: _Catalogue) -> Iterator[tuple[str, str]]:
    """(column, reason) for one row."""
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", row["id"]):
        yield "id", "not kebab-case"
    if not (catalogue.repo / "skills" / row["owner"] / "SKILL.md").is_file():
        yield "owner", f"no skill {row['owner']}"
    yield from (_derived_problems if row["derived_from"] else _source_problems)(row, catalogue)
    for check in row["checks"].split():
        if check not in catalogue.checks:
            yield "checks", f"tiers.tsv holds no make row {check}"
    if not row["checks"] and not row["unchecked"]:
        yield "checks", "empty, and unchecked gives no reason"
    if row["checks"] and row["unchecked"]:
        yield "unchecked", "a checked row gives no reason"


def _coverage_problems(rows: list[dict[str, str]], catalogue: _Catalogue) -> Iterator[str]:
    """The other way: each records table and class has a row, each make check one place."""
    paths = {row["path"] for row in rows}
    tables = _tables(catalogue.repo)
    for table in tables:
        if f"{TABLE_FOLDER}/{table}" not in paths:
            yield f"{table}: path: no registry row names this table"
    classes = yaml.safe_load(_read(catalogue.repo, SCHEMA))["classes"]
    for name, body in classes.items():
        if (body or {}).get("is_a") == _RECORD and name not in tables.values():
            yield f"records.yaml: classes: {name} has no table in check_records.TABLES"
    cited = {check for row in rows for check in row["checks"].split()}
    for check in catalogue.checks:
        if check not in cited and check not in OTHER_CHECKS:
            yield f"tiers.tsv: checks: {check} is cited by no row and is not in OTHER_CHECKS"
        if check in cited and check in OTHER_CHECKS:
            yield f"tiers.tsv: checks: {check} is cited by a row and is in OTHER_CHECKS"


def problems(repo: Path) -> list[str]:
    """One line, `<row or file>: <column>: <reason>`, for each thing the registry gets wrong."""
    repo = Path(repo)
    rows = _rows(repo)
    catalogue = _Catalogue(repo, rows)
    found = []
    seen: set[str] = set()
    for row in rows:
        if row["id"] in seen:
            found.append(f"{row['id']}: id: repeated")
        seen.add(row["id"])
        found += [
            f"{row['id']}: {column}: {reason}" for column, reason in _row_problems(row, catalogue)
        ]
    return found + list(_coverage_problems(rows, catalogue))


def _code(text: str) -> str:
    """Monospace; passed through where AsciiDoc would read `*` or `_` as formatting."""
    return f"`+{text}+`" if _STAR in text or _UNDERSCORE in text else f"`{text}`"


def _checked_by(row: dict[str, str], tiers: dict[str, dict[str, str]]) -> str:
    """Each check of a row with its levels at Script, Standard and Critical, or why there is none."""
    levels = [
        f"{_code(c)}: {tiers[c]['script']}, {tiers[c]['standard']}, {tiers[c]['critical']}"
        for c in row["checks"].split()
    ]
    return " +\n".join(levels) or f"none: {row['unchecked']}"


def _table(head: list[str], lines: list[list[str]]) -> list[str]:
    """A table with its header on one line and one cell per line."""
    out = ["|===", "| " + " | ".join(head)]
    for cells in lines:
        out += ["", *(f"| {cell}" for cell in cells)]
    return [*out, "|===", ""]


def _artefact(row: dict[str, str]) -> list[str]:
    """The cells every row of the page starts with."""
    return [_code(row["id"]), row["title"], _code(row["path"]), _code(row["owner"])]


def render(repo: Path) -> str:
    """The overview page of a registry without problems: sources by phase, then derived files."""
    repo = Path(repo)
    rows = _rows(repo)
    tiers = _tiers(repo)
    workflows = _workflows(repo)
    table_names = _tables(repo)
    tables = [r["id"] for r in rows if r["path"] in {f"{TABLE_FOLDER}/{t}" for t in table_names}]
    head = ["Artefact", "What it is", "Path", "Owner"]
    out = [
        "= Architecture artefacts",
        "",
        "////",
        "GENERATED by `python -m tools.artefact_overview` (or `make artefact-overview`) —",
        "     DO NOT hand-edit. Source: the registry, tiers.tsv and the workflow files.",
        "     tests/test_artefact_overview.py fails the build if this drifts.",
        "////",
        "",
        (
            f"The artefacts of a scaffolded project, from its link:{SOURCE_URL}/{REGISTRY}[registry]. A source is "
            "written by a person or with one, in the workflow phase of its heading; a derived file is made "
            "by a command. *Checked by* names each `make` check of the tier registry that reads the "
            "artefact, with its level at the Script, Standard and Critical tiers."
        ),
        "",
    ]
    for workflow, phases in workflows.items():
        for phase, opponent in phases.items():
            found = [
                r for r in rows if not r["derived_from"] and r["phase"] == f"{workflow}/{phase}"
            ]
            if found:
                out += [f"== {workflow}/{phase}", ""]
                out += _table(
                    [*head, "Confirmed by", "Checked by"],
                    [
                        [
                            *_artefact(r),
                            CONFIRMERS.get(r["read_back"]) or f"the {opponent['human']}",
                            _checked_by(r, tiers),
                        ]
                        for r in found
                    ],
                )
    out += ["== Derived files", ""]
    derived = []
    for row in (r for r in rows if r["derived_from"]):
        sources = [
            s
            for name in row["derived_from"].split()
            for s in (tables if name == ALL_TABLES else [name])
        ]
        derived.append(
            [
                *_artefact(row),
                ", ".join(_code(s) for s in sources),
                _code(f"make {row['command']}"),
                _checked_by(row, tiers),
            ]
        )
    out += _table([*head, "Made from", "Command", "Checked by"], derived)
    return "\n".join(out)


def main(repo: Path | None = None) -> int:
    """Write the overview, or print the registry's problems and write nothing."""
    repo = repo or Path(__file__).resolve().parents[1]
    found = problems(repo)
    if found:
        print("\n".join(found))
        return 1
    (repo / OUTPUT).parent.mkdir(parents=True, exist_ok=True)
    (repo / OUTPUT).write_text(render(repo), encoding="utf-8")
    print(f"wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
