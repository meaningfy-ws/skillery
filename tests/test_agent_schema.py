"""The agent schema (agent-contract D-1, INV-2): valid JSON Schema, enums equal the Python constants."""
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from tools.bundle_gen import gen
from tools.repo_lint import lint

SCHEMA_PATH = Path(__file__).parent.parent / "skills/guardrails/assets/schemas/agent.schema.yaml"


def _enum(prop: str) -> set:
    schema = yaml.safe_load(SCHEMA_PATH.read_text(encoding="utf-8"))
    return set(schema["properties"][prop]["enum"])


def test_schema_is_valid_draft_2020_12():
    Draft202012Validator.check_schema(yaml.safe_load(SCHEMA_PATH.read_text(encoding="utf-8")))


@pytest.mark.parametrize("prop, constant", [("type", gen.AGENT_TYPES), ("model", gen.MODEL_ALIASES),
                                            ("effort", lint._EFFORTS)])
def test_schema_enum_equals_the_python_constant(prop, constant):
    assert _enum(prop) == set(constant)


def test_an_added_constant_value_breaks_the_pin():
    assert _enum("model") != set(gen.MODEL_ALIASES) | {"fable"}


def test_a_removed_constant_value_breaks_the_pin():
    assert _enum("effort") != set(lint._EFFORTS) - {"max"}
