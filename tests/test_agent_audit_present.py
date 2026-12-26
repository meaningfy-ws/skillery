"""Pins of agent_audit.py: what it returns today, on the lines a cleaning changes."""

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/session-retrospective/scripts/agent_audit.py"


def load():
    spec = importlib.util.spec_from_file_location("agent_audit_present", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_text_of_a_list_of_blocks_joins_only_its_text_blocks():
    content = [
        {"type": "text", "text": "first"},
        {"type": "tool_result", "text": "not a text block"},
        "not a block",
        {"type": "text"},
        {"type": "text", "text": "last"},
    ]
    assert load().text_of(content) == "first\n\nlast"


def test_the_text_of_a_content_that_is_no_string_and_no_list_is_empty():
    assert load().text_of(None) == ""
    assert load().text_of({"type": "text", "text": "a mapping"}) == ""
