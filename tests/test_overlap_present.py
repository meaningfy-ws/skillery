"""Pins of overlap.py: what it prints and counts today, on the lines a cleaning changes."""

import importlib.util
import json
import sqlite3
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/test-suite-care/scripts/overlap.py"


def load():
    spec = importlib.util.spec_from_file_location("overlap_present", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_file_with_no_per_test_context_prints_only_the_advice(tmp_path, capsys):
    path = tmp_path / ".coverage"
    db = sqlite3.connect(path)
    db.executescript(
        "create table meta (key text, value text);"
        "create table file (id integer primary key, path text);"
        "create table context (id integer primary key, context text);"
        "create table line_bits (file_id integer, context_id integer, numbits blob);"
    )
    db.commit()
    db.close()
    assert load().main([str(path)]) == 2
    said = capsys.readouterr()
    assert said.err == "no per-test contexts: run with --cov-context=test\n"
    assert said.out == ""


def test_only_a_passed_call_counts_as_a_test_with_no_lines(tmp_path):
    rows = [
        {"test": "t.py::test_setup_only", "phase": "setup", "outcome": "passed"},
        {"test": "t.py::test_called", "phase": "call", "outcome": "passed"},
        {"test": "t.py::test_failed", "phase": "call", "outcome": "failed"},
    ]
    phases = tmp_path / "phases.jsonl"
    phases.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    assert load().no_lines({}, phases) == ["t.py::test_called"]
