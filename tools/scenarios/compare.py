"""The compare step of the scenario runner (scenario-runner D-8, DEC-5, DEC-20).

`compare` is pure: it takes one scenario's final records, its baseline (or None), the policy, the
current covers hash, the scenario's limits and, for an accepted cost rise, the texts that may hold the
owner's decision. It returns a `Verdict`. Order of the checks: `STALE`, `INSUFFICIENT`, `NO-BASELINE`,
`INCOMPARABLE`, `FAIL score`, `FAIL limit <name>`, `FAIL cost` (unless a decision names the scenario),
`PASS`. Only `ok` records of the current content are scored; a failure of any other status is counted.
"""

import re
import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, TypedDict

import yaml

from tools.scenarios.layout import Limits
from tools.scenarios.refusal import Refused

POLICY_KEYS = ("margin", "runs", "score_tolerance", "max_reruns")
LIMIT_FIELDS: tuple[
    tuple[
        Literal["sessions", "workers", "review_runs"],
        Literal["max_sessions", "max_workers", "max_review_runs"],
    ],
    ...,
] = (
    ("sessions", "max_sessions"),
    ("workers", "max_workers"),
    ("review_runs", "max_review_runs"),
)
NO_BASELINE_ACCEPTS = ("PASS", "NO-BASELINE")
OK = "ok"
ARCHIVE = "archive"
_CHANGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\Z")
_DEC = re.compile(r"DEC-[0-9]+\Z")
_DEC_LINE = re.compile(r"^\s*(?:[-*]\s+)?(?:<a [^>]*></a>)?\**DEC-(\d+)\b")
_NEW_ITEM = re.compile(r"^(?:[-*]\s|#)")


@dataclass(frozen=True)
class Policy:
    margin: float
    runs: int
    score_tolerance: float
    max_reruns: int


class Record(TypedDict, total=False):
    """What `compare` and `accept` read of a final record; `score` and `cost_usd` are numbers in an `ok` one."""

    covers_hash: str
    status: str
    score: float
    cost_usd: float
    models: dict[str, str]
    cli: str
    decisions: int | None
    sessions: int | None
    workers: int | None
    review_runs: int | None
    start_tokens: int | None


class Medians(TypedDict):
    score: float
    cost_usd: float


class Baseline(TypedDict):
    """What is read of a scenario's `baseline.json`."""

    covers_hash: str
    models: dict[str, str]
    cli: str
    medians: Medians


@dataclass(frozen=True)
class Verdict:
    code: str
    line: str
    records: tuple[Record, ...] = ()
    accepted: str | None = None

    @property
    def exit_code(self) -> int:
        return 0 if self.code in NO_BASELINE_ACCEPTS else 1


def load_policy(path: str | Path) -> Policy:
    """Read `tests/scenarios/policy.yaml`; a missing or non-numeric key refuses (fail closed)."""
    try:
        data = yaml.safe_load(Path(path).read_text())
    except (OSError, yaml.YAMLError) as exc:
        raise Refused(f"REFUSED policy {Path(path).name} is unreadable") from exc
    if not isinstance(data, dict):
        raise Refused("REFUSED policy is not a mapping")
    for key in POLICY_KEYS:
        value = data.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise Refused(f"REFUSED policy key {key!r} is missing or not a non-negative number")
    return Policy(
        margin=float(data["margin"]),
        runs=int(data["runs"]),
        score_tolerance=float(data["score_tolerance"]),
        max_reruns=int(data["max_reruns"]),
    )


def parse_accept(text: str) -> tuple[str, str]:
    """`<change>:DEC-n` into (change, `DEC-n`); anything else refuses."""
    change, _, dec = (text or "").partition(":")
    if not _CHANGE.match(change) or not _DEC.match(dec):
        raise Refused(f"REFUSED --accept {text!r} is not <change>:DEC-n")
    return change, dec


def decision_texts(repo: str | Path, change: str) -> list[str]:
    """`proposal.md` and `design.md` of the change and of its archived copies, as text."""
    changes = Path(repo) / "openspec" / "changes"
    folders = [changes / change]
    folders += sorted(changes.glob("archive/*")) if (changes / "archive").is_dir() else []
    pattern = re.compile(rf"^\d{{4}}-\d{{2}}-\d{{2}}-{re.escape(change)}$")
    texts = []
    for folder in folders:
        if folder.parent.name == ARCHIVE and not pattern.match(folder.name):
            continue
        for name in ("proposal.md", "design.md"):
            if (folder / name).is_file():
                texts.append((folder / name).read_text())
    return texts


def decision_names_scenario(texts: Sequence[str], dec: str, scenario: str) -> bool:
    """True when the item that defines `dec` (its line and continuation lines) names `scenario`."""
    number = dec.split("-", 1)[1]
    name = re.compile(rf"(?<![\w-]){re.escape(scenario)}(?![\w-])")
    for text in texts:
        lines = text.splitlines()
        for i, line in enumerate(lines):
            found = _DEC_LINE.match(line)
            if not (found and found.group(1) == number):
                continue
            item = [line]
            for follow in lines[i + 1 :]:
                if not follow.strip() or _NEW_ITEM.match(follow):
                    break
                item.append(follow)
            if name.search("\n".join(item)):
                return True
    return False


def _covers(record: Record | None) -> str:
    if not record:
        return "covers: no ok run, CLI -; not other inputs"
    models = record.get("models") or {}
    names = ", ".join(f"{role}={model}" for role, model in models.items()) or "no model"
    cli = (record.get("cli") or "-").split()[0]
    return f"covers: {names}, CLI {cli}; not other inputs"


def _line(word: str, scenario: str, detail: str, non_ok: int, latest: Record | None) -> str:
    return f"{word} {scenario} {detail} non-ok {non_ok} {_covers(latest)}"


def _percent(base: float, now: float) -> str:
    return f"{round((now - base) / base * 100):+d} %" if base > 0 else "n/a"


def _broken_limit(records: Sequence[Record], limits: Limits) -> str | None:
    for field, name in LIMIT_FIELDS:
        if max((r.get(field) or 0) for r in records) > limits[name]:
            return name
    return None


def compare(
    scenario: str,
    records: Sequence[Record],
    baseline: Baseline | None,
    policy: Policy,
    covers_hash: str,
    limits: Limits,
    accept: str | None = None,
    texts: Sequence[str] = (),
) -> Verdict:
    """The verdict for one scenario over `records` (its final records, oldest first)."""
    current = [r for r in records if r.get("covers_hash") == covers_hash]
    non_ok = sum(1 for r in current if r.get("status") != OK)
    ok = [r for r in records if r.get("status") == OK]
    latest = ok[-policy.runs :]
    last = latest[-1] if latest else None
    if any(r.get("covers_hash") != covers_hash for r in latest):
        old = sum(1 for r in latest if r.get("covers_hash") != covers_hash)
        return Verdict(
            "STALE",
            _line(
                "STALE",
                scenario,
                f"{old} of the latest {len(latest)} ok runs ran on "
                "older content; rerun under an approval",
                non_ok,
                last,
            ),
        )
    if len(latest) < policy.runs:
        return Verdict(
            "INSUFFICIENT",
            _line(
                "INSUFFICIENT", scenario, f"{len(latest)} of {policy.runs} ok runs", non_ok, last
            ),
        )
    score = statistics.median(r["score"] for r in latest)
    cost = statistics.median(r["cost_usd"] for r in latest)
    if baseline is None:
        detail = f"score {score:.2f} cost ${cost:.2f} no baseline yet;"
        return Verdict(
            "NO-BASELINE", _line("NO-BASELINE", scenario, detail, non_ok, last), tuple(latest)
        )
    if any(
        r.get("models") != baseline["models"] or r.get("cli") != baseline["cli"] for r in latest
    ):
        detail = (
            "models or CLI differ from the baseline; a new baseline under an approval is needed;"
        )
        return Verdict("INCOMPARABLE", _line("INCOMPARABLE", scenario, detail, non_ok, last))
    base_score, base_cost = baseline["medians"]["score"], baseline["medians"]["cost_usd"]
    figures = f"score {base_score:.2f}→{score:.2f} cost ${base_cost:.2f}→${cost:.2f} ({_percent(base_cost, cost)})"
    broken = _broken_limit(latest, limits)
    held = f"limits FAIL {broken}" if broken else "limits ok"
    if round(score, 9) < round(base_score - policy.score_tolerance, 9):
        return Verdict(
            "FAIL score", _line("FAIL", scenario, f"{figures} {held}", non_ok, last), tuple(latest)
        )
    if broken:
        return Verdict(
            f"FAIL limit {broken}",
            _line("FAIL", scenario, f"{figures} {held}", non_ok, last),
            tuple(latest),
        )
    if round(cost, 9) > round(base_cost * (1 + policy.margin), 9):
        if accept and decision_names_scenario(texts, accept.split(":", 1)[1], scenario):
            return Verdict(
                "PASS",
                _line("PASS", scenario, f"{figures} {held}", non_ok, last),
                tuple(latest),
                accepted=accept,
            )
        note = f" ({accept} does not name {scenario})" if accept else ""
        line = _line("FAIL", scenario, f"{figures} {held}", non_ok, last) + note
        return Verdict("FAIL cost", line, tuple(latest))
    return Verdict(
        "PASS", _line("PASS", scenario, f"{figures} {held}", non_ok, last), tuple(latest)
    )
