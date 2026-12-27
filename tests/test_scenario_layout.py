"""A scenario is a well-formed folder (scenario-runner D-1, DEC-1, DEC-11)."""

from pathlib import Path

import pytest
import yaml

from tools.scenarios.layout import LayoutError, load_scenario

ROOT = Path(__file__).parent / "scenarios"
GOOD_SCENARIO = {
    "id": "s1",
    "entry": "meaningfy-building:epic-planning",
    "covers": ["epic-planning"],
    "bundles": ["meaningfy-building"],
    "prompt": "go",
    "max_turns": 5,
    "allowed_tools": ["Skill", "Read", "Bash(git *)"],
}
GOOD_LIMITS = {
    "roles": {"lead": "claude-opus-5-5"},
    "max_sessions": 1,
    "max_workers": 0,
    "max_review_runs": 0,
}


def make(tmp_path, scenario=None, limits=None, drop=()):
    d = tmp_path / "b" / "m" / "s1"
    (d / "input").mkdir(parents=True)
    files = {
        "expected.md": "x",
        "scenario.yaml": yaml.safe_dump(scenario or GOOD_SCENARIO),
        "limits.yaml": yaml.safe_dump(limits or GOOD_LIMITS),
        "score": "#!/bin/sh\n",
    }
    for name, text in files.items():
        if name not in drop:
            (d / name).write_text(text)
    if "score" not in drop:
        (d / "score").chmod(0o755)
    if "input" in drop:
        (d / "input").rmdir()
    return d


def test_a_good_folder_loads_with_the_default_timeout(tmp_path):
    s = load_scenario(make(tmp_path))
    assert s.id == "s1"
    assert s.timeout_s == 1800
    assert s.limits["max_sessions"] == 1


@pytest.mark.parametrize("name", ["input", "expected.md", "limits.yaml", "scenario.yaml", "score"])
def test_a_missing_file_fails_and_names_it(tmp_path, name):
    with pytest.raises(LayoutError, match=name):
        load_scenario(make(tmp_path, drop=(name,)))


def test_a_score_that_is_not_executable_fails(tmp_path):
    d = make(tmp_path)
    (d / "score").chmod(0o644)
    with pytest.raises(LayoutError, match="score"):
        load_scenario(d)


def test_a_limits_key_outside_the_four_fails_and_names_it(tmp_path):
    with pytest.raises(LayoutError, match="max_cost_usd"):
        load_scenario(make(tmp_path, limits={**GOOD_LIMITS, "max_cost_usd": 3}))


@pytest.mark.parametrize("alias", ["sonnet", "opus", "sonnet[1m]", "claude"])
def test_a_model_alias_fails_and_names_the_role(tmp_path, alias):
    with pytest.raises(LayoutError, match="lead"):
        load_scenario(make(tmp_path, limits={**GOOD_LIMITS, "roles": {"lead": alias}}))


@pytest.mark.parametrize("tools", [["Bash"], ["Read", "Bash"]])
def test_bare_bash_fails(tmp_path, tools):
    with pytest.raises(LayoutError, match="Bash"):
        load_scenario(make(tmp_path, scenario={**GOOD_SCENARIO, "allowed_tools": tools}))


def test_a_missing_scenario_key_fails(tmp_path):
    bad = {k: v for k, v in GOOD_SCENARIO.items() if k != "prompt"}
    with pytest.raises(LayoutError, match="prompt"):
        load_scenario(make(tmp_path, scenario=bad))


def test_every_scenario_folder_under_tests_scenarios_loads():
    for scenario in ROOT.glob("*/*/*/scenario.yaml"):
        load_scenario(scenario.parent)


def test_the_policy_file_holds_the_four_decided_values():
    assert yaml.safe_load((ROOT / "policy.yaml").read_text()) == {
        "margin": 0.15,
        "runs": 3,
        "score_tolerance": 0,
        "max_reruns": 2,
    }
