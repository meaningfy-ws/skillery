"""The portfolio review's templates carry the owner's decision (INV-5, D-10).

No merge, deferral or re-shape without a recorded owner decision: each template that records or
briefs one asks for its date and the owner's own words.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "skills/epic-portfolio-review/assets/templates"


def _text(name):
    return (TEMPLATES / name).read_text(encoding="utf-8")


def _asks_date_and_words(line):
    return "<date>" in line and "<owner's words>" in line


def test_deferral_note_requires_the_decision():
    text = _text("deferral-note.md")
    assert re.search(r"^DEFERRED <date> by owner decision: merged into <main>", text, re.M)
    decision = [line for line in text.splitlines() if line.startswith("decision:")]
    assert decision and _asks_date_and_words(decision[0]), decision
    assert "tasks.md" in text and "R-0012" in text
