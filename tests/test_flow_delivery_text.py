"""Text invariants of flow-delivery (openspec/changes/archive/2026-12-13-flow-delivery, design.md Invariants).

INV-1: no live text says a stage merge ends the session or that the next stage starts in a fresh
session. INV-2: task-size numbers appear in the skills only as the three key names, and the keys
exist in guardrails' session thresholds.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OLD_RULE_PHRASES = (
    "the same session goes on",
    "an offered compaction on the hand-over note",
    "the same session closes the epic",
    "conflicts with session hygiene",
)

TASK_SIZE_KEYS = ("task_max_files", "task_target_minutes", "task_target_tool_calls")
THRESHOLDS = ROOT / "skills" / "guardrails" / "assets" / "session-thresholds.json"


def _live_text_files():
    for top in ("skills", "agents", "docs", "tests/features"):
        for path in sorted((ROOT / top).rglob("*")):
            if path.is_file() and path.suffix in {".md", ".adoc", ".feature"}:
                yield path


def test_no_compaction_at_stage_merge():
    hits = []
    for path in _live_text_files():
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            lowered = line.lower()
            for phrase in OLD_RULE_PHRASES:
                if phrase in lowered:
                    hits.append(f"{path.relative_to(ROOT)}:{number}: {phrase!r}")
    assert not hits, "a text still puts a compaction at a stage merge (INV-1):\n" + "\n".join(hits)


def test_task_size_keys():
    thresholds = json.loads(THRESHOLDS.read_text(encoding="utf-8"))
    missing = [key for key in TASK_SIZE_KEYS if not isinstance(thresholds.get(key), int)]
    assert not missing, f"session-thresholds.json lacks the task-size keys (INV-2): {missing}"

    numbers = re.compile(
        r"\b(at most|more than|past|over)\s+\d+\s+(files|minutes|tool calls)\b", re.I
    )
    hits = []
    for skill in ("epic-planning", "epic-delivery"):
        for path in sorted((ROOT / "skills" / skill).rglob("*.md")):
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if numbers.search(line):
                    hits.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
    assert not hits, (
        "a task-size number is written in prose, not as its key (INV-2):\n" + "\n".join(hits)
    )

    named = {
        key
        for skill in ("epic-planning", "epic-delivery")
        for path in (ROOT / "skills" / skill).rglob("*.md")
        for key in TASK_SIZE_KEYS
        if key in path.read_text(encoding="utf-8")
    }
    assert named == set(TASK_SIZE_KEYS), (
        f"keys not named in the skills (INV-2): {set(TASK_SIZE_KEYS) - named}"
    )


def _section(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def test_prepare_names_setup_check():
    """conformance-and-drift D-7: Prepare runs `check-setup`, asks nobody, and the ledger has its row."""
    text = (ROOT / "skills" / "epic-delivery" / "references" / "stage-loop.md").read_text(
        encoding="utf-8"
    )
    prepare = _section(text, "1. **Prepare.**", "\n2. **")
    assert "check-setup" in prepare, "Prepare does not name the setup check"
    assert "QUALITY_VERSION" in prepare, "Prepare does not name the pin that re-runs it"
    assert "asking nobody" in prepare, "Prepare lets the lead ask about drift"
    assert "| Setup check |" in text, "the check ledger has no Setup check row"


def test_an_unmet_item_is_settled_without_a_question():
    """#512: spec epic-delivery, "Late and unmet items are fixed once"."""
    text = (ROOT / "skills" / "stage-check" / "SKILL.md").read_text(encoding="utf-8")
    report = " ".join(_section(text, "## Report", "\n## ").split())
    assert "question" not in report
    assert "A fail names each unmet item; the lead settles it once, asking nobody" in report


def test_the_implementer_adds_the_planned_scenarios():
    """#700: spec epic-delivery; the agent agrees with the *Scenarios* brief rule."""
    text = " ".join((ROOT / "agents" / "implementer.md").read_text(encoding="utf-8").split())
    side_effects = _section(text, "**Side effects:**", "**Refuses:**")
    refuses = _section(text, "**Refuses:**", "**Stop:**")
    assert "adds the scenarios its brief names to the `.feature` files" in side_effects
    assert "changing an existing scenario in a `.feature` file" in refuses
    assert "or `.feature` files" not in refuses


def test_checker_reads_profile_lines():
    """conformance-and-drift D-7: the checker reads the lines of `check_profile.py` as evidence."""
    text = (ROOT / "skills" / "stage-check" / "SKILL.md").read_text(encoding="utf-8")
    check = _section(text, "## Check", "\n## ")
    assert "scripts/quality/check_profile.py" in check, (
        "the checker does not read the profile check"
    )
