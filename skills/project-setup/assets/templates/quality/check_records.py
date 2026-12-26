#!/usr/bin/env python3
"""Check the architecture record tables against the LinkML schema.

    python3 scripts/quality/check_records.py ARCHITECTURE_DIR SCHEMA [CHANGES_DIR]

Reads each known table under ARCHITECTURE_DIR/modules/architecture/examples/ and validates each row
against the class of its table with LinkML. The schema decides every field rule; this script holds
none. The file that a present row or a planned decision names must exist inside the project.
With CHANGES_DIR, a planned row must name an open change there. Prints one line per failure,
`table: record: field: message`, and nothing when all pass.
Exit codes: 0 clean, 1 a failure, 2 a setup error (one line on stderr).

Only the standard library is imported before LinkML, so a missing LinkML is a setup error, not a
traceback.
"""

import csv
import re
import sys
from pathlib import Path

PREFIX = "check-records"
EXAMPLES = Path("modules/architecture/examples")
PAGES = Path("modules/architecture/pages")  # a decision's `file` cell is relative to it

# table file -> record class (D-2); the schema names no file
TABLES = {
    "drivers.csv": "Driver",
    "use-cases.csv": "UseCase",
    "contracts.csv": "Contract",
    "components.csv": "Component",
    "decisions.csv": "Decision",
    "risks.csv": "Risk",
    "rules.csv": "CrossCuttingRule",
    "nodes.csv": "Node",
    "stakeholders.csv": "Stakeholder",
    "screens.csv": "Screen",
}
# class -> its relation slots and their target class; each a space-separated list of ids in one cell (D-3)
RELATIONS = {
    "Driver": {"shapes": "Decision", "owned_by": "Stakeholder"},
    "UseCase": {"refines": "UseCase"},
    "Component": {"depends_on": "Component", "runs_on": "Node"},
    "Decision": {"supersedes": "Decision"},
    "Contract": {"guarded_by": "CrossCuttingRule"},
    "Risk": {"concerns": "Record", "mitigated_by": "Record"},
    "Screen": {"serves": "UseCase"},
}
ID = "id"
PRESENT = "present"
PLANNED = "planned"
DECISION = "Decision"
CONTRACT = "Contract"
ARGUMENTS_WITH_CHANGES = 4  # the script's name and three arguments, CHANGES_DIR the last


class SetupError(Exception):
    """The check cannot run: the message is the one line printed."""


def load_rows(path: Path, cls: str) -> tuple[list[tuple], list[tuple[int, dict, int]]]:
    """Read one table: (header failures, rows). A row is (number from 1, cells, surplus cells).

    Empty cells are dropped and each relation cell is split on spaces into a list. A header with an
    empty or repeated cell yields failures and no rows.
    """
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            header = list(reader.fieldnames or [])
            failures = []
            seen = set()
            for cell in header:
                if not cell or cell in seen:
                    failures.append(("header", cell, "empty or repeated"))
                seen.add(cell)
            if failures:
                return failures, []
            rows = []
            for number, raw in enumerate(reader, start=1):
                surplus = len(raw.pop(None, []))
                cells = {key: value for key, value in raw.items() if value not in (None, "")}
                for slot in RELATIONS.get(cls, ()):
                    if slot in cells:
                        cells[slot] = cells[slot].split()
                rows.append((number, cells, surplus))
            return [], rows
    except (OSError, UnicodeDecodeError) as error:
        raise SetupError(f"cannot read {path}") from error


def field_of(message: str) -> list[str]:
    """The field names a LinkML message is about (D-1); `?` when the format is not recognised."""
    unexpected = re.search(
        r"Additional properties are not allowed \((.*) (?:was|were) unexpected\)", message
    )
    if unexpected:
        return re.findall(r"'([^']*)'", unexpected.group(1))
    required = re.match(r"'([^']*)' is a required property", message)
    if required:
        return [required.group(1)]
    forbidden = re.search(r"should not be valid under \{'required': \['([^']*)'\]\}", message)
    if forbidden:
        return [forbidden.group(1)]
    located = re.search(r" in /([^/\s]+)(?:/\d+)?$", message)
    if located:
        return [located.group(1)]
    return ["?"]


def record_of(number: int, cells: dict, surplus: int) -> str:
    if ID in cells and not surplus:
        return cells["id"]
    return f"row {number}"


def check(architecture: Path, schema: Path) -> tuple[list[tuple], dict]:
    """Steps 1 and 2: (failures, rows per table). A failure is (table, record, field, message)."""
    examples = architecture / EXAMPLES
    if not examples.is_dir():
        return [], {}
    if not schema.is_file():
        raise SetupError(f"no schema at {schema}; raise QUALITY_VERSION")
    try:
        from linkml.validator import Validator
        from linkml.validator.plugins import JsonschemaValidationPlugin
        from linkml_runtime.utils.schemaview import SchemaView
    except ImportError as error:
        raise SetupError("LinkML missing; run uv sync") from error
    classes = SchemaView(str(schema)).all_classes()
    validator = Validator(str(schema), validation_plugins=[JsonschemaValidationPlugin(closed=True)])
    failures = []
    failed = set()  # (table, row, field) that step 2 rejected
    data = {}
    for name, cls in TABLES.items():
        path = examples / name
        if not path.is_file():
            continue
        if cls not in classes:
            raise SetupError(f"the schema has no class {cls}; raise QUALITY_VERSION")
        header_failures, rows = load_rows(path, cls)
        for record, field, message in header_failures:
            failures.append((name, record, field, message))
        data[name] = rows
        failures += _row_failures(name, cls, rows, validator, failed)
    failures += unique_ids(data)
    failures += dangling_references(data, failed)
    failures += unlisted_readers(data, architecture / "readers.txt")
    failures += missing_files(data, failed, architecture)
    return failures, data


def _row_failures(name: str, cls: str, rows: list[tuple], validator, failed: set) -> list[tuple]:
    """Step 2 for one table: its rows' failures; each (table, row, field) rejected is added to `failed`."""
    failures = []
    for number, cells, surplus in rows:
        record = record_of(number, cells, surplus)
        if surplus:
            failures.append((name, record, "cells", f"{surplus} cells beyond the header"))
            continue
        for result in validator.validate(cells, target_class=cls).results:
            for field in field_of(result.message):
                failed.add((name, number, field))
                failures.append((name, record, field, result.message))
    return failures


def unlisted_readers(data: dict, path: Path) -> list[tuple]:
    """Step 5: each `read_by` is a line of readers.txt (D-12); an absent file is an empty list."""
    try:
        listed = {
            line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
        }
    except FileNotFoundError:
        listed = set()
    except (OSError, UnicodeDecodeError) as error:
        raise SetupError(f"cannot read {path}") from error
    failures = []
    for name, rows in data.items():
        for number, cells, surplus in rows:
            reader = cells.get("read_by")
            if reader and not surplus and reader not in listed:
                failures.append(
                    (
                        name,
                        cells.get("id", f"row {number}"),
                        "read_by",
                        f"{reader} is not on readers.txt",
                    )
                )
    return failures


def unique_ids(data: dict) -> list[tuple]:
    """Step 3: per table and id, at most one present row and one other row (D-11); the later row fails."""
    failures = []
    for name, rows in data.items():
        seen = set()
        for _, cells, _ in rows:
            if ID not in cells:
                continue
            key = (cells["id"], cells.get("status") == PRESENT)
            if key in seen:
                failures.append((name, cells["id"], "id", f"{cells['id']} is defined twice"))
            seen.add(key)
    return failures


def dangling_references(data: dict, failed: set) -> list[tuple]:
    """Step 4: each id in a relation cell that passed step 2 is carried by a row of the target class."""
    table_of = {cls: name for name, cls in TABLES.items()}
    ids = {
        cls: {cells["id"] for _, cells, _ in data.get(name, []) if ID in cells}
        for cls, name in table_of.items()
    }
    ids["Record"] = set().union(
        *ids.values()
    )  # a slot of several kinds; the schema's pattern names them
    failures = []
    for name, rows in data.items():
        for number, cells, surplus in rows:
            if surplus:
                continue
            for slot, target in RELATIONS.get(TABLES[name], {}).items():
                if (name, number, slot) in failed:
                    continue
                for ref in cells.get(slot, []):
                    if ref not in ids[target]:
                        failures.append(
                            (
                                name,
                                cells.get("id", f"row {number}"),
                                slot,
                                f"cites {ref}, which no {target} defines",
                            )
                        )
    return failures


def missing_files(data: dict, failed: set, architecture: Path) -> list[tuple]:
    """Step 6: a present row's file, and a planned decision's, is a file inside the project.

    A decision's path is relative to its page folder, any other's to the folder above architecture/.
    A contract's https:// address passes unread. A present file may be at the path a planned row of
    the same id names: that change is moving it.
    """
    project = architecture.resolve().parent
    failures = []
    for name, rows in data.items():
        cls = TABLES[name]
        base = architecture.resolve() / PAGES if cls == DECISION else project

        def target(cell: str, base: Path = base) -> Path | None:
            """The path a cell names; None when it is absolute or leaves the project."""
            path = (base / cell).resolve()
            return path if not Path(cell).is_absolute() and path.is_relative_to(project) else None

        def exists(cell: str) -> bool:
            path = target(cell)
            return path is not None and path.is_file()

        moving = {
            cells.get("id")
            for _, cells, surplus in rows
            if not surplus and cells.get("status") == PLANNED and exists(cells.get("file", ""))
        }
        for number, cells, surplus in rows:
            cell, status = cells.get("file"), cells.get("status")
            checked = status == PRESENT or (status == PLANNED and cls == DECISION)
            if surplus or not cell or not checked or (name, number, "file") in failed:
                continue
            record = record_of(number, cells, surplus)
            if cls == CONTRACT and cell.startswith("https://"):
                continue
            if target(cell) is None:
                failures.append((name, record, "file", f"{cell} is outside the project"))
            elif not exists(cell) and not (status == PRESENT and cells.get("id") in moving):
                failures.append((name, record, "file", f"{cell} does not exist"))
    return failures


def unclaimed_rows(data: dict, changes: Path) -> list[tuple]:
    """Each planned row's `realised_by` names an open change, a folder of `changes` but `archive`.

    No such folder, no rule; an empty cell is the schema's failure.
    """
    if not changes.is_dir():
        return []
    named = {folder.name for folder in changes.iterdir() if folder.is_dir()} - {"archive"}
    return [
        (name, record_of(number, cells, surplus), "realised_by", "names no open change")
        for name, rows in data.items()
        for number, cells, surplus in rows
        if cells.get("status") == PLANNED
        and cells.get("realised_by")
        and cells["realised_by"] not in named
    ]


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print(f"usage: {Path(argv[0]).name} ARCHITECTURE_DIR SCHEMA [CHANGES_DIR]", file=sys.stderr)
        return 2
    try:
        failures, data = check(Path(argv[1]), Path(argv[2]))
    except SetupError as error:
        print(f"{PREFIX}: {error}", file=sys.stderr)
        return 2
    if len(argv) == ARGUMENTS_WITH_CHANGES:
        failures += unclaimed_rows(data, Path(argv[3]))
    for table, record, field, message in failures:
        print(f"{table}: {record}: {field}: {message}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
