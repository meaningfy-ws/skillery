#!/usr/bin/env python3
"""Check the architecture record tables against the LinkML schema.

    python3 scripts/quality/check_records.py ARCHITECTURE_DIR SCHEMA

Reads each known table under ARCHITECTURE_DIR/modules/architecture/examples/ and validates each row
against the class of its table with LinkML. The schema decides every field rule; this script holds
none. Prints one line per failure, `table: record: field: message`, and nothing when all pass.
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

# table file -> record class (D-2); the schema names no file
TABLES = {
    "drivers.csv": "Driver",
    "use-cases.csv": "UseCase",
    "contracts.csv": "Contract",
    "components.csv": "Component",
    "decisions.csv": "Decision",
    "risks.csv": "Risk",
    "rules.csv": "CrossCuttingRule",
}
# class -> its relation slots, each a space-separated list of ids in one cell (D-3)
RELATIONS = {
    "Driver": ("shapes",),
    "UseCase": ("refines",),
    "Component": ("depends_on",),
    "Decision": ("supersedes",),
}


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
    unexpected = re.search(r"Additional properties are not allowed \((.*) (?:was|were) unexpected\)", message)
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
    if "id" in cells and not surplus:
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
    except ImportError as error:
        raise SetupError("LinkML missing; run uv sync") from error
    validator = Validator(str(schema), validation_plugins=[JsonschemaValidationPlugin(closed=True)])
    failures = []
    data = {}
    for name, cls in TABLES.items():
        path = examples / name
        if not path.is_file():
            continue
        header_failures, rows = load_rows(path, cls)
        for record, field, message in header_failures:
            failures.append((name, record, field, message))
        data[name] = rows
        for number, cells, surplus in rows:
            record = record_of(number, cells, surplus)
            if surplus:
                failures.append((name, record, "cells", f"{surplus} cells beyond the header"))
                continue
            for result in validator.validate(cells, target_class=cls).results:
                for field in field_of(result.message):
                    failures.append((name, record, field, result.message))
    return failures, data


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(f"usage: {Path(argv[0]).name} ARCHITECTURE_DIR SCHEMA", file=sys.stderr)
        return 2
    try:
        failures, _ = check(Path(argv[1]), Path(argv[2]))
    except SetupError as error:
        print(f"{PREFIX}: {error}", file=sys.stderr)
        return 2
    for table, record, field, message in failures:
        print(f"{table}: {record}: {field}: {message}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
