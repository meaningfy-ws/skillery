"""The trigger runner's transcript reader (tools/trigger_run.py): a query fires only on a Skill call
that names the set's skill (orchestrate-external-skills D-49)."""

import json

from tools.trigger_run import parse, scratch_env


def test_scratch_env_pins_the_environment_keys():
    env = scratch_env("/tmp/h")
    assert set(env) == {
        "PATH",
        "TERM",
        "USER",
        "HOME",
        "CLAUDE_CONFIG_DIR",
        "XDG_CONFIG_HOME",
        "DO_NOT_TRACK",
        "CLAUDE_CODE_SYNC_PLUGINS",
        "ENABLE_CLAUDEAI_MCP_SERVERS",
    }
    assert env["HOME"] == "/tmp/h"
    assert env["CLAUDE_CONFIG_DIR"] == "/tmp/h/.claude"
    assert env["XDG_CONFIG_HOME"] == "/tmp/h/xdg"
    assert env["TERM"] == "dumb"
    assert env["CLAUDE_CODE_SYNC_PLUGINS"] == "0"
    assert env["ENABLE_CLAUDEAI_MCP_SERVERS"] == "false"


def _stream(*tool_uses, cost=0.07):
    lines = [
        json.dumps(
            {
                "type": "assistant",
                "message": {
                    "content": [
                        {"type": "tool_use", "name": name, "input": inp} for name, inp in tool_uses
                    ]
                },
            }
        )
    ]
    lines.append(json.dumps({"type": "result", "total_cost_usd": cost, "num_turns": 2}))
    return "not json\n" + "\n".join(lines)


def test_fires_on_the_bundled_skill_name_after_another_skill():
    res = parse(
        _stream(
            ("Skill", {"skill": "meaningfy-core:rulebook"}),
            ("Skill", {"skill": "meaningfy-sales:sales-conversations"}),
        ),
        "sales-conversations",
    )
    assert res["fired"]
    assert res["first_tool"] == "Skill"
    assert res["cost"] == 0.07
    assert res["turns"] == 2


def test_does_not_fire_on_another_skill_or_a_prefix_match():
    res = parse(
        _stream(
            ("Bash", {"command": "ls"}),
            ("Skill", {"skill": "meaningfy-sales:sales-conversations-extra"}),
        ),
        "sales-conversations",
    )
    assert not res["fired"]
    assert res["first_tool"] == "Bash"
    assert not res["error"]


def test_a_run_with_no_result_event_is_an_error_not_a_miss():
    res = parse(_stream(("Bash", {"command": "ls"})).rsplit("\n", 1)[0], "sales-conversations")
    assert res["error"]
    assert not res["fired"]
