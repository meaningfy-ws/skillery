"""Record, hash and spend of the scenario runner (design D-5, D-7, INV-2): one example per path.

The fixture `fixtures/scenarios/spike-record.jsonl` is the spike's real record. Its score of 0.0 is
meaningless until D-29 is fixed (the score script read the wrong layout); only its shape and costs count.
"""

import json
from pathlib import Path

import pytest

from tools.scenarios import record
from tools.scenarios.refusal import Refused


def _tree(root):
    (root / "skills" / "alpha").mkdir(parents=True)
    (root / "skills" / "alpha" / "SKILL.md").write_text("alpha")
    (root / "agents").mkdir()
    (root / "agents" / "beta.md").write_text("beta")
    (root / "bundles" / "x").mkdir(parents=True)
    (root / "bundles" / "x" / "f").write_text("generated")
    folder = root / "scn"
    folder.mkdir()
    (folder / "scenario.yaml").write_text("id: a")
    return folder


def test_hash_is_stable_and_follows_skill_agent_and_scenario(tmp_path):
    folder = _tree(tmp_path)
    first = record.covers_hash(tmp_path, ["alpha", "beta"], folder)
    assert first == record.covers_hash(tmp_path, ["alpha", "beta"], folder)
    (tmp_path / "skills" / "alpha" / "SKILL.md").write_text("alpha2")
    second = record.covers_hash(tmp_path, ["alpha", "beta"], folder)
    (tmp_path / "agents" / "beta.md").write_text("beta2")
    third = record.covers_hash(tmp_path, ["alpha", "beta"], folder)
    (folder / "scenario.yaml").write_text("id: b")
    fourth = record.covers_hash(tmp_path, ["alpha", "beta"], folder)
    assert len({first, second, third, fourth}) == 4


def test_hash_ignores_bundles_and_unknown_cover_fails(tmp_path):
    folder = _tree(tmp_path)
    before = record.covers_hash(tmp_path, ["alpha"], folder)
    (tmp_path / "bundles" / "x" / "f").write_text("changed")
    assert record.covers_hash(tmp_path, ["alpha"], folder) == before
    with pytest.raises(ValueError, match="ghost"):
        record.covers_hash(tmp_path, ["ghost"], folder)


def test_hash_keeps_apart_trees_whose_bytes_join_alike(tmp_path):
    """One file that holds the separator is not two files (issue 571)."""
    two, one = tmp_path / "two", tmp_path / "one"
    for root in (two, one):
        _tree(root)
    (two / "scn" / "x").write_bytes(b"1")
    (two / "scn" / "y").write_bytes(b"2")
    (one / "scn" / "x").write_bytes(b"1\0y\0" + b"2")
    assert record.covers_hash(two, ["alpha"], two / "scn") != record.covers_hash(
        one, ["alpha"], one / "scn"
    )


def test_hash_skips_the_baseline_of_the_scenario_but_not_of_a_skill(tmp_path):
    folder = _tree(tmp_path)
    before = record.covers_hash(tmp_path, ["alpha"], folder)
    (folder / record.BASELINE).write_text("{}")
    assert record.covers_hash(tmp_path, ["alpha"], folder) == before
    (tmp_path / "skills" / "alpha" / record.BASELINE).write_text("{}")
    assert record.covers_hash(tmp_path, ["alpha"], folder) != before


def _lines(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def test_create_writes_started_then_final_line(tmp_path):
    path = tmp_path / "evidence" / "scenario-runs.jsonl"
    with record.open_evidence(path) as f:
        record.append_started(f, run_id="r1", scenario="s", approval="A-1", cap=2.0)
        record.append_final(
            f, {"run_id": "r1", "scenario": "s", "approval": "A-1", "cost_usd": 0.5}
        )
    lines = _lines(path)
    assert [ln.get("kind", "final") for ln in lines] == ["started", "final"]
    assert lines[0]["cap"] == 2.0
    assert lines[0]["run_id"] == "r1"


def test_file_opens_append_only_and_existing_lines_survive(tmp_path):
    path = tmp_path / "e.jsonl"
    path.write_text('{"kind": "started", "run_id": "old", "approval": "A-1", "cap": 1.0}\n')
    with record.open_evidence(path) as f:
        assert f.mode == "a"
        record.append_started(f, run_id="new", scenario="s", approval="A-1", cap=1.0)
    assert [ln["run_id"] for ln in _lines(path)] == ["old", "new"]


def test_second_call_is_refused_while_the_lock_is_held(tmp_path):
    path = tmp_path / "e.jsonl"
    with (
        record.open_evidence(path),
        pytest.raises(Refused, match="locked"),
        record.open_evidence(path),
    ):
        pass
    with record.open_evidence(path):
        pass


def test_spent_charges_final_cost_and_killed_run_at_its_cap(tmp_path):
    path = tmp_path / "e.jsonl"
    with record.open_evidence(path) as f:
        record.append_started(f, run_id="r1", scenario="s", approval="A-1", cap=2.0)
        record.append_final(f, {"run_id": "r1", "approval": "A-1", "cost_usd": 0.5})
        record.append_started(f, run_id="r2", scenario="s", approval="A-1", cap=3.0)  # killed
        record.append_started(
            f, run_id="r3", scenario="s", approval="A-2", cap=9.0
        )  # other approval
    assert record.spent(path, "A-1") == pytest.approx(3.5)
    assert record.runs_used(path, "A-1") == 2


STARTED = '{"approval": "A-1", "cap": 2.0, "kind": "started", "run_id": "r1", "scenario": "s"}\n'
TORN = '{"approval": "A-1", "cost_usd": 0.5, "kind": "fi'


def test_a_torn_last_line_is_skipped_and_its_run_is_charged_its_cap(tmp_path):
    path = tmp_path / "e.jsonl"
    path.write_text(STARTED + TORN)
    assert record.spent(path, "A-1") == 2.0
    assert record.runs_used(path, "A-1") == 1


def test_a_record_after_a_torn_line_is_read(tmp_path):
    path = tmp_path / "e.jsonl"
    path.write_text(STARTED + TORN)
    with record.open_evidence(path) as f:
        record.append_started(f, run_id="r2", scenario="s", approval="A-1", cap=3.0)
    assert path.read_text().startswith(STARTED + TORN)  # append-only: the torn text stays
    assert record.spent(path, "A-1") == 5.0
    assert record.runs_used(path, "A-1") == 2


def test_a_broken_line_that_no_killed_write_explains_still_fails(tmp_path):
    """It may hold spend, so it is never skipped."""
    path = tmp_path / "e.jsonl"
    path.write_text(TORN + "\n" + STARTED)
    with pytest.raises(json.JSONDecodeError):
        record.spent(path, "A-1")


SPIKE_RECORD = Path(__file__).parent / "fixtures" / "scenarios" / "spike-record.jsonl"


def test_spike_record_parses_and_is_charged_as_spent():
    """The spike's real record (task 2.2): three started and three final lines, all `ok`."""
    finals = record.finals(SPIKE_RECORD, "shape-lint-size")
    assert len(finals) == 3
    assert {ln["status"] for ln in finals} == {"ok"}
    assert all(
        ln["models"] == {"lead": "claude-sonnet-5-5"} and ln["start_tokens"] > 0 for ln in finals
    )
    assert record.runs_used(SPIKE_RECORD, "A-1") == 3
    assert record.spent(SPIKE_RECORD, "A-1") == pytest.approx(sum(ln["cost_usd"] for ln in finals))
    assert record.spent(SPIKE_RECORD, "A-1") < 8.0  # every run held its cap


def test_finals_returns_one_scenarios_final_records_in_file_order(tmp_path):
    path = tmp_path / "e.jsonl"
    with record.open_evidence(path) as f:
        record.append_started(f, run_id="r1", scenario="s", approval="A-1", cap=1.0)
        record.append_final(f, {"run_id": "r1", "scenario": "s", "cost_usd": 0.1})
        record.append_final(f, {"run_id": "r2", "scenario": "other", "cost_usd": 0.2})
        record.append_final(f, {"run_id": "r3", "scenario": "s", "cost_usd": 0.3})
    assert [r["run_id"] for r in record.finals(path, "s")] == ["r1", "r3"]
    assert record.finals(tmp_path / "none.jsonl", "s") == []


def test_baseline_file_in_the_scenario_folder_does_not_move_the_hash(tmp_path):
    folder = _tree(tmp_path)
    before = record.covers_hash(tmp_path, ["alpha"], folder)
    (folder / "baseline.json").write_text("{}")
    assert record.covers_hash(tmp_path, ["alpha"], folder) == before
    (folder / "expected.md").write_text("changed")
    assert record.covers_hash(tmp_path, ["alpha"], folder) != before


def test_spent_of_a_missing_file_is_zero(tmp_path):
    assert record.spent(tmp_path / "none.jsonl", "A-1") == 0.0
    assert record.runs_used(tmp_path / "none.jsonl", "A-1") == 0
