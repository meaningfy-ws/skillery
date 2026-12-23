"""The registry of a project's architecture artefacts and its lint (artefact-governance D-1, D-2)."""

from __future__ import annotations

import csv
import shutil
from pathlib import Path

import pytest

from tools import artefact_overview

REPO = Path(__file__).resolve().parents[1]
REGISTRY = artefact_overview.REGISTRY
TIERS = artefact_overview.TIERS
RECORDS = artefact_overview.CHECK_RECORDS


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A copy of what the lint reads."""
    ignore = shutil.ignore_patterns("__pycache__", "node_modules")
    for folder in ("skills", "quality", "tests/fixtures/sample-project"):
        shutil.copytree(REPO / folder, tmp_path / folder, ignore=ignore)
    return tmp_path


def _rows(repo: Path) -> list[dict]:
    with (repo / REGISTRY).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _write_rows(repo: Path, rows: list[dict]) -> None:
    with (repo / REGISTRY).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _set(repo: Path, row_id: str, **cells: str) -> None:
    rows = _rows(repo)
    next(row for row in rows if row["id"] == row_id).update(cells)
    _write_rows(repo, rows)


def _replace(repo: Path, path: str, old: str, new: str) -> None:
    text = (repo / path).read_text(encoding="utf-8")
    assert old in text
    (repo / path).write_text(text.replace(old, new, 1), encoding="utf-8")


def test_registry_has_no_problem():
    assert artefact_overview.problems(REPO) == []


# ---- INV-1: every id resolves, every table has a row, every make check is placed ----------------


def test_table_without_row(repo):
    _replace(repo, RECORDS, '"screens.csv": "Screen",', '"screens.csv": "Screen",\n    "gadgets.csv": "Gadget",')
    (line,) = artefact_overview.problems(repo)
    assert line.startswith("gadgets.csv: path: ")


def test_unclassed_check(repo):
    _replace(repo, TIERS, "profile\tmake", "newcheck\tmake\tcheck-new\toff\toff\toff\tNew\nprofile\tmake")
    (line,) = artefact_overview.problems(repo)
    assert line.startswith("tiers.tsv: checks: newcheck ")


def test_stale_cell(repo):
    _set(repo, "drivers", checks="record")
    assert artefact_overview.problems(repo) == ["drivers: checks: tiers.tsv holds no make row record"]


def test_renamed_check(repo):
    _replace(repo, TIERS, "records\tmake", "record-tables\tmake")
    found = artefact_overview.problems(repo)
    assert "drivers: checks: tiers.tsv holds no make row records" in found
    assert any(line.startswith("tiers.tsv: checks: record-tables ") for line in found)


def test_missing_row(repo):
    _write_rows(repo, [row for row in _rows(repo) if row["id"] != "risks"])
    (line,) = artefact_overview.problems(repo)
    assert line.startswith("risks.csv: path: ")


def test_uncited_check(repo):
    rows = _rows(repo)
    for row in rows:
        row["checks"] = " ".join(c for c in row["checks"].split() if c != "model")
        if not row["checks"] and not row["unchecked"]:
            row["unchecked"] = "no check"
    _write_rows(repo, rows)
    (line,) = artefact_overview.problems(repo)
    assert line.startswith("tiers.tsv: checks: model ")


def test_record_class_without_table(repo):
    _replace(repo, "quality/architecture-records/records.yaml", "  Records:\n",
             "  Widget:\n    is_a: Record\n  Records:\n")
    (line,) = artefact_overview.problems(repo)
    assert line.startswith("records.yaml: classes: Widget ")


def test_check_both_cited_and_other(repo):
    _set(repo, "drivers", checks="records ruff")
    (line,) = artefact_overview.problems(repo)
    assert line.startswith("tiers.tsv: checks: ruff ")


# ---- INV-2: the published overview is what render gives -----------------------------------------


def _overview_row(text: str, row_id: str) -> str:
    (line,) = [line for line in text.splitlines() if line.startswith(f"| `{row_id}` |")]
    return line


def test_overview_is_fresh():
    page = REPO / artefact_overview.OUTPUT
    assert page.read_text(encoding="utf-8") == artefact_overview.render(REPO), "run `make artefact-overview`"


def test_render_resolves():
    text = artefact_overview.render(REPO)
    assert "cold-reader" not in text
    assert "the person in the record's `read_by`" in _overview_row(text, "use-cases")
    assert "domain expert" in _overview_row(text, "model")
    assert "off, enforced, enforced" in _overview_row(text, "drivers")


def test_problem_writes_nothing(repo, capsys):
    _set(repo, "drivers", checks="record")
    assert artefact_overview.main(repo) == 1
    assert not (repo / artefact_overview.OUTPUT).exists()
    assert "drivers: checks: " in capsys.readouterr().out


# ---- the shape of a row: D-1 and D-2 ------------------------------------------------------------


@pytest.mark.parametrize(
    ("row_id", "cells", "expected"),
    [
        ("risks", {"id": "drivers"}, "drivers: id: "),
        ("readers", {"id": "Readers_List"}, "Readers_List: id: "),
        ("drivers", {"unchecked": "a reason"}, "drivers: unchecked: "),
        ("records-graph", {"unchecked": ""}, "records-graph: checks: "),
        ("drivers", {"command": "check-records"}, "drivers: command: "),
        ("drivers", {"phase": ""}, "drivers: phase: "),
        ("drivers", {"read_back": ""}, "drivers: read_back: "),
        ("model-files", {"command": ""}, "model-files: command: "),
        ("model-files", {"phase": "modelling/model"}, "model-files: phase: "),
        ("model-files", {"read_back": "row"}, "model-files: read_back: "),
        ("drivers", {"owner": "nobody"}, "drivers: owner: "),
        ("drivers", {"phase": "architecting/nowhere"}, "drivers: phase: "),
        ("drivers", {"read_back": "email"}, "drivers: read_back: "),
        ("drivers", {"read_back": "expert", "phase": "architecting/c4"}, "drivers: read_back: "),
        ("drivers", {"path": "architecture/nowhere.csv"}, "drivers: path: "),
        ("decision-pages", {"path": "architecture/*.adoc"}, "decision-pages: path: "),
        ("model-files", {"derived_from": "nothing"}, "model-files: derived_from: "),
        ("model-files", {"derived_from": "model-files"}, "model-files: derived_from: "),
        ("model-files", {"command": "make-nothing"}, "model-files: command: "),
    ],
)
def test_row_shape(repo, row_id, cells, expected):
    _set(repo, row_id, **cells)
    found = artefact_overview.problems(repo)
    assert any(line.startswith(expected) for line in found), found
