"""Text invariants of a delivery's start, its briefs and its close: a repository a roadmap lead already covers
(#723), scenarios a builder may write (#700), and the acceptance an owner gives in advance (#707)."""

from pathlib import Path

REFS = Path(__file__).resolve().parent.parent / "skills/epic-delivery/references"


def _part(page: str, start: str, end: str) -> str:
    flat = " ".join((REFS / page).read_text(encoding="utf-8").split())
    return flat.split(start, 1)[1].split(end, 1)[0]


def _holds(part: str, *phrases: str) -> None:
    for phrase in phrases:
        assert phrase in part, phrase


def test_an_interactive_session_looks_for_a_roadmap_lead_before_it_claims():
    _holds(
        _part("stage-loop.md", "1. **Prepare.**", "**Claim first.**"),
        "interactive session",
        "`orca automations list --json`",
        "`crontab -l`",
        "`AGENTS.md`",
        "Act as the roadmap lead",
        "`orca automations run <id>`",
        "lead it here",
    )


def test_the_end_of_a_stage_names_the_roadmap_lead_where_one_runs():
    _holds(
        _part("stage-loop.md", "6. **Merge.**", "## The close"),
        "the roadmap lead takes the next stage",
    )


def test_a_builder_adds_the_scenarios_the_plan_lists_and_changes_none():
    _holds(
        _part("team-and-briefs.md", "**Scenarios.**", "**Worktrees.**"),
        "the PLAN lists",
        "`.feature`",
        "step definitions",
        "never changes an existing scenario",
        "spec divergence",
    )


def test_a_standing_acceptance_is_the_owners_for_one_epic_and_needs_every_criterion():
    _holds(
        _part("stage-loop.md", "- **Standing acceptance**", "- **`reject <id>: …`**"),
        "off unless the owner",
        "one EPIC",
        "`<date> · standing acceptance · on · <the owner's words>`",
        "every criterion",
        "not run",
        "`evidence/acceptance.md`",
        "waits for the owner",
    )
    _holds(
        _part("roadmap-lead.md", "- `accept <id>`", "- `reject <id>: <text>`"),
        "standing acceptance",
    )
