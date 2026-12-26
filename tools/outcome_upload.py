"""Upload the evidence-scope cases and their runs to Langfuse (evidence-scope D-9).

usage: outcome_upload.py dataset <cases-dir>
       outcome_upload.py runs <cases-dir> <experiment> <results.jsonl> ...

`dataset` creates the dataset `evidence-scope` with one item per case folder (`c-1`...): the prompt as
input, the outcome grader's PASS sentence as expected output. No model runs.
`runs` uploads one OpenTelemetry trace per result row in the Langfuse v4 experiment shape of
trigger_upload.py, scored `skill-fired`, `outcome` and `cost_usd`.

A result row is one JSON object per line: case, run, skill_fired, outcome (true, false or null),
cost, report. Only those fields go up; the report has the Langfuse keys and absolute paths removed.
Nothing is posted without the three keys LANGFUSE_BASE_URL, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY,
and nothing is posted when a check of the input fails.
"""

import hashlib
import json
import re
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import TypedDict

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)  # run as a script: the repo root on the path

from tools.config_resolver import environment
from tools.langfuse_route import attr, post

DATASET = "evidence-scope"
KEY_NAMES = ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")
PATH = re.compile(r"(?<![\w.])/(?:home|tmp|Users|root|var|opt|mnt|etc)\b[^\s`\"')]*")
REPORT_MAX = 20000
DATASET_COMMAND, DATASET_ARGS = "dataset", 2  # `dataset <cases-dir>`
RUNS_COMMAND, RUNS_MIN_ARGS = "runs", 4  # `runs <cases-dir> <experiment> <results.jsonl> ...`
_Post = Callable[[str, Mapping[str, object]], tuple[int, str]]
_Out = Callable[[str], None]
_Cases = dict[str, dict[str, str]]


class _Row(TypedDict, total=False):
    """What the upload reads of one result row."""

    case: str
    run: int
    skill_fired: bool
    outcome: bool | None
    cost: float | None
    report: str | None


class RefusedError(Exception):
    pass


Refused = RefusedError


def _keys(env: Mapping[str, str]) -> None:
    for name in KEY_NAMES:
        if not env.get(name):
            raise Refused(f"missing Langfuse setting {name}")


def _pass_sentence(grader: Path) -> str:
    """The paragraph that starts with `PASS if`, up to the blank line."""
    for para in re.split(r"\n\s*\n", grader.read_text()):
        if para.lstrip().startswith("PASS if"):
            return para.strip()
    raise Refused(f"{grader.parent.parent.name}: no 'PASS if' sentence in graders/outcome.md")


def _cases(cases_dir: Path) -> _Cases:
    found: _Cases = {}
    for folder in sorted(
        p for p in cases_dir.iterdir() if p.is_dir() and re.fullmatch(r"c-\d+", p.name)
    ):
        found[folder.name] = {
            "prompt": (folder / "prompt.md").read_text(),
            "pass": _pass_sentence(folder / "graders" / "outcome.md"),
        }
    if not found:
        raise Refused(f"no case folder c-N in {cases_dir}")
    return found


def _clean(text: str, env: Mapping[str, str]) -> str:
    for name in ("LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"):
        text = text.replace(env[name], "[key]")
    return PATH.sub("[path]", text)[:REPORT_MAX]


def _create_dataset(post_fn: _Post) -> str:
    _, body = post_fn(
        "/api/public/datasets",
        {
            "name": DATASET,
            "description": "Five cases on the scope of a check (openspec/changes/evidence-scope, D-9).",
        },
    )
    dataset_id: str = json.loads(body)["id"]
    return dataset_id


def dataset_command(
    cases_dir: str | Path, env: Mapping[str, str], post_fn: _Post, out: _Out
) -> int:
    try:
        _keys(env)
        cases = _cases(Path(cases_dir))
    except Refused as e:
        out(str(e))
        return 2
    _create_dataset(post_fn)
    for name, case in cases.items():
        post_fn(
            "/api/public/dataset-items",
            {
                "datasetName": DATASET,
                "id": f"{DATASET}-{name}",
                "input": {"prompt": case["prompt"]},
                "expectedOutput": {"pass": case["pass"]},
                "metadata": {"case": name},
            },
        )
    out(f"created dataset {DATASET} with {len(cases)} items")
    return 0


def _rows(files: Sequence[str | Path], cases: _Cases) -> list[_Row]:
    rows: list[_Row] = []
    for f in files:
        for line in Path(f).read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    unknown = sorted({r["case"] for r in rows} - set(cases))
    if unknown:
        raise Refused(f"results for unknown case: {', '.join(unknown)}")
    if not rows:
        raise Refused("no result rows")
    return rows


def runs_command(
    cases_dir: str | Path,
    experiment: str,
    results: str | Path | list[str] | tuple[str, ...],
    env: Mapping[str, str],
    post_fn: _Post,
    out: _Out,
) -> int:
    files = results if isinstance(results, (list, tuple)) else [results]
    try:
        _keys(env)
        cases = _cases(Path(cases_dir))
        rows = _rows(files, cases)
    except Refused as e:
        out(str(e))
        return 2
    ds_id = _create_dataset(post_fn)
    experiment_id = hashlib.md5(experiment.encode()).hexdigest()[:16]
    now = time.time_ns()
    for n, r in enumerate(rows):
        tid = hashlib.md5(f"{experiment}|{r['case']}|{r['run']}".encode()).hexdigest()
        item = f"{DATASET}-{r['case']}"
        report = _clean(r.get("report") or "", env)
        span = {
            "traceId": tid,
            "spanId": tid[:16],
            "name": "evidence-scope-run",
            "kind": 1,
            "startTimeUnixNano": str(now + n),
            "endTimeUnixNano": str(now + n + 1000),
            "attributes": [
                attr("langfuse.trace.name", f"evidence-scope {r['case']}"),
                attr("langfuse.trace.input", {"prompt": cases[r["case"]]["prompt"]}),
                attr("langfuse.trace.output", {"report": report}),
                attr("langfuse.trace.tags", [DATASET, experiment, r["case"]]),
                attr("langfuse.experiment.id", experiment_id),
                attr("langfuse.experiment.name", experiment),
                attr("langfuse.experiment.dataset.id", ds_id),
                attr("langfuse.experiment.item.id", item),
                attr(
                    "langfuse.experiment.item.expected_output", {"pass": cases[r["case"]]["pass"]}
                ),
                attr("langfuse.experiment.item.root_observation_id", tid[:16]),
                attr("langfuse.observation.input", {"prompt": cases[r["case"]]["prompt"]}),
                attr("langfuse.observation.output", {"report": report}),
            ],
        }
        post_fn(
            "/api/public/otel/v1/traces",
            {
                "resourceSpans": [
                    {
                        "resource": {
                            "attributes": [attr("service.name", "skillery-evidence-scope")]
                        },
                        "scopeSpans": [{"scope": {"name": "outcome_upload"}, "spans": [span]}],
                    }
                ]
            },
        )
        scores = {"skill-fired": 1 if r.get("skill_fired") else 0, "cost_usd": r.get("cost") or 0}
        if r.get("outcome") is not None:
            scores["outcome"] = 1 if r["outcome"] else 0
        for (
            name,
            value,
        ) in scores.items():  # fixed score id: a re-upload overwrites, never duplicates
            post_fn(
                "/api/public/scores",
                {
                    "id": f"{tid}-{name}",
                    "traceId": tid,
                    "observationId": tid[:16],
                    "name": name,
                    "value": value,
                    "dataType": "NUMERIC",
                },
            )
    out(f"uploaded {len(rows)} runs to {experiment}")
    return 0


def main(argv: list[str], env: Mapping[str, str] | None = None) -> int:
    env = environment() if env is None else env
    if len(argv) == DATASET_ARGS and argv[0] == DATASET_COMMAND:
        return dataset_command(argv[1], env, post, print)
    if len(argv) >= RUNS_MIN_ARGS and argv[0] == RUNS_COMMAND:
        return runs_command(argv[1], argv[2], argv[3:], env, post, print)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
