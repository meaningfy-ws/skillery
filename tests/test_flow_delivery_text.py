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
    "between stages, a fresh session",
    "session ends after the merge",
    "session ends, no compaction",
    "next starts fresh",
    "next stage starts in a fresh session",
    "next session starts from its prompt",
    "ends the session after the merge",
    "instead of compacting",
)

# navigator.md is the follow-up's (flow-delivery D-10, DEC-9): workflow-engine owns it.
EXEMPT = {ROOT / "docs" / "environment" / "navigator.md"}

TASK_SIZE_KEYS = ("task_max_files", "task_target_minutes", "task_target_tool_calls")
THRESHOLDS = ROOT / "skills" / "guardrails" / "assets" / "session-thresholds.json"


def _live_text_files():
    for top in ("skills", "agents", "docs", "tests/features"):
        for path in sorted((ROOT / top).rglob("*")):
            if path.is_file() and path.suffix in {".md", ".feature"} and path not in EXEMPT:
                yield path


def test_no_fresh_session_between_stages():
    hits = []
    for path in _live_text_files():
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            lowered = line.lower()
            for phrase in OLD_RULE_PHRASES:
                if phrase in lowered:
                    hits.append(f"{path.relative_to(ROOT)}:{number}: {phrase!r}")
    assert not hits, "a stage merge still ends the session (INV-1):\n" + "\n".join(hits)


def test_task_size_keys():
    thresholds = json.loads(THRESHOLDS.read_text(encoding="utf-8"))
    missing = [key for key in TASK_SIZE_KEYS if not isinstance(thresholds.get(key), int)]
    assert not missing, f"session-thresholds.json lacks the task-size keys (INV-2): {missing}"

    numbers = re.compile(r"\b(at most|more than|past|over)\s+\d+\s+(files|minutes|tool calls)\b", re.I)
    hits = []
    for skill in ("epic-planning", "epic-delivery"):
        for path in sorted((ROOT / "skills" / skill).rglob("*.md")):
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if numbers.search(line):
                    hits.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
    assert not hits, "a task-size number is written in prose, not as its key (INV-2):\n" + "\n".join(hits)

    named = {
        key
        for skill in ("epic-planning", "epic-delivery")
        for path in (ROOT / "skills" / skill).rglob("*.md")
        for key in TASK_SIZE_KEYS
        if key in path.read_text(encoding="utf-8")
    }
    assert named == set(TASK_SIZE_KEYS), f"keys not named in the skills (INV-2): {set(TASK_SIZE_KEYS) - named}"
