#!/usr/bin/env python3
"""Render the architecture record tables as Turtle.

    python3 scripts/quality/render_records.py ARCHITECTURE_DIR SCHEMA BASE_IRI OUT_TTL

Runs the record check first (check_records.py, steps 1 to 5): a set that fails it is not rendered.
Each id becomes the IRI BASE_IRI + id; a relation's value is the IRI of the record it names. An id
carried by a present row and a planned row is one node, taken from the present row.
Exit codes: 0 written, 1 the check failed (nothing written), 2 a setup error (one line on stderr).

Only the standard library is imported before LinkML and rdflib, so a missing one is a setup error.
"""

import sys
from pathlib import Path

import check_records
from check_records import RELATIONS, TABLES, SetupError

PREFIX = "records-rdf"
# table file -> the slot of the tree-root class `Records` that holds its rows
ROOT_SLOTS = {
    "drivers.csv": "drivers",
    "use-cases.csv": "use_cases",
    "contracts.csv": "contracts",
    "components.csv": "components",
    "decisions.csv": "decisions",
    "risks.csv": "risks",
    "rules.csv": "rules",
    "nodes.csv": "nodes",
    "stakeholders.csv": "stakeholders",
    "screens.csv": "screens",
}
PRESENT = "present"
ARGUMENTS = 5  # the script's name and its four arguments


def one_row_per_id(rows: list[tuple]) -> list[dict]:
    """The present row of each id, else the other (INV-7), in table order."""
    chosen = {}
    for _, cells, _ in rows:
        key = cells["id"]
        if key not in chosen or cells.get("status") == PRESENT:
            chosen[key] = cells
    return list(chosen.values())


def with_iris(cells: dict, cls: str, base: str) -> dict:
    """Ids and relation values as `<base><id>`; the loader sets no prefix map (spike 0.1)."""
    out = dict(cells, id=base + cells["id"])
    for slot in RELATIONS.get(cls, {}):
        if slot in out:
            out[slot] = [base + ref for ref in out[slot]]
    return out


def turtle(data: dict, schema: Path, base: str) -> str:
    try:
        from linkml.generators.pythongen import PythonGenerator
        from linkml_runtime.dumpers import rdflib_dumper
        from linkml_runtime.utils.schemaview import SchemaView
    except ImportError as error:
        raise SetupError("LinkML missing; run uv sync") from error
    module = PythonGenerator(str(schema)).compile_module()
    slots = {
        ROOT_SLOTS[name]: [with_iris(c, TABLES[name], base) for c in one_row_per_id(rows)]
        for name, rows in data.items()
    }
    return rdflib_dumper.dumps(module.Records(**slots), SchemaView(str(schema)), fmt="turtle")


def main(argv: list[str]) -> int:
    if len(argv) != ARGUMENTS:
        print(
            f"usage: {Path(argv[0]).name} ARCHITECTURE_DIR SCHEMA BASE_IRI OUT_TTL", file=sys.stderr
        )
        return 2
    architecture, schema, base, out = Path(argv[1]), Path(argv[2]), argv[3], Path(argv[4])
    try:
        failures, data = check_records.check(architecture, schema)
        if failures:
            print(f"{PREFIX}: run make check-records", file=sys.stderr)
            return 1
        text = turtle(data, schema, base)
    except SetupError as error:
        print(f"{PREFIX}: {error}", file=sys.stderr)
        return 2
    try:
        out.write_text(text, encoding="utf-8")
    except OSError:
        print(f"{PREFIX}: cannot write {out}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
