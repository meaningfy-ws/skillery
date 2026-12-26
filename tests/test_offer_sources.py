"""One citing unit for an offer, the block, stated in one place (issue #862, owner decision of 2026-12-25)."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PROTOCOL = "skills/semantic-consulting-coach/references/commercial-offerings.md"
PROPOSALS = "skills/proposal-writing/SKILL.md"
WRITER = "agents/proposal-writer.md"
UNIT = re.compile(
    r"\b(?:each|every) (?:sentence|line|cell|block|price line|header line|clause)\b|\bone for each\b",
    re.IGNORECASE,
)


def flat(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_the_protocol_asks_for_one_source_per_block():
    text = flat(PROTOCOL)
    assert "Each block that states a stage, price, duration, term, perk or count" in text
    assert "each sentence" not in text
    assert "One short source per fact" not in text


def test_no_other_text_states_the_unit():
    for path in (PROPOSALS, WRITER, "skills/decision-package/SKILL.md"):
        assert UNIT.findall(flat(path)) == [], path
    assert "*Citing*" in flat(PROPOSALS)
    assert "*Citing*" in flat(WRITER)


def test_a_missing_price_stops_a_proposal_only():
    assert "| The price is missing, for a proposal |" in flat(PROTOCOL)
    assert "a missing price returns the question and no draft" in flat(WRITER)


def test_the_next_steps_of_a_proposal_have_a_source_slot():
    template = (REPO / "skills/proposal-writing/assets/proposal-template.md").read_text(
        encoding="utf-8"
    )
    assert "(source: <package document>, reviewed <date>)" in template.split("## Next steps")[1]


def test_the_template_and_the_scenario_leave_the_unit_to_the_protocol():
    template = flat("skills/proposal-writing/assets/proposal-template.md")
    assert "ends with its source" not in template
    assert "any sentence that cannot cite one" not in flat(
        "tests/features/commercial-portfolio.feature"
    )


def test_the_price_of_a_bespoke_offer_names_the_owner():
    citing = (REPO / PROTOCOL).read_text(encoding="utf-8").split("## Citing")[1].split("\n## ")[0]
    assert "bespoke" in citing
    assert "owner" in citing


def test_a_proposal_states_what_it_read_before_the_draft():
    """A skipped reading step left a draft that cited a bare key (issue #920)."""
    workflow = flat(PROPOSALS).split("## Workflow")[1]
    gate, _ = workflow.split("1. **Confirm the paid boundary.**")
    for part in (
        "Before you write any part",
        "document read:",
        "source line:",
        "templates read:",
        "Name only what you",
    ):
        assert part in gate, part
    for opened in (
        "semantic-consulting-coach",
        "commercial-offerings",
        "proposal-template.md",
        "sow-template.md",
    ):
        assert opened in gate, opened


def test_the_pipeline_text_names_no_stage_of_the_offer_ladder():
    assert "workshop → Proof of Value" not in flat(
        "skills/sales-pipeline-custody/assets/pipelines.yaml"
    )
