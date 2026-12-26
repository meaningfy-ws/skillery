"""The trigger-set converter (tools/trigger_cases.py): one case per query, right bounds, only the skill
under test in the plugin (evaluate-catalogue D-3, INV-4)."""

import json
import re
from pathlib import Path

import pytest
import yaml

from tools.trigger_cases import build

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "test-strategy"
TRIGGERS = ROOT / "tests" / "evals" / "triggers" / "test-strategy.json"


def _front(text: str) -> dict:
    return yaml.safe_load(text.split("---")[1])


def test_one_case_per_query_with_should_and_near_miss_bounds(tmp_path):
    queries = json.loads(TRIGGERS.read_text())
    n = build(SKILL, TRIGGERS, tmp_path / "p")

    cases = sorted((tmp_path / "p" / "evals").iterdir())
    assert n == len(queries) == len(cases)
    for case, q in zip(cases, queries, strict=False):
        grader = _front((case / "graders" / "fired.md").read_text())
        assert grader["type"] == "tool_used"
        assert grader["tool"] == "Skill"
        if q["should_trigger"]:
            assert case.name.endswith("should")
            assert grader["min"] == 1
            assert "max" not in grader
        else:
            assert case.name.endswith("nearmiss")
            assert grader["min"] == 0
            assert grader["max"] == 0
        assert q["query"] in (case / "prompt.md").read_text()


def test_grader_matches_bare_and_namespaced_skill_only(tmp_path):
    build(SKILL, TRIGGERS, tmp_path / "p")
    case = next((tmp_path / "p" / "evals").iterdir())
    pattern = _front((case / "graders" / "fired.md").read_text())["input_match"]

    assert re.search(pattern, '{"skill": "test-strategy"}')
    assert re.search(pattern, '{"skill": "meaningfy-core:test-strategy"}')
    assert not re.search(pattern, '{"skill": "test-suite-care"}')


def test_plugin_holds_only_the_skill_under_test(tmp_path):
    build(SKILL, TRIGGERS, tmp_path / "p")

    assert [p.name for p in (tmp_path / "p" / "skills").iterdir()] == ["test-strategy"]
    assert json.loads((tmp_path / "p" / ".claude-plugin" / "plugin.json").read_text())["name"]


def test_refuses_to_delete_a_foreign_non_empty_folder(tmp_path):
    (tmp_path / "keep.txt").write_text("mine")

    with pytest.raises(ValueError):
        build(SKILL, TRIGGERS, tmp_path)
    assert (tmp_path / "keep.txt").exists()
    build(SKILL, TRIGGERS, tmp_path / "p")
    build(SKILL, TRIGGERS, tmp_path / "p")  # a previous output is replaced


def test_candidate_description_replaces_only_the_copy(tmp_path):
    original = (SKILL / "SKILL.md").read_text()
    build(SKILL, TRIGGERS, tmp_path / "p", description='Use when: "quoted" text')

    copy = (tmp_path / "p" / "skills" / "test-strategy" / "SKILL.md").read_text()
    assert _front(copy)["description"] == 'Use when: "quoted" text'
    assert (SKILL / "SKILL.md").read_text() == original
