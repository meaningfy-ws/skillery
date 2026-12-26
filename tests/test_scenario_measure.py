"""The scenario measure (tools/scenarios/measure.py, design D-6): counts, models, tokens per
<phase>/<stage> and the token scan, read from a digest folder the test writes."""

import json
from dataclasses import dataclass

from tools.scenarios.measure import measure, scan_for_token


def _write(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


@dataclass(frozen=True)
class _Tokens:
    tin: int = 1
    cw: int = 2
    cr: int = 3
    out: int = 4


def _llm(ts, model, agent="", **tokens):
    given = _Tokens(**tokens)
    return {
        "ts": ts,
        "agent": agent,
        "kind": "llm",
        "name": model,
        "tin": given.tin,
        "cw": given.cw,
        "cr": given.cr,
        "out": given.out,
    }


def _mark(ts, phase, stage, agent=""):
    return {"ts": ts, "agent": agent, "kind": "mark", "name": "c", "phase": phase, "stage": stage}


def _digest(tmp_path, events, agents, sessions=None):
    d = tmp_path / "digest"
    d.mkdir()
    _write(d / "events.jsonl", events)
    _write(d / "agents.jsonl", agents)
    _write(d / "sessions.jsonl", sessions or [{"session": "s1", "main": {"first_ctx": 47000}}])
    return d


def test_counts_models_and_tokens_per_phase_and_stage(tmp_path):
    events = [
        _llm("2026-01-01T00:00:01Z", "sonnet"),  # before any mark
        _mark("2026-01-01T00:00:02Z", "plan", "-"),
        _llm("2026-01-01T00:00:03Z", "sonnet"),
        _llm("2026-01-01T00:00:04Z", "opus"),
        _mark("2026-01-01T00:00:05Z", "deliver", "1"),
        _mark("2026-01-01T00:00:05Z", "deliver", "9", agent="a1"),  # a worker's mark does not count
        _llm("2026-01-01T00:00:06Z", "haiku", agent="a1", tin=10, cw=0, cr=0, out=0),
    ]
    agents = [
        {
            "session": "s1",
            "agent": "a1",
            "type": "meaningfy-building:code-reviewer",
            "model": "haiku",
        },
        {"session": "s1", "agent": "a2", "type": "code-reviewer", "model": "haiku"},
        {"session": "s1", "agent": "a3", "type": "implementer", "model": "sonnet"},
    ]
    got = measure(_digest(tmp_path, events, agents))
    assert got["sessions"] == 1
    assert got["workers"] == 3
    assert got["review_runs"] == 2
    assert got["models"] == {"lead": "sonnet", "code-reviewer": "haiku", "implementer": "sonnet"}
    assert got["marks"] == 2
    assert got["tokens"] == {"-/-": 10, "plan/-": 20, "deliver/1": 10}
    assert got["start_tokens"] == 47000


def test_no_mark_puts_all_tokens_under_the_unmarked_key(tmp_path):
    got = measure(_digest(tmp_path, [_llm("2026-01-01T00:00:01Z", "sonnet")], []))
    assert got["marks"] == 0
    assert got["tokens"] == {"-/-": 10}
    assert got["workers"] == 0


def test_scan_finds_the_token_in_any_transcript_and_not_when_absent(tmp_path):
    root = tmp_path / "projects"
    (root / "p" / "s" / "subagents").mkdir(parents=True)
    (root / "p" / "s.jsonl").write_text('{"text": "clean"}\n')
    (root / "p" / "s" / "subagents" / "agent-1.jsonl").write_text(
        '{"text": "x sk-secret-token y"}\n'
    )
    assert scan_for_token(root, "sk-secret-token") is True
    assert scan_for_token(root, "other-token") is False
    assert scan_for_token(tmp_path / "missing", "sk-secret-token") is False


def test_measure_marks_the_run_invalid_when_the_scan_hits(tmp_path):
    root = tmp_path / "projects"
    root.mkdir()
    (root / "s.jsonl").write_text("leak TOKEN123\n")
    got = measure(_digest(tmp_path, [], []), root=root, token="TOKEN123")
    assert got["invalid"] is True


def test_measure_is_valid_without_a_scan(tmp_path):
    assert measure(_digest(tmp_path, [], []))["invalid"] is False
