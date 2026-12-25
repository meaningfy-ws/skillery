"""Text invariant of the development method: a fixed behaviour failure leaves a committed test case that
no change runs by itself (#920)."""

from pathlib import Path

METHOD = Path(__file__).resolve().parent.parent / "docs/modules/ROOT/pages/development/index.adoc"


def _part(start: str, end: str) -> str:
    text = " ".join(METHOD.read_text(encoding="utf-8").split())
    return text.split(start, 1)[1].split(end, 1)[0]


def test_a_fixed_behaviour_failure_leaves_a_committed_case():
    rule = _part("* *A fixed behaviour failure leaves a repeatable case.*", "* *Triage weekly")
    for phrase in ("committed", "tests/evals/<bundle>/<case>/", "the prompt that failed", "never on every change",
                   "placeholders"):
        assert phrase in rule, phrase


def test_the_definition_of_done_asks_for_the_case():
    assert "A fixed behaviour failure has its committed case" in _part("== 9. Definition of Done", "* [ ] EPIC:")
