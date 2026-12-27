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
    assert decision, decision
    assert _asks_date_and_words(decision[0]), decision
    assert "tasks.md" in text
    assert "R-0012" in text


BRIEF_FIELDS = (
    "Model",
    "Type",
    "Goal",
    "Decision",
    "Folders owned",
    "Forbidden",
    "Rules",
    "Opponents",
    "Deferral notes and todos",
    "Checks",
    "Report",
)


def _field(text, name):
    found = re.findall(rf"^- \*\*{re.escape(name)}:\*\*.*(?:\n  .*)*", text, re.M)
    assert len(found) == 1, f"field {name!r}: {found}"
    return " ".join(found[0].split())


def test_cluster_brief_quotes_the_decision():
    text = _text("cluster-brief.md")
    for name in BRIEF_FIELDS:
        _field(text, name)
    assert _asks_date_and_words(_field(text, "Decision"))


def test_cluster_brief_forbids_shared_files():
    forbidden = _field(_text("cluster-brief.md"), "Forbidden")
    for item in (
        "`openspec/roadmap.yaml`",
        "`CHANGELOG.md`",
        "`skills/`",
        "`agents/`",
        "`tests/`",
        "commits",
    ):
        assert item in forbidden, item


def test_cluster_record_quotes_the_decision():
    text = _text("cluster-record.md")
    for name in ("Members", "Main", "Absorbed", "Deferred", "Overlaps by kind", "Facts rows cited"):
        _field(text, name)
    moves = [line for line in text.splitlines() if line.startswith("|") and "<move>" in line]
    assert moves, moves
    assert all(_asks_date_and_words(line) for line in moves), moves
