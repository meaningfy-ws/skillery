"""The affected check (tools/scenarios/affected.py, scenario-runner D-10, INV-4).

INV-4: a scenario is affected iff its D-7 hash differs from the baseline's, or it has no baseline;
`affected` writes nothing. One property over trees and edits, plus examples."""

import json
from pathlib import Path

import pytest

pytest.importorskip("hypothesis")  # CI installs only pyyaml, pytest, jsonschema
from hypothesis import given, settings
from hypothesis import strategies as st

from tools.scenarios import affected, baseline, compare, record

LIMITS = "roles:\n  lead: claude-opus-5-5\nmax_sessions: 1\nmax_workers: 0\nmax_review_runs: 0\n"


def make_repo(root: Path, covers=("alpha",), name="demo") -> Path:
    for skill in ("alpha", "gamma"):
        (root / "skills" / skill).mkdir(parents=True, exist_ok=True)
        (root / "skills" / skill / "SKILL.md").write_text(f"{skill} body")
        (root / "skills" / skill / "notes.md").write_text(f"{skill} notes")
        (root / "skills" / skill / "movable.md").write_text(f"{skill} movable")
    (root / "bundles" / "b").mkdir(parents=True, exist_ok=True)
    (root / "bundles" / "b" / "SKILL.md").write_text("generated")
    folder = root / "tests" / "scenarios" / "b" / "area" / name
    (folder / "input").mkdir(parents=True)
    (folder / "expected.md").write_text("e")
    (folder / "limits.yaml").write_text(LIMITS)
    (folder / "score").write_text("#!/bin/sh\necho 'score: 1'\n")
    (folder / "score").chmod(0o755)
    cover_list = ", ".join(covers)
    (folder / "scenario.yaml").write_text(
        f"id: {name}\nentry: x\ncovers: [{cover_list}]\nbundles: [b]\n"
        "prompt: go\nallowed_tools: [Read]\nmax_turns: 3\n"
    )
    return folder


def accept_baseline(root: Path, folder: Path) -> None:
    h = record.covers_hash(root, ["alpha"], folder)
    (folder / "baseline.json").write_text(json.dumps({"covers_hash": h, "medians": {"score": 1.0}}))


def ids(root: Path) -> list:
    return [a.id for a in affected.affected(root, root / "tests" / "scenarios")]


def snapshot(root: Path) -> dict:
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def test_a_scenario_with_no_baseline_is_affected_and_says_why(tmp_path):
    make_repo(tmp_path)
    found = affected.affected(tmp_path, tmp_path / "tests" / "scenarios")
    assert [(a.id, a.reason) for a in found] == [("demo", "no baseline")]


def test_a_scenario_whose_hash_matches_its_baseline_is_not_affected(tmp_path):
    accept_baseline(tmp_path, make_repo(tmp_path))
    assert ids(tmp_path) == []


def test_an_edit_in_a_covered_skill_affects_it_and_names_the_reason(tmp_path):
    accept_baseline(tmp_path, make_repo(tmp_path))
    (tmp_path / "skills" / "alpha" / "SKILL.md").write_text("changed")
    assert [
        (a.id, a.reason) for a in affected.affected(tmp_path, tmp_path / "tests" / "scenarios")
    ] == [("demo", "content differs from the baseline")]


def test_an_edit_in_an_uncovered_skill_or_in_bundles_does_not(tmp_path):
    accept_baseline(tmp_path, make_repo(tmp_path))
    (tmp_path / "skills" / "gamma" / "SKILL.md").write_text("changed")
    (tmp_path / "bundles" / "b" / "SKILL.md").write_text("regenerated")
    assert ids(tmp_path) == []


def test_two_scenarios_are_judged_separately_and_listed_in_path_order(tmp_path):
    first = make_repo(tmp_path, name="demo")
    accept_baseline(tmp_path, first)
    make_repo(tmp_path, name="other")  # no baseline
    assert ids(tmp_path) == ["other"]


def test_a_broken_layout_or_unknown_cover_is_listed_not_skipped(tmp_path):
    folder = make_repo(tmp_path, covers=("ghost",))
    (folder / "baseline.json").write_text(json.dumps({"covers_hash": "x", "medians": {}}))
    found = affected.affected(tmp_path, tmp_path / "tests" / "scenarios")
    assert [a.id for a in found] == ["demo"]
    assert "ghost" in found[0].reason
    (folder / "limits.yaml").unlink()
    found = affected.affected(tmp_path, tmp_path / "tests" / "scenarios")
    assert found[0].id == "demo"
    assert found[0].reason.startswith("layout")


def test_an_unreadable_baseline_counts_as_affected(tmp_path):
    folder = make_repo(tmp_path)
    (folder / "baseline.json").write_text("{nope")
    assert [a.reason for a in affected.affected(tmp_path, tmp_path / "tests" / "scenarios")] == [
        "baseline unreadable"
    ]


def test_the_input_folder_is_not_searched_for_scenarios(tmp_path):
    folder = make_repo(tmp_path)
    (folder / "input" / "scenario.yaml").write_text("id: trap\n")
    assert ids(tmp_path) == ["demo"]


def test_a_missing_scenarios_folder_lists_nothing(tmp_path):
    assert affected.affected(tmp_path, tmp_path / "tests" / "scenarios") == []


EDITS = [
    "cover_edit",
    "cover_add",
    "cover_delete",
    "cover_rename",
    "scenario_edit",
    "scenario_add",
    "other_skill_edit",
    "bundles_edit",
    "baseline_edit",
    "scenario_input_edit",
]
AFFECTING = {
    "cover_edit",
    "cover_add",
    "cover_delete",
    "cover_rename",
    "scenario_edit",
    "scenario_add",
    "scenario_input_edit",
}


def apply_edit(root: Path, folder: Path, kind: str, text: str) -> None:
    alpha = root / "skills" / "alpha"
    if kind == "cover_edit":
        (alpha / "SKILL.md").write_text("alpha body" + "+" + text)
    elif kind == "cover_add":
        (alpha / "new.md").write_text(text)
    elif kind == "cover_delete":
        (alpha / "notes.md").unlink()
    elif kind == "cover_rename":
        (alpha / "movable.md").rename(alpha / "renamed.md")
    else:
        _apply_other_edit(root, folder, kind, text)


def _apply_other_edit(root: Path, folder: Path, kind: str, text: str) -> None:
    if kind == "scenario_edit":
        (folder / "expected.md").write_text("e" + "+" + text)
    elif kind == "scenario_add":
        (folder / "extra.md").write_text(text)
    elif kind == "scenario_input_edit":
        (folder / "input" / "seed.md").write_text(text)
    elif kind == "other_skill_edit":
        (root / "skills" / "gamma" / "SKILL.md").write_text("gamma" + text)
    elif kind == "bundles_edit":
        (root / "bundles" / "b" / "SKILL.md").write_text("generated" + text)
    elif kind == "baseline_edit":
        data = json.loads((folder / "baseline.json").read_text())
        (folder / "baseline.json").write_text(json.dumps({**data, "medians": {"score": 0.5}}))


@settings(max_examples=60, deadline=None)
@given(edits=st.lists(st.sampled_from(EDITS), max_size=4, unique=True), text=st.text(max_size=20))
def test_property_affected_iff_a_covered_or_scenario_file_changed_and_nothing_is_written(
    tmp_path_factory, edits, text
):
    root = tmp_path_factory.mktemp("tree")
    folder = make_repo(root)
    accept_baseline(root, folder)
    for kind in edits:
        apply_edit(root, folder, kind, text + kind)  # each edit differs, so no edit is a no-op
    before = snapshot(root)
    found = ids(root)
    assert snapshot(root) == before  # `affected` writes nothing
    assert (found == ["demo"]) == bool(set(edits) & AFFECTING)
    assert found in ([], ["demo"])


def test_affected_agrees_with_compare_on_what_the_baseline_is(tmp_path):
    """The same baseline file `accept` writes is the one `affected` reads."""
    folder = make_repo(tmp_path)
    rec = {
        "kind": "final",
        "covers_hash": record.covers_hash(tmp_path, ["alpha"], folder),
        "status": "ok",
        "score": 1.0,
        "cost_usd": 0.1,
        "models": {"lead": "m"},
        "cli": "1",
        "sessions": 1,
        "workers": 0,
        "review_runs": 0,
    }
    policy = compare.Policy(0.15, 3, 0.0, 2)
    verdict = compare.compare(
        "demo",
        [rec] * 3,
        None,
        policy,
        rec["covers_hash"],
        {"max_sessions": 1, "max_workers": 0, "max_review_runs": 0},
    )
    baseline.accept(folder, "demo", verdict, rec["covers_hash"])
    assert ids(tmp_path) == []
