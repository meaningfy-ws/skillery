"""The house commit style (#408): `type: summary`, no brackets in a title, no AI attribution."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/meaningfy-git-workflow/SKILL.md"
CONTRIBUTING = ROOT / "skills/project-setup/assets/templates/project/CONTRIBUTING.md.tmpl"
SCOPED = re.compile(r"\b(?:type|feat|fix|docs|chore|refactor|test|ci|build|perf)\([^)\s]+\)!?:")


def _flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


@pytest.mark.parametrize("path", [SKILL, CONTRIBUTING], ids=["skill", "contributing template"])
def test_no_example_or_rule_asks_for_a_scope_or_a_wip_title(path):
    text = _flat(path)
    assert not SCOPED.findall(text)
    assert "[WIP]" not in text


def test_the_skill_bans_ai_attribution_by_its_three_forms():
    rule = _flat(SKILL).split("**No AI attribution**", 1)[1][:300]
    for form in ("`Co-Authored-By`", "Generated with", "session link"):
        assert form in rule


def test_unfinished_work_is_marked_in_the_description_or_a_label():
    section = _flat(SKILL).split("## Free-tier GitHub constraints", 1)[1].split(" ## ", 1)[0]
    assert "description or a label" in section
    assert "never in the title" in section


def test_skip_ci_goes_in_the_body():
    assert "`[skip ci]` in its body" in _flat(SKILL)
