"""Text invariants of the acceptance of an EPIC: where the material of its runs is kept, what is checked
before them, who counts them (#921, #922, #923), and what `reject` does to an open stage PR (#924)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = "skills/epic-delivery/SKILL.md"
RUNS = "skills/epic-delivery/references/acceptance-runs.md"
DEMO = "skills/epic-delivery/references/verification-validation.md"
STAGE_LOOP = "skills/epic-delivery/references/stage-loop.md"
ROADMAP_LEAD = "skills/epic-delivery/references/roadmap-lead.md"
WORKFLOW = "skills/epic-delivery/assets/workflows/epic-delivery.workflow.json"


def _flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


def _part(rel: str, start: str, end: str) -> str:
    return _flat(rel).split(start, 1)[1].split(end, 1)[0]


def test_the_skill_and_the_demo_point_to_the_page_on_runs():
    assert "references/acceptance-runs.md" in _flat(SKILL)
    assert "(acceptance-runs.md)" in _part(DEMO, "## Acceptance demo", "## Validation review")


def test_run_material_has_a_stable_place_until_the_verdict():
    part = _part(RUNS, "## Where the material is kept", "## ")
    for phrase in (
        "${XDG_STATE_HOME:-~/.local/state}/skillery/acceptance/<repository>/<change-id>/",
        "never in a chat scratch folder or the system's temporary folder",
        "until the developer's verdict",
    ):
        assert phrase in part, phrase


def test_an_unreadable_installation_stops_the_runs():
    part = _part(RUNS, "## Before the first run", "## ")
    for phrase in (
        "the same settings as the runs",
        "does not search",
        "no run starts",
        "without this check is not counted",
    ):
        assert phrase in part, phrase


def test_the_builder_of_a_fix_does_not_count_the_runs():
    part = _flat(RUNS).split("## Who counts", 1)[1]
    for phrase in (
        "written in the folder before the first run",
        "fresh read-only subagent",
        "neither built what is tested, a fix included, nor ran the runs",
        "not the builder's result",
        "self-count, not counted",
    ):
        assert phrase in part, phrase


def test_reject_keeps_an_open_stage_pr_as_a_draft():
    close = _part(STAGE_LOOP, "- **`reject <id>: …`**", "- **Docs stage.**")
    prompt = _part(ROADMAP_LEAD, "- `reject <id>: <text>`", "The bot's own prompt")
    for text in (close, prompt):
        assert "draft" in text
        assert "builds the fix on it" in text
    for phrase in (
        "before the acceptance report",
        "`gh pr ready --undo`",
        "clears `## Open`",
        "no second PR",
        "marked ready just before the merge command",
    ):
        assert phrase in close, phrase


def test_a_rejection_is_logged_in_one_place():
    phases = {
        p["id"]: p for p in json.loads((ROOT / WORKFLOW).read_text(encoding="utf-8"))["phases"]
    }
    assert "evidence/decisions-log.md" in phases["accept"]["criteria"]["fails"]
    lifecycle = _flat("docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc")
    assert "rejected: a decision in design.md" not in lifecycle
