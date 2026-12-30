"""The design-by-contract skill keeps its size caps (INV-4) and its examples stay the spike's."""

import re
from pathlib import Path

from tools.repo_lint.lint import _prose_size

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills" / "design-by-contract"
SPIKE = REPO / "openspec/changes/archive/2026-12-21-contracts-in-code/evidence/spike-report.md"
PROSE_CAP, BODY_CAP = 8192, 6144


def test_trigger_set_is_ten_and_ten_and_never_names_the_skill():
    import json

    queries = json.loads((REPO / "tests/evals/triggers/design-by-contract.json").read_text())
    assert sum(q["should_trigger"] for q in queries) == 10
    assert sum(not q["should_trigger"] for q in queries) == 10
    assert len({q["query"] for q in queries}) == 20
    for q in queries:
        assert not re.search(r"design[\s-]*by[\s-]*contract", q["query"], re.I)


def test_design_by_contract_caps():
    body, refs = _prose_size(SKILL / "SKILL.md")
    assert body < BODY_CAP
    assert body + refs <= PROSE_CAP
    assert not (SKILL / "references").exists()


def test_rules_are_bullets_and_only_four_entries_start_with_a_backtick():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    for n in range(1, 9):
        assert re.search(rf"^- \*\*Rule {n},", text, re.M), f"Rule {n} is not a bullet"
    assert not re.search(r"^\d+\. \*\*Rule", text, re.M)
    rows = [ln for ln in text.splitlines() if ln.startswith("| `")]
    assert len(rows) == 4


def test_assets_exist_and_examples_are_the_spikes():
    forms = (SKILL / "assets" / "contract-forms.md").read_text(encoding="utf-8")
    assert all(layer in forms for layer in ("models/", "adapters/", "services/", "entrypoints/"))

    def unwrapped(text: str) -> str:
        """The text without what the formatter moves: whitespace, commas and round brackets."""
        return re.sub(r"[\s,()]", "", text)

    def blocks(path: Path) -> list[str]:
        """The Python blocks of a page, unwrapped."""
        text = path.read_text(encoding="utf-8")
        return [unwrapped(block) for block in re.findall(r"```python\n(.*?)```", text, re.S)]

    spike, examples = blocks(SPIKE), blocks(SKILL / "assets" / "examples.md")
    assert examples
    assert [block for block in examples if not any(block in held for held in spike)] == []
