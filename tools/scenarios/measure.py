"""Measure one scenario run from its session digest (design D-6).

The digest is the folder `session_digest.py` writes (`sessions.jsonl`, `agents.jsonl`,
`events.jsonl`). `measure` reads it and, when given the transcripts root and the copied login token,
scans every transcript for that token: a hit makes the run `invalid`.
"""

import json
from collections import Counter
from pathlib import Path

UNMARKED = "-/-"
REVIEWER = "code-reviewer"


def _rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _agent_type(row: dict) -> str:
    return row.get("type", "").rsplit(":", 1)[-1]


def _models(events: list[dict], agents: list[dict]) -> dict:
    main = Counter(e["name"] for e in events if e["kind"] == "llm" and not e["agent"])
    models = {"lead": main.most_common(1)[0][0] if main else ""}
    per_type: dict[str, Counter] = {}
    for a in agents:
        per_type.setdefault(_agent_type(a), Counter())[a.get("model", "")] += 1
    return {**models, **{t: c.most_common(1)[0][0] for t, c in sorted(per_type.items())}}


def _tokens(events: list[dict]) -> tuple[dict, int]:
    """Tokens per `<phase>/<stage>` under the latest main-session mark, and the count of those marks."""
    key, marks, tokens = UNMARKED, 0, Counter()
    for e in sorted(events, key=lambda e: e["ts"] or ""):
        if e["kind"] == "mark" and not e["agent"]:
            key, marks = f"{e['phase']}/{e['stage']}", marks + 1
        elif e["kind"] == "llm":
            tokens[key] += e["tin"] + e["cw"] + e["cr"] + e["out"]
    return dict(tokens), marks


def scan_for_token(root: Path, token: str) -> bool:
    """True when any file under `root` (transcripts, subagents, tool results) contains `token`."""
    if not token or not root.exists():
        return False
    return any(token.encode() in p.read_bytes() for p in root.rglob("*") if p.is_file())


def measure(digest: Path, root: Path | None = None, token: str = "") -> dict:
    sessions, agents = _rows(digest / "sessions.jsonl"), _rows(digest / "agents.jsonl")
    events = _rows(digest / "events.jsonl")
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
