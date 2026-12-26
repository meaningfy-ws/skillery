"""Text invariants of the lean gate (lean-shaping-planning D-4, DEC-4, DEC-5; tasks 2.1 to 2.5).

The checklist holds 14 items in at most 4,096 bytes and is the only file that states the count;
`plan-attacker` reports a *Surplus* list.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKLIST = ROOT / "skills" / "clarity-gate" / "references" / "clarity-gate-checklist.md"
OLD_COUNT = "1" + "3"  # built in two parts so the task's own grep does not list this file
COUNT_PATTERN = re.compile(rf"{OLD_COUNT}[- ]item|{OLD_COUNT} items|Tick {OLD_COUNT}")
SKIP_DIRS = {"openspec", "bundles", ".git", ".venv", "node_modules", ".gates", ".worktrees"}


def _text(*parts: str) -> str:
    return ROOT.joinpath(*parts).read_text(encoding="utf-8")


def test_checklist_is_within_budget_and_states_fourteen():
    text = CHECKLIST.read_text(encoding="utf-8")
    assert len(text.encode("utf-8")) <= 4096
    assert "Tick 14 items" in text


def test_item_fourteen_asks_necessity():
    text = _text("skills", "clarity-gate", "references", "clarity-gate-checklist.md")
    match = re.search(r"^14\. \*\*Necessary\*\*: (.+)$", text, re.MULTILINE)
    assert match, "item 14 Necessary is missing"
    for word in ("seed", "DEC-", "scenario", "failure case", "gap"):
        assert word in match.group(1), f"item 14 lacks {word!r}"


def test_items_twelve_and_ten_tightened():
    text = CHECKLIST.read_text(encoding="utf-8")
    item12 = re.search(r"^12\. .+$", text, re.MULTILINE).group(0)
    assert "`D-n` or `DEC-n`" in item12
    item10 = re.search(r"^10\. .+$", text, re.MULTILINE).group(0)
    assert "`none`" in item10
    assert "no reason" in item10


def test_rows_by_appetite_replace_the_minimums():
    text = CHECKLIST.read_text(encoding="utf-8")
    assert "## Rows by appetite" in text
    assert "Minimums by appetite" not in text
    assert "one-line reason" in text
    assert "change-budgets.json" in text
    assert "| TINY |" not in text, "the minimum counts table is gone"


def test_only_the_checklist_states_the_count():
    hits = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix not in {".md", ".adoc", ".yaml", ".yml", ".json"}:
            continue
        if SKIP_DIRS & set(path.relative_to(ROOT).parts):
            continue
        if path.name == "catalogue-map.adoc":
            continue  # generated from descriptions; checked through them
        for number, line in enumerate(
            path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1
        ):
            if COUNT_PATTERN.search(line):
                hits.append(f"{path.relative_to(ROOT)}:{number}")
    assert not hits, hits
    inventory = _text("architecture", "modules", "architecture", "pages", "catalogue-map.adoc")
    assert not COUNT_PATTERN.search(inventory)


def test_gate_runner_names_no_count():
    text = _text("agents", "gate-runner.md")
    assert not re.search(r"\b1[34][- ]item|out of 1[34] items", text)
    feature = _text("tests", "features", "agents", "gate-runner.feature")
    assert "names no item count" in feature


def test_plan_attacker_lists_surplus():
    text = _text("agents", "plan-attacker.md")
    assert "Surplus" in text
    feature = _text("tests", "features", "agents", "plan-attacker.feature")
    assert "Scenario: A removable row is listed as surplus" in feature
