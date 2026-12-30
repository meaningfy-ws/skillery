"""The workflow schema (skills/guardrails/assets/schemas/workflow.schema.yaml) against the shape
cases shared with navigator's validator, the default files and the repository overrides.

The schema is YAML, read only here (PyYAML, then jsonschema). Navigator never reads it: its
validator is pinned to the schema by the two JSON fixtures (design D-4; INV-1, INV-5)."""

import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

REPO = Path(__file__).resolve().parents[1]
SCHEMA_PATH = REPO / "skills/guardrails/assets/schemas/workflow.schema.yaml"
CASES = json.loads((REPO / "tests/fixtures/workflow-schema-cases.json").read_text())
KEYS = json.loads((REPO / "tests/fixtures/workflow-schema-keys.json").read_text())
DEFAULTS = sorted(REPO.glob("skills/*/assets/workflows/*.workflow.json"))
OVERRIDES = sorted((REPO / "docs/navigator").glob("*.workflow.json"))

SCHEMA = yaml.safe_load(SCHEMA_PATH.read_text())
DEFS = SCHEMA["$defs"]
# A repository file is checked against $defs/override; a default file against the top level.
VALIDATORS = {
    "default": Draft202012Validator(SCHEMA),
    "repo": Draft202012Validator({"$ref": "#/$defs/override", "$defs": DEFS}),
}


def _errors(origin, workflow):
    return list(VALIDATORS[origin].iter_errors(workflow))


def test_schema_is_a_valid_draft_2020_12_schema():
    Draft202012Validator.check_schema(SCHEMA)


def test_the_catalogue_has_eight_defaults_and_two_overrides():
    assert len(DEFAULTS) == 8
    assert len(OVERRIDES) == 2


@pytest.mark.parametrize("case", CASES["valid"], ids=lambda c: c["name"])
def test_valid_case_is_accepted(case):
    assert _errors(case["origin"], case["workflow"]) == []


@pytest.mark.parametrize("case", CASES["invalid"], ids=lambda c: c["name"])
def test_invalid_case_is_rejected(case):
    assert case["why"]
    assert _errors(case["origin"], case["workflow"]) != []


def test_every_case_names_its_origin():
    for case in CASES["valid"] + CASES["invalid"]:
        assert case["origin"] in VALIDATORS, case["name"]


@pytest.mark.parametrize("path", DEFAULTS, ids=lambda p: p.name)
def test_default_file_is_accepted(path):
    assert _errors("default", json.loads(path.read_text())) == []


@pytest.mark.parametrize("path", OVERRIDES, ids=lambda p: p.name)
def test_override_file_is_accepted(path):
    assert _errors("repo", json.loads(path.read_text())) == []


def test_override_without_the_new_keys_is_accepted():
    # INV-5: a repository override needs none of the new keys.
    names = [c["name"] for c in CASES["valid"] if c["origin"] == "repo"]
    assert "override: a name only" in names
    assert "override: name, extends and gates" in names


def test_override_requires_only_a_name():
    assert DEFS["override"]["required"] == ["name"]


def test_top_level_schema_has_no_mode_or_extends():
    top = set(SCHEMA["properties"])
    assert not top & {"mode", "extends"}
    assert set(DEFS["override"]["properties"]) == top | {"mode", "extends"}


# INV-1: the keys file equals the schema's property sets and enums.
def test_keys_file_top_equals_the_override_properties():
    assert sorted(DEFS["override"]["properties"]) == KEYS["top"]


def test_keys_file_phase_equals_the_phase_properties():
    assert sorted(DEFS["phase"]["properties"]) == KEYS["phase"]


def test_keys_file_triggers_equal_the_trigger_enum():
    assert sorted(DEFS["next"]["properties"]["trigger"]["enum"]) == KEYS["triggers"]


def test_keys_file_models_equal_the_model_enum():
    assert sorted(DEFS["phase"]["properties"]["model"]["enum"]) == KEYS["models"]
