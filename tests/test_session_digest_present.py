"""Pins of session_digest.py: what it reads from a transcript today, on the lines a cleaning changes."""

import importlib.util
import json
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1] / "skills/session-retrospective/scripts/session_digest.py"
)


def load():
    spec = importlib.util.spec_from_file_location("session_digest_present", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def at(second):
    return f"2026-01-01T00:00:{second:02d}Z"


def assistant(second, mid, *blocks):
    usage = {
        "input_tokens": 1,
        "cache_creation_input_tokens": 2,
        "cache_read_input_tokens": 3,
        "output_tokens": 4,
    }
    message = {"id": mid, "model": "m", "usage": usage, "content": list(blocks)}
    return {"type": "assistant", "timestamp": at(second), "gitBranch": "work", "message": message}


def user(second, content, **more):
    return {"type": "user", "timestamp": at(second), "message": {"content": content}, **more}


def call(tool_id, name, **given):
    return {"type": "tool_use", "id": tool_id, "name": name, "input": given}


def result(tool_id, **more):
    return {"type": "tool_result", "tool_use_id": tool_id, **more}


def parse(tmp_path, records, agent=""):
    path = tmp_path / "s1.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in records))
    stats, events = load().parse_stream(path, "s1", agent)
    return stats, [
        {k: v for k, v in e.items() if k not in ("session", "agent", "epic")} for e in events
    ]


def test_the_records_of_a_lead_transcript_become_these_events(tmp_path):
    records = [
        [1],
        {"type": "pr-link", "prRepository": "o/r", "prNumber": 7},
        {"type": "system", "subtype": "turn_duration", "durationMs": 2500, "timestamp": at(1)},
        {"type": "system", "subtype": "compact_boundary", "timestamp": at(2)},
        user(3, [{"type": "text", "text": "first"}, {"type": "text", "text": "second"}]),
        user(4, "a note of the harness", isMeta=True),
        user(5, "<command-name>/clear</command-name>"),
        user(6, "<system-reminder>not a prompt</system-reminder>"),
        assistant(7, "m1", {"type": "text", "text": "thinking aloud"}),
        assistant(9, "m1", call("t1", "Agent", description="look")),
        assistant(
            10,
            "m2",
            call("t2", "AskUserQuestion", questions=[{"question": "one?"}, {"question": "two?"}]),
            call("t3", "Glob", pattern="*.py"),
            call("t4", "Bash", command="cd x && make test"),
            call("t5", "Skill", skill="rulebook"),
            call("t6", "Read", file_path="/w/a.md"),
        ),
        user(12, [result("unknown"), result("t1"), result("t2", is_error=True)]),
        user(13, [result("t3"), result("t4"), result("t5"), result("t6")]),
    ]
    stats, events = parse(tmp_path, records)
    assert events == LEAD_EVENTS
    assert stats["unknown"] == {"(unparseable)": 1, "(malformed)": 0}
    assert stats["prs"] == {"o/r#7"}
    assert (stats["turn_s"], stats["compactions"], stats["calls"]) == (2.5, 1, 2)
    assert (stats["report"], stats["prompt"]) == ("thinking aloud", "")


def test_the_first_text_of_a_subagent_is_its_prompt_and_no_event(tmp_path):
    records = [user(1, "do the task"), user(2, "<command-name>/x</command-name>")]
    stats, events = parse(tmp_path, records, agent="a1")
    assert stats["prompt"] == "do the task"
    assert events == [seen(2, "slash", "/x")]


def test_a_meta_file_that_holds_no_mapping_counts_as_one_malformed_record(tmp_path, capsys):
    project = tmp_path / "projects/-x"
    (project / "s1/subagents").mkdir(parents=True)
    (project / "s1.jsonl").write_text(json.dumps(user(1, "go")) + "\n")
    (project / "s1/subagents/agent-a.jsonl").write_text(json.dumps(user(2, "task")) + "\n")
    (project / "s1/subagents/agent-a.meta.json").write_text("[1]")
    assert load().digest(tmp_path / "projects", tmp_path / "out", 36500) == 1
    agent = json.loads((tmp_path / "out/agents.jsonl").read_text())
    assert (agent["type"], agent["description"], agent["depth"]) == ("", "", None)
    assert capsys.readouterr().err.splitlines()[0] == (
        "warning: unknown records 1 of 2 lines (50.0%, threshold 1%): (malformed)=1"
    )


def seen(second, kind, name="", text="", **more):
    stamp = {"ts": at(second), "kind": kind, "name": name, "text": text}
    return stamp | {"dur_s": None, "err": False, "branch": ""} | more


LLM = {"branch": "work", "tin": 1, "cw": 2, "cr": 3, "out": 4}
LEAD_EVENTS = [
    seen(2, "compact"),
    seen(3, "prompt", text="first\nsecond", idle_s=1),
    seen(5, "slash", "/clear"),
    seen(7, "llm", "m", dur_s=3.0, **LLM),
    seen(10, "llm", "m", dur_s=1.0, **LLM),
    seen(9, "dispatch", "general-purpose", "look", dur_s=3.0),
    seen(10, "ask", "2", "one? | two?", dur_s=2.0, err=True),
    seen(10, "tool", "Glob", '{"pattern": "*.py"}', dur_s=3.0),
    seen(10, "bash", "make test", "cd x && make test", dur_s=3.0),
    seen(10, "skill", "rulebook", "", dur_s=3.0),
    seen(10, "file", "Read", "/w/a.md", dur_s=3.0),
]
