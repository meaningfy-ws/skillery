"""Text of the fixes of the change head-to-tail-flow, compared with whitespace collapsed."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DISCOVERY = "skills/product-discovery/SKILL.md"


def _collapsed(path):
    return " ".join((ROOT / path).read_text(encoding="utf-8").split())


def test_a_told_topic_is_not_asked_in_the_round():
    text = _collapsed(DISCOVERY)

    assert (
        "send one message, asked and worded as `live-conversation` says, with only what neither they "
        "nor the person's messages so far answer (a told topic, or half of one, goes into the "
        "read-back as a claim):"
    ) in text
    assert "with only what they do not answer" not in text


def test_a_confirmed_claim_is_not_asked_again_before_the_fate_question():
    text = _collapsed(DISCOVERY)

    assert (
        "1. Show what each row records (screen row, use case text, ADR text) as "
        "`living-specification`'s *Read-back* says. A row whose content the read-back or an accepted "
        "screen, with the choices made on it, confirmed is agreed: do not ask about it again. Ask only "
        "about what a text says that neither confirmed, in the same message as step 2's question. "
        "Their answer to the message that shows the rows counts as the reading."
    ) in text
    assert "note which rows they read and agree with" not in text
