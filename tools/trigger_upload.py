"""Upload trigger_run.py results to Langfuse as experiments over one dataset.

usage: trigger_upload.py <dataset> <experiment-prefix> <results.jsonl> ...

Creates the dataset and its items (one per query), then one OpenTelemetry trace per run carrying the
Langfuse v4 experiment attributes, so each side becomes the experiment "<prefix> before" or
"<prefix> after" (side "full" is named "after"). Scores per run: fired (1/0) and correct
(fired == should_trigger, 1/0). Keys from LANGFUSE_BASE_URL, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY.
"""

import hashlib
import json
import sys
import time
from collections.abc import Sequence
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)  # run as a script: the repo root on the path

from tools.langfuse_route import attr, post

FULL_SIDE = "full"  # the side whose experiment is named "after"


def main(argv: Sequence[str]) -> None:
    dataset, prefix, files = argv[0], argv[1], argv[2:]
    rows = []
    for name in files:
        with open(name) as handle:  # failed runs are not scored
            rows += [r for line in handle if not (r := json.loads(line)).get("error")]
    _, ds = post(
        "/api/public/datasets",
        {
            "name": dataset,
            "description": "Skill trigger sets (tests/evals/triggers), run against the real installed skills; "
            "orchestrate-external-skills stage 4, D-16.",
        },
    )
    ds_id = json.loads(ds)["id"]
    items: dict[str, int] = {}
    for r in rows:
        iid = f"{r['set']}-{r['idx']:02d}"
        if iid not in items:
            items[iid] = 1
            post(
                "/api/public/dataset-items",
                {
                    "datasetName": dataset,
                    "id": f"{dataset}-{iid}",
                    "input": {"query": r["query"]},
                    "expectedOutput": {"skill": r["set"], "should_trigger": r["should_trigger"]},
                    "metadata": {"set": r["set"]},
                },
            )
    now = time.time_ns()
    for n, r in enumerate(rows):
        run = f"{prefix} {'after' if r['side'] == FULL_SIDE else r['side']}"
        tid = hashlib.md5(f"{run}|{r['set']}|{r['idx']}|{r['run']}".encode()).hexdigest()
        correct = r["fired"] == r["should_trigger"]
        span = {
            "traceId": tid,
            "spanId": tid[:16],
            "name": "trigger-run",
            "kind": 1,
            "startTimeUnixNano": str(now + n),
            "endTimeUnixNano": str(now + n + 1000),
            "attributes": [
                attr("langfuse.trace.name", f"trigger {r['set']}"),
                attr("langfuse.trace.input", {"query": r["query"]}),
                attr("langfuse.trace.output", {"skills": r["skills"], "fired": r["fired"]}),
                attr("langfuse.trace.tags", ["oes-stage-4", "trigger-eval", r["side"], r["set"]]),
                attr("langfuse.trace.metadata.cost_usd", str(r["cost"])),
                attr("langfuse.trace.metadata.first_tool", str(r["first_tool"])),
                # v4 events_only: an experiment is built from these span attributes
                attr("langfuse.experiment.id", hashlib.md5(run.encode()).hexdigest()[:16]),
                attr("langfuse.experiment.name", run),
                attr("langfuse.experiment.dataset.id", ds_id),
                attr("langfuse.experiment.item.id", f"{dataset}-{r['set']}-{r['idx']:02d}"),
                attr(
                    "langfuse.experiment.item.expected_output",
                    {"skill": r["set"], "should_trigger": r["should_trigger"]},
                ),
                attr("langfuse.experiment.item.root_observation_id", tid[:16]),
                attr("langfuse.observation.input", {"query": r["query"]}),
                attr("langfuse.observation.output", {"skills": r["skills"], "fired": r["fired"]}),
            ],
        }
        post(
            "/api/public/otel/v1/traces",
            {
                "resourceSpans": [
                    {
                        "resource": {"attributes": [attr("service.name", "skillery-trigger-eval")]},
                        "scopeSpans": [{"scope": {"name": "trigger_upload"}, "spans": [span]}],
                    }
                ]
            },
        )
        for name, v in (
            ("fired", r["fired"]),
            ("correct", correct),
        ):  # fixed score id: a re-run overwrites, never duplicates
            post(
                "/api/public/scores",
                {
                    "id": f"{tid}-{name}",
                    "traceId": tid,
                    "observationId": tid[:16],
                    "name": name,
                    "value": 1 if v else 0,
                    "dataType": "NUMERIC",
                },
            )
    print(f"uploaded {len(rows)} runs, {len(items)} items to {dataset}")


if __name__ == "__main__":
    main(sys.argv[1:])
