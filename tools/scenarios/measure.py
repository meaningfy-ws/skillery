"""Measure one scenario run from its session digest (design D-6).

The digest is the folder `session_digest.py` writes (`sessions.jsonl`, `agents.jsonl`,
`events.jsonl`). `measure` reads it and, when given the transcripts root and the copied login token,
scans every transcript for that token: a hit makes the run `invalid`.
"""

import json
from collections import Counter
from pathlib import Path
from typing import TypedDict

UNMARKED = "-/-"
REVIEWER = "code-reviewer"
LLM = "llm"  # the kind of a model call event
MARK = "mark"  # the kind of a phase and stage mark event


class _Event(TypedDict, total=False):
    """What `measure` reads of one row of `events.jsonl`."""

    kind: str
    name: str
    agent: str
    ts: str | None
    phase: str
    stage: str
    tin: int
    cw: int
    cr: int
    out: int


class _Agent(TypedDict, total=False):
    """What `measure` reads of one row of `agents.jsonl`."""

    type: str
    model: str


class _Main(TypedDict, total=False):
    first_ctx: int


class _Session(TypedDict, total=False):
    """What `measure` reads of one row of `sessions.jsonl`."""

    main: _Main


def _lines(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [line for line in path.read_text().splitlines() if line.strip()]


def _agent_type(row: _Agent) -> str:
    return row.get("type", "").rsplit(":", 1)[-1]


def _models(events: list[_Event], agents: list[_Agent]) -> dict[str, str]:
    main = Counter(e["name"] for e in events if e["kind"] == LLM and not e["agent"])
    models = {"lead": main.most_common(1)[0][0] if main else ""}
    per_type: dict[str, Counter[str]] = {}
    for a in agents:
        per_type.setdefault(_agent_type(a), Counter())[a.get("model", "")] += 1
    return {**models, **{t: c.most_common(1)[0][0] for t, c in sorted(per_type.items())}}


def _tokens(events: list[_Event]) -> tuple[dict[str, int], int]:
    """Tokens per `<phase>/<stage>` under the latest main-session mark, and the count of those marks."""
    key, marks = UNMARKED, 0
    tokens: Counter[str] = Counter()
    for e in sorted(events, key=lambda e: e["ts"] or ""):
        if e["kind"] == MARK and not e["agent"]:
            key, marks = f"{e['phase']}/{e['stage']}", marks + 1
        elif e["kind"] == LLM:
            tokens[key] += e["tin"] + e["cw"] + e["cr"] + e["out"]
    return dict(tokens), marks


def scan_for_token(root: Path, token: str) -> bool:
    """True when any file under `root` (transcripts, subagents, tool results) contains `token`."""
    if not token or not root.exists():
        return False
    return any(token.encode() in p.read_bytes() for p in root.rglob("*") if p.is_file())


def measure(digest: Path, root: Path | None = None, token: str = "") -> dict[str, object]:
    sessions: list[_Session] = [json.loads(x) for x in _lines(digest / "sessions.jsonl")]
    agents: list[_Agent] = [json.loads(x) for x in _lines(digest / "agents.jsonl")]
    events: list[_Event] = [json.loads(x) for x in _lines(digest / "events.jsonl")]
    tokens, marks = _tokens(events)
    return {
        "sessions": len(sessions),
        "workers": len(agents),
        "review_runs": sum(_agent_type(a) == REVIEWER for a in agents),
        "models": _models(events, agents),
        "tokens": tokens,
        "marks": marks,
        "start_tokens": sum(s.get("main", {}).get("first_ctx", 0) for s in sessions),
        "invalid": scan_for_token(root, token) if root is not None else False,
    }
