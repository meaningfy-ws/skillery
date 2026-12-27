"""Spend approvals of the scenario runner (change `scenario-runner`, design D-2, INV-1).

The approvals file is `openspec/changes/<id>/inputs/approvals.md`, the evidence file
`openspec/changes/<id>/evidence/scenario-runs.jsonl`; both paths come from `--change` alone.
`decide` is pure: it takes the file text, the request and the facts (spent, runs used, today, the
environment) and returns the decision or raises `Refused`. Any row it cannot read refuses (fail closed).
"""

import datetime as dt
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from tools.scenarios.refusal import Refused

COLUMNS = ("Date", "Id", "Scope", "Models", "Runs", "Cap USD", "Ceiling USD")
CI_VARIABLE = "CI"
WILDCARD = "*"
_CHANGE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\Z")


@dataclass(frozen=True)
class Row:
    date: dt.date
    id: str
    scope: tuple[str, ...]
    models: tuple[str, ...]
    runs: int
    cap: float
    ceiling: float


@dataclass(frozen=True)
class Decision:
    row: Row
    estimate: float
    per_run_cap: float


def _change_dir(change: str, root: Path) -> Path:
    if not _CHANGE_ID.match(change or ""):
        raise Refused(f"REFUSED change id {change!r} is not a plain change name")
    return Path(root) / "openspec" / "changes" / change


def approvals_path(change: str, root: Path) -> Path:
    return _change_dir(change, root) / "inputs" / "approvals.md"


def evidence_path(change: str, root: Path) -> Path:
    return _change_dir(change, root) / "evidence" / "scenario-runs.jsonl"


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _money(text: str) -> float:
    value = float(text.lstrip("$"))
    if not value > 0 or value != value or value == float("inf"):
        raise ValueError(text)
    return value


def _list(text: str) -> tuple[str, ...]:
    items = tuple(i.strip() for i in text.split(",") if i.strip())
    if not items:
        raise ValueError(text)
    return items


def parse_rows(text: str) -> list[Row]:
    """Rows of the approvals table; the header and separator lines are skipped, a bad row refuses."""
    rows = []
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = _cells(line)
        if cells[0] == COLUMNS[0] or set("".join(cells)) <= set("-: "):
            continue
        try:
            if len(cells) != len(COLUMNS):
                raise ValueError("columns")
            runs = int(cells[4])
            if runs < 1:
                raise ValueError("runs")
            rows.append(
                Row(
                    dt.date.fromisoformat(cells[0]),
                    cells[1],
                    _list(cells[2]),
                    _list(cells[3]),
                    runs,
                    _money(cells[5]),
                    _money(cells[6]),
                )
            )
        except ValueError as exc:
            raise Refused(f"REFUSED malformed approval row ({exc}): {line.strip()}") from exc
    return rows


def decide(
    text: str,
    *,
    approval_id: str,
    scenario: str,
    models: Sequence[str],
    runs: int,
    baseline_cost: float | None,
    spent: float,
    runs_used: int,
    today: dt.date,
    env: Mapping[str, str],
) -> Decision:
    """Allow the request or raise `Refused`. Estimate = runs x (baseline median cost, else Cap)."""
    need = f"approval {approval_id} for {scenario} with {', '.join(models)}"
    if CI_VARIABLE in env:
        raise Refused("REFUSED CI is set: scenarios run locally, never in CI")
    matches = [r for r in parse_rows(text) if r.id == approval_id]
    unpriced = (
        f"estimate {runs * baseline_cost:.2f} USD"
        if baseline_cost is not None
        else "estimate unknown without a Cap"
    )
    if len(matches) > 1:
        highest = max(_estimate(r, runs, baseline_cost) for r in matches)
        raise Refused(
            f"REFUSED {len(matches)} rows share the id {approval_id}; ids must be unique: remove or "
            f"rename one in approvals.md; need {need}, estimate {highest:.2f} USD"
        )
    row = matches[0] if matches else None
    if row is None:
        raise Refused(f"REFUSED no row {approval_id}; need {need}, {unpriced}")
    est = _estimate(row, runs, baseline_cost)
    if row.date > today:
        raise Refused(
            f"REFUSED {approval_id} is dated {row.date}, in the future; estimate {est:.2f} USD"
        )
    if WILDCARD in row.scope or scenario not in row.scope:
        raise Refused(
            f"REFUSED {approval_id} scope does not list {scenario}; estimate {est:.2f} USD"
        )
    if WILDCARD in row.models or not set(models) <= set(row.models):
        raise Refused(
            f"REFUSED {approval_id} models do not list {', '.join(models)}; estimate {est:.2f} USD"
        )
    if runs_used + runs > row.runs:
        raise Refused(
            f"REFUSED {approval_id} allows {row.runs} runs, {runs_used} used, {runs} asked (runs)"
        )
    if spent + est > row.ceiling:
        raise Refused(
            f"REFUSED {approval_id} ceiling {row.ceiling:.2f} USD, spent {spent:.2f}, "
            f"estimate {est:.2f} USD"
        )
    return Decision(row, est, min(row.ceiling - spent, row.cap))


def _estimate(row: Row | None, runs: int, baseline_cost: float | None) -> float:
    unit = baseline_cost if baseline_cost is not None else (row.cap if row else 0.0)
    return runs * unit
