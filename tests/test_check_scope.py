"""What a check covers: the rule has one home (test-strategy) and each skill that applies it says how."""
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parent.parent / "skills"

APPLIED = [
    ("test-strategy/SKILL.md", "### What a pass covers"),
    ("test-strategy/SKILL.md", "`references/check-scope.md`"),
    ("test-strategy/references/check-scope.md", "## Tuned against a sample"),
    ("test-strategy/references/check-scope.md", "## Compared with a reference"),
    ("test-strategy/references/check-scope.md", "## Per activity"),
    ("guardrails/references/subagent-reports.md", "\nSubstituted: "),
    ("epic-delivery/assets/templates/builder-brief.md", "\n**Source:** "),
    ("epic-delivery/references/team-and-briefs.md", "compare the two on small generated inputs"),
    ("stage-check/SKILL.md", "the mechanism asked for"),
    ("epic-planning/SKILL.md", "what must not be used to reach it"),
    ("formal-reasoning/SKILL.md", "Reporting `PASS` as \"the policy is consistent\""),
    ("linkml-engineering/SKILL.md", "Trusting a regenerated golden file"),
]


@pytest.mark.parametrize(("path", "text"), APPLIED, ids=[f"{p}:{t.strip()[:24]}" for p, t in APPLIED])
def test_each_skill_applies_the_scope_of_a_check(path, text):
    file = SKILLS / path
    assert file.is_file(), f"{path} is missing"
    assert text in file.read_text(encoding="utf-8"), f"{path} lost: {text!r}"
