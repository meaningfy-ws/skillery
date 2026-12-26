"""The `upload` subcommand: final records to Langfuse as one experiment (scenario-runner D-11).

One trace per final record of the scenario, experiment `<scenario> <bundle_version>`, tags `skill:`,
`bundle:`, `scenario:` and one `phase:` per token key; scores `score` and `cost_usd`. Trace ids come
from the record (scenario, `started`, index, `run_id`), so a re-upload overwrites and a new run or a
re-baseline never collides. A span is built from a fixed list of record fields, never from the whole
record, so nothing else (a token, a stray field) reaches Langfuse. Refuses without keys, on an
`invalid` record and when Langfuse answers an error. Exit 0 uploaded, 2 refused.
"""

import hashlib
import json
import time
from typing import Callable, Optional

from tools.langfuse_route import PostRefused, attr, post
from tools.scenarios import approvals, layout, record
from tools.scenarios.refusal import Refused
from tools.scenarios.run import Deps

KEYS = ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")
DATASET = "scenarios"
METADATA = (
    "run_id",
    "approval",
    "status",
    "cli",
    "covers_hash",
    "models",
    "sessions",
    "workers",
    "review_runs",
    "marks",
    "start_tokens",
    "decisions",
    "tokens",
)


def trace_id(rec: dict, index: int) -> str:
    """32 hex characters from the run's scenario, start, position and `run_id`."""
    seed = f"{rec['scenario']}|{rec.get('started')}|{index}|{rec['run_id']}"
    return hashlib.sha256(seed.encode()).hexdigest()[:32]


def tags(scenario, rec: dict) -> list:
    return (
        [f"skill:{name}" for name in scenario.covers]
        + [f"bundle:{name}" for name in scenario.bundles]
        + [f"scenario:{scenario.id}"]
        + [f"phase:{key}" for key in sorted(rec.get("tokens") or {})]
    )


def span(scenario, rec: dict, index: int, dataset_id: str, start: int) -> dict:
    tid, experiment = trace_id(rec, index), f"{scenario.id} {rec['bundle_version']}"
    output = {"status": rec["status"], "score": rec.get("score"), "cost_usd": rec.get("cost_usd")}
    expected = {"scenario": scenario.id}
    attributes = [
        attr("langfuse.trace.name", f"scenario {scenario.id}"),
        attr(
            "langfuse.trace.input", {"scenario": scenario.id, "covers_hash": rec.get("covers_hash")}
        ),
        attr("langfuse.trace.output", output),
        attr("langfuse.trace.tags", tags(scenario, rec)),
        attr("langfuse.experiment.id", hashlib.sha256(experiment.encode()).hexdigest()[:16]),
        attr("langfuse.experiment.name", experiment),
        attr("langfuse.experiment.dataset.id", dataset_id),
        attr("langfuse.experiment.item.id", f"{DATASET}-{scenario.id}"),
        attr("langfuse.experiment.item.expected_output", expected),
        attr("langfuse.experiment.item.root_observation_id", tid[:16]),
        attr("langfuse.observation.input", {"scenario": scenario.id}),
        attr("langfuse.observation.output", output),
    ]
    attributes += [
        attr(f"langfuse.trace.metadata.{key}", rec[key])
        for key in METADATA
        if rec.get(key) is not None
    ]
    return {
        "traceId": tid,
        "spanId": tid[:16],
        "name": "scenario-run",
        "kind": 1,
        "startTimeUnixNano": str(start),
        "endTimeUnixNano": str(start + 1000),
        "attributes": attributes,
    }


def refusal(env, records) -> Optional[str]:
    missing = [key for key in KEYS if not env.get(key)]
    if missing:
        return f"REFUSED missing Langfuse setting {missing[0]}"
    if not records:
        return "REFUSED no final record to upload"
    if any(r.get("status") == "invalid" for r in records):
        return (
            "REFUSED an invalid record blocks upload (the login may have leaked into a transcript)"
        )
    return None


def upload(scenario, records, post_fn: Callable) -> int:
    """Post the dataset, one trace per record and its scores; returns the number of traces."""
    _, body = post_fn(
        "/api/public/datasets",
        {"name": DATASET, "description": "Skill scenario runs (tools/scenario_run.py)."},
    )
    dataset_id = json.loads(body)["id"]
    post_fn(
        "/api/public/dataset-items",
        {
            "datasetName": DATASET,
            "id": f"{DATASET}-{scenario.id}",
            "input": {"scenario": scenario.id},
            "expectedOutput": {"scenario": scenario.id},
            "metadata": {"covers": list(scenario.covers)},
        },
    )
    now = time.time_ns()
    for index, rec in enumerate(records):
        item = span(scenario, rec, index, dataset_id, now + index)
        post_fn(
            "/api/public/otel/v1/traces",
            {
                "resourceSpans": [
                    {
                        "resource": {"attributes": [attr("service.name", "skillery-scenario-run")]},
                        "scopeSpans": [{"scope": {"name": "scenario_upload"}, "spans": [item]}],
                    }
                ]
            },
        )
        for name in ("score", "cost_usd"):
            value = rec.get("score") if name == "score" else rec.get("cost_usd")
            if value is not None:  # a fixed score id: a re-upload overwrites, never duplicates
                post_fn(
                    "/api/public/scores",
                    {
                        "id": f"{item['traceId']}-{name}",
                        "traceId": item["traceId"],
                        "observationId": item["spanId"],
                        "name": name,
                        "value": value,
                        "dataType": "NUMERIC",
                    },
                )
    return len(records)


def upload_command(
    change: str, scenario_dir, deps: Deps, post_fn: Optional[Callable] = None
) -> int:
    post_fn = post_fn or post  # looked up at call time, so a test can replace the module's `post`
    try:
        try:
            scenario = layout.load_scenario(scenario_dir)
        except (layout.LayoutError, OSError) as exc:
            raise Refused(f"REFUSED {exc}") from exc
        records = record.finals(approvals.evidence_path(change, deps.repo), scenario.id)
        problem = refusal(deps.env, records)
        if problem:
            raise Refused(problem)
        try:
            count = upload(scenario, records, post_fn)
        except PostRefused as exc:
            raise Refused(f"REFUSED {exc}") from exc
    except Refused as exc:
        deps.out(str(exc))
        return 2
    deps.out(f"UPLOADED {count} runs of {scenario.id} to {DATASET}")
    return 0
