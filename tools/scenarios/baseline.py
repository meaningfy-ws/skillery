"""The baseline store: `<scenario folder>/baseline.json`, written only by `accept` (scenario-runner D-9, INV-3).

`accept` takes the verdict `compare` gave and writes the medians of the records it scored. Only `PASS`
(a cost rise past the margin arrives as `PASS` when a decision names the scenario) and `NO-BASELINE`
are allowed; everything else refuses and leaves the file as it was. `run` and `compare` never write it.
"""

import json
import os
import statistics
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

from tools.scenarios.compare import NO_BASELINE_ACCEPTS, Baseline, Record, Verdict
from tools.scenarios.record import BASELINE
from tools.scenarios.refusal import Refused

NO_BASELINE = "NO-BASELINE"  # the verdict of a scenario with no baseline yet

_MedianField = Literal[
    "score", "cost_usd", "decisions", "sessions", "workers", "review_runs", "start_tokens"
]
MEDIAN_FIELDS: tuple[_MedianField, ...] = (
    "score",
    "cost_usd",
    "decisions",
    "sessions",
    "workers",
    "review_runs",
    "start_tokens",
)


def baseline_path(scenario_dir: str | Path) -> Path:
    return Path(scenario_dir) / BASELINE


def _check_baseline(path: Path, data: object) -> None:
    if not isinstance(data, dict) or not isinstance(data.get("medians"), dict):
        raise Refused(f"REFUSED {path.parent.name}/{BASELINE} is not a baseline")


def load(scenario_dir: str | Path) -> Baseline | None:
    """The baseline, or None when the scenario has none; a file that cannot be read refuses."""
    path = baseline_path(scenario_dir)
    if not path.exists():
        return None
    try:
        data: Baseline = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        raise Refused(f"REFUSED {path.parent.name}/{BASELINE} is unreadable") from exc
    _check_baseline(path, data)
    return data


def _medians(records: Sequence[Record]) -> dict[str, float | None]:
    out: dict[str, float | None] = {}
    for field in MEDIAN_FIELDS:
        values = [value for r in records if (value := r.get(field)) is not None]
        out[field] = statistics.median(values) if values else None
    return out


def accept(
    scenario_dir: str | Path,
    scenario: str,
    verdict: Verdict,
    covers_hash: str,
    runs: int | None = None,
) -> Path:
    """Write the baseline from `verdict`'s records; refuse any verdict not allowed. Returns the path."""
    if verdict.code not in NO_BASELINE_ACCEPTS:
        raise Refused(f"REFUSED {scenario}: the verdict is {verdict.code}, not PASS or NO-BASELINE")
    path = baseline_path(scenario_dir)
    if verdict.code == NO_BASELINE and path.exists():
        raise Refused(
            f"REFUSED {scenario}: the verdict says no baseline, but one exists; compare again"
        )
    records = verdict.records
    if not records or (runs is not None and len(records) != runs):
        raise Refused(f"REFUSED {scenario}: {len(records)} scored records, the policy asks {runs}")
    latest = records[-1]
    data = {
        "scenario": scenario,
        "covers_hash": covers_hash,
        "models": latest["models"],
        "cli": latest["cli"],
        "runs": len(records),
        "accepted": verdict.accepted,
        "medians": _medians(records),
    }
    tmp = path.with_name(f".{BASELINE}.tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, path)
    return path
