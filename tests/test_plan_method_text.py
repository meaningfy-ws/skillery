"""Text invariants of the planning method: a PLAN is scored once and then only its gaps are checked,
and no PLAN is written before the EPIC it starts after is archived (P-0017)."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = "skills/epic-planning/SKILL.md"
INITIATIVE = "skills/epic-planning/references/initiative.md"
CHECKLIST = "skills/clarity-gate/references/clarity-gate-checklist.md"
PLANNER = "agents/epic-planner.md"
WORKFLOW = "skills/epic-planning/assets/workflows/epic-shaping.workflow.json"
# Files that state the gate's rule, or hand it to an agent.
GATE_FILES = (
    SKILL,
    INITIATIVE,
    CHECKLIST,
    PLANNER,
    WORKFLOW,
    "skills/clarity-gate/SKILL.md",
    "agents/gate-runner.md",
    "skills/epic-portfolio-review/assets/templates/cluster-brief.md",
    "skills/epic-delivery/references/stage-loop.md",
    "skills/test-strategy/references/inventory.md",
    "openspec/specs/epic-shape/spec.md",
    "openspec/specs/role-inventory/spec.md",
    "openspec/specs/subagent-dispatch/spec.md",
    "tests/features/epic-delivery.feature",
    "tests/features/agents/epic-planner.feature",
    "tests/features/agents/gate-runner.feature",
)
SECOND_SCORE = re.compile(
    r"gate[- ]run[- ]2|\brun 2\b|second clarity-gate run|second run reading|both gate runs"
    r"|gate runs at most twice|at most (?:two|2) runs|re-score",
    re.IGNORECASE,
)


def _flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


def test_no_file_asks_for_a_second_scored_run():
    hits = [f"{rel}: {m.group(0)}" for rel in GATE_FILES for m in SECOND_SCORE.finditer(_flat(rel))]
    for rule in sorted((ROOT / "docs" / "rules").glob("*.md")):
        text = rule.read_text(encoding="utf-8")
        if "status: active" in text and SECOND_SCORE.search(text):
            hits.append(rule.name)
    assert not hits, hits


def test_the_gate_states_the_gap_check_and_its_log_line():
    assert "*Scored once*" in _flat(SKILL)
    text = _flat("skills/clarity-gate/SKILL.md")
    for phrase in (
        "scored once",
        "no new score",
        "gap check of <score>/10",
        "change check of <score>/10",
        "`Accepted gaps: <gap> (DEC-<n>)`",
        "**large** when it adds, drops or changes a `DEC-` of `proposal.md`",
    ):
        assert phrase in text, phrase


def test_no_plan_before_the_predecessor_is_archived():
    text = _flat(SKILL)
    rule = "No PLAN before the EPIC it starts after is archived."
    assert "skip_specs: true" in text
    assert text.index(rule) < text.index("**Derive the PLAN**")
    assert "once every PLAN is gated, except those that wait for an archive" in _flat(INITIATIVE)
    assert "waits until the EPIC it starts after is archived" in _flat(PLANNER)
    phases = {
        p["id"]: p for p in json.loads((ROOT / WORKFLOW).read_text(encoding="utf-8"))["phases"]
    }
    assert "not archived" in phases["design"]["criteria"]["fails"]


def test_the_skill_does_not_contradict_itself():
    skill, checklist, planner = _flat(SKILL), _flat(CHECKLIST), _flat(PLANNER)
    assert "the roadmap lead or the owner merges it once gated and marked ready" in skill, (
        "never a proposal alone"
    )
    assert "Shaping end: commit" not in skill, "the owner commits, not the planner"
    assert "#anchor" not in checklist
    assert "deep links only" not in checklist
    assert "usual count" not in checklist
    effects = planner[planner.index("**Side effects:**") : planner.index("**Refuses:**")]
    assert "at LARGE and above, or when asked, dispatches the plan attack" in effects


def test_the_writing_rules_ask_for_readable_plans():
    shapes, skill = _flat("skills/epic-planning/references/plan-shapes.md"), _flat(SKILL)
    assert "## Five writing rules" in shapes
    assert "five writing rules" in skill
    order = "first the problem (what we solve and why it matters), then the choice, stated alone, then its reasons"
    assert order in shapes, "one order: the problem comes first (the owner, 2026-12-25)"
    assert "State the choice alone in the first sentence." not in shapes
    assert "problem, decision, consequence" not in shapes
    proposal = _flat("skills/project-setup/assets/openspec-schema/meaningfy/templates/proposal.md")
    assert "why it matters (how relevant or significant it is)" in proposal
    assert "5. Name the thing." in shapes
    assert "say what it proves" in shapes
    template = "skills/project-setup/assets/openspec-schema/meaningfy/templates/tasks.md"
    for text in (shapes, _flat(template)):
        assert "numbered when there is more than one, each starting with a verb" in text
    assert "**No fluff, and readable**" in _flat(CHECKLIST)


def test_four_sections_left_the_plan():
    templates = ROOT / "skills/project-setup/assets/openspec-schema/meaningfy/templates"
    plan = "".join(
        (templates / name).read_text(encoding="utf-8")
        for name in ("proposal.md", "design.md", "tasks.md")
    )
    for heading in ("## Roadmap", "## Goals / Non-Goals", "### Anti-patterns", "## Rabbit-holes"):
        assert heading not in plan, heading
    assert "## No-gos" in plan
    assert "## Risks / Trade-offs" in plan
    assert "**Traps placed**" in _flat(CHECKLIST)
    assert "anti-pattern" not in _flat(CHECKLIST).lower()
    assert "Rabbit-holes" not in _flat(SKILL)
    assert "roadmap)" not in _flat(SKILL)


def test_the_senior_developer_questions_are_required_with_a_recorded_answer():
    templates = "skills/project-setup/assets/openspec-schema/meaningfy/templates/"
    assert "Read `references/need-test.md` before an EPIC is written" in _flat(
        "skills/living-specification/SKILL.md"
    )
    living = _flat("skills/living-specification/references/need-test.md")
    for question in (
        "already implemented",
        "really needed",
        "to extend or align with",
        "smallest change",
    ):
        assert question in living, question
    assert "`need: " in living
    assert "from the repository itself" in living
    assert "`need:` and `fit:` lines" in _flat("skills/epic-planning/references/seed-intake.md")
    assert "**Extends:**" in _flat(templates + "proposal.md")
    for text in (
        _flat("skills/epic-planning/references/plan-shapes.md"),
        _flat(templates + "tasks.md"),
    ):
        assert "Reuses:" in text
        assert "new, because" in text
    assert "an existing implementation or abstraction it missed" in _flat(SKILL)
    assert "a missing `need:` (`inputs/qa.md`) or `Reuses:` line" in _flat(CHECKLIST)
    assert "or a missing `need:` or `Reuses:` line" in _flat(SKILL)
    assert "or a missing `need:` or `Reuses:` line" in _flat("agents/plan-attacker.md")
    brief = _flat("skills/epic-delivery/assets/templates/builder-brief.md")
    assert "**Reuse:**" in brief
    assert "new code only where none fits" in brief
    assert "new code only where none fits" in _flat("agents/implementer.md")
    assert "an existing implementation or abstraction the PLAN missed" in _flat(
        "agents/plan-attacker.md"
    )
    review = _flat("skills/meaningfy-code-review/SKILL.md")
    assert (
        "a new abstraction or a duplicate where an existing one would have served is a finding"
        in review
    )


def test_a_tiny_plan_gets_one_unscored_pass():
    skill, gate = _flat(SKILL), _flat("skills/clarity-gate/SKILL.md")
    assert "At `TINY`, skip this check" in skill
    assert "one unscored pass over the checklist" in skill
    assert "one unscored pass over the checklist" in gate
    assert "`run 1, <date>, unscored: <held> of 14 items hold, pass|fail`" in gate


def test_the_initiative_section_is_read_on_demand():
    skill = _flat(SKILL)
    assert "### The shaping session" not in skill
    assert re.search(r"Read `references/initiative\.md` when", skill)
