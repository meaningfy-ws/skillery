"""The checks accept a change made in one pull request (docs/modules/ROOT/pages/development/index.adoc §3):
with no change folder, and with a note that is written straight into the archive and has no other file."""

import shutil
from pathlib import Path

import pytest

from tools.pr_trace import missing_traces
from tools.repo_lint.checks import plan_shape
from tools.roadmap import derive

ROOT = Path(__file__).resolve().parent.parent
NOTE = "openspec/changes/archive/2026-12-30-new-skill/proposal.md"


@pytest.fixture(params=[False, True], ids=["no note", "note"])
def repo(tmp_path, request):
    for rel in (
        plan_shape.CHANGE_BUDGETS_FILE,
        "skills/epic-planning/references/plan-shapes.md",
    ):
        (tmp_path / rel).parent.mkdir(parents=True)
        shutil.copy(ROOT / rel, tmp_path / rel)
    (tmp_path / "openspec/changes").mkdir(parents=True)
    if request.param:
        note = tmp_path / NOTE
        note.parent.mkdir(parents=True)
        note.write_text("# A new skill\n\n## Why\n\nIt is missing.\n", encoding="utf-8")
    return tmp_path


def test_the_spine_checks_ask_for_no_plan_and_no_roadmap_row(repo):
    found = derive.changes(repo)
    assert found.errors == []
    assert derive.listing_errors({"initiatives": []}, found) == []
    for check in ("change_budget", "change_budget_note", "plan_lint", "shape_kind"):
        assert getattr(plan_shape, check)(repo).findings == [], check


def test_pr_trace_asks_only_for_the_note_the_pull_request_holds():
    changed = ["skills/x/SKILL.md", "openspec/specs/x/spec.md", "CHANGELOG.md"]
    assert missing_traces(changed, "Goal, proof and review result.") == []
    assert missing_traces([*changed, NOTE], "Goal, proof and review result.") != []
    assert missing_traces([*changed, NOTE], f"Note: `{NOTE}`") == []
