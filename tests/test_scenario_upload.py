"""The `upload` subcommand (tools/scenarios/upload.py, scenario-runner D-11, DEC-2, DEC-4).

No network: `post` is a recording stub; the keys are fake environment values."""

import io
import json
import stat
import urllib.error

import pytest

from tools import scenario_run
from tools.scenarios import upload
from tools.scenarios.run import Deps

SECRET = "sk-ant-FAKE-ACCESS"
KEYS = {
    "LANGFUSE_BASE_URL": "http://lf.invalid",
    "LANGFUSE_PUBLIC_KEY": "pk",
    "LANGFUSE_SECRET_KEY": "sk",
}
EVIDENCE = "openspec/changes/chg/evidence/scenario-runs.jsonl"


def final(run_id, started="2026-12-15T10:00:00+00:00", status="ok", score=1.0, cost=0.5, **extra):
    return {
        "kind": "final",
        "run_id": run_id,
        "scenario": "demo",
        "covers_hash": "h",
        "bundle_version": "9.9.9",
        "cli": "2.0",
        "approval": "A-1",
        "started": started,
        "status": status,
        "score": score,
        "decisions": 2,
        "models": {"lead": "claude-opus-5-5"},
        "sessions": 1,
        "workers": 0,
        "review_runs": 0,
        "tokens": {"shaping/1": 100, "-/-": 5},
        "marks": 1,
        "start_tokens": 7,
        "cost_usd": cost,
        **extra,
    }


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """The developer's shell may hold real Langfuse keys: drop them and refuse any socket use."""
    for name in list(__import__("os").environ):
        if name.startswith("LANGFUSE") or name.startswith("CC_LANGFUSE"):
            monkeypatch.delenv(name)

    def refuse(*args, **kwargs):
        raise AssertionError("a test reached the network")

    monkeypatch.setattr("urllib.request.urlopen", refuse)


@pytest.fixture
def world(tmp_path):
    repo = tmp_path / "repo"
    (repo / "openspec/changes/chg/evidence").mkdir(parents=True)
    scn = tmp_path / "scn"
    (scn / "input").mkdir(parents=True)
    (scn / "expected.md").write_text("e")
    (scn / "limits.yaml").write_text(
        "roles:\n  lead: claude-opus-5-5\nmax_sessions: 1\nmax_workers: 0\nmax_review_runs: 0\n"
    )
    (scn / "scenario.yaml").write_text(
        "id: demo\nentry: x\ncovers: [skill-a, skill-b]\nbundles: [bundle-x]\n"
        "prompt: go\nallowed_tools: [Read]\nmax_turns: 3\n"
    )
    score = scn / "score"
    score.write_text("#!/bin/sh\necho 'score: 1'\n")
    score.chmod(score.stat().st_mode | stat.S_IEXEC)
    calls, out = [], []

    def post(path, body):
        calls.append((path, body))
        return 200, json.dumps({"id": "ds-1"})

    def write(*records):
        (repo / EVIDENCE).write_text("".join(json.dumps(r) + "\n" for r in records))

    deps = Deps(repo=repo, env=dict(KEYS), out=out.append)
    return {"deps": deps, "scn": scn, "calls": calls, "out": out, "post": post, "write": write}


def go(w, change="chg"):
    return upload.upload_command(change, w["scn"], w["deps"], post_fn=w["post"])


def spans(w):
    return [
        s
        for p, b in w["calls"]
        if p.endswith("/otel/v1/traces")
        for r in b["resourceSpans"]
        for sc in r["scopeSpans"]
        for s in sc["spans"]
    ]


def attrs(span):
    return {a["key"]: a["value"] for a in span["attributes"]}


def text(value):
    return value.get("stringValue") or [v["stringValue"] for v in value["arrayValue"]["values"]]


def test_each_final_record_becomes_one_span_named_for_the_experiment(world):
    world["write"](final("r1"), final("r2", started="2026-12-15T11:00:00+00:00"))
    assert go(world) == 0
    found = spans(world)
    assert len(found) == 2
    assert {text(attrs(s)["langfuse.experiment.name"]) for s in found} == {"demo 9.9.9"}


def test_tags_name_skills_bundle_scenario_and_each_phase(world):
    world["write"](final("r1"))
    go(world)
    tags = text(attrs(spans(world)[0])["langfuse.trace.tags"])
    assert set(tags) == {
        "skill:skill-a",
        "skill:skill-b",
        "bundle:bundle-x",
        "scenario:demo",
        "phase:shaping/1",
        "phase:-/-",
    }


def test_scores_are_score_and_cost_usd(world):
    world["write"](final("r1", score=0.5, cost=0.25))
    go(world)
    scores = {b["name"]: b["value"] for p, b in world["calls"] if p.endswith("/scores")}
    assert scores == {"score": 0.5, "cost_usd": 0.25}


def test_a_run_with_no_score_posts_no_score_but_its_cost(world):
    world["write"](final("r1", status="error", score=None))
    go(world)
    assert {b["name"] for p, b in world["calls"] if p.endswith("/scores")} == {"cost_usd"}


def test_ids_differ_across_runs_and_across_a_rebaseline(world):
    world["write"](final("r1"), final("r2"), final("r3", started="2026-12-16T10:00:00+00:00"))
    go(world)
    ids = [s["traceId"] for s in spans(world)]
    assert len(set(ids)) == 3
    assert all(len(i) == 32 for i in ids)
    assert all(s["spanId"] == s["traceId"][:16] for s in spans(world))


def test_the_same_record_gets_the_same_id_on_a_second_upload(world):
    world["write"](final("r1"))
    go(world)
    first = spans(world)[0]["traceId"]
    world["calls"].clear()
    go(world)
    assert spans(world)[0]["traceId"] == first


def test_no_span_holds_the_token(world):
    world["write"](final("r1", leaked=SECRET, note=f"token {SECRET}"))
    assert go(world) == 0
    assert SECRET not in json.dumps(world["calls"])


def test_refused_without_keys_posts_nothing(world):
    world["write"](final("r1"))
    world["deps"].env.pop("LANGFUSE_SECRET_KEY")
    assert go(world) == 2
    assert world["calls"] == []
    assert "LANGFUSE_SECRET_KEY" in world["out"][-1]


def test_refused_when_a_record_is_invalid_and_nothing_posts(world):
    world["write"](final("r1"), final("r2", status="invalid"))
    assert go(world) == 2
    assert world["calls"] == []
    assert "invalid" in world["out"][-1]


def test_refused_with_no_final_record(world):
    world["write"]()
    assert go(world) == 2
    assert world["calls"] == []


def test_an_upload_langfuse_refuses_is_a_refusal(world, monkeypatch):
    """#571: exit 2 and one REFUSED line, as every other refusal of the subcommand."""

    def refuse(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 401, "no", {}, io.BytesIO(b"denied"))

    monkeypatch.setattr("urllib.request.urlopen", refuse)
    for name, value in KEYS.items():
        monkeypatch.setenv(name, value)
    world["write"](final("r1"))
    assert upload.upload_command("chg", world["scn"], world["deps"]) == 2
    assert world["out"][-1].startswith("REFUSED")
    assert "401" in world["out"][-1]


def test_the_command_line_routes_to_upload(world, monkeypatch):
    world["write"](final("r1"))
    monkeypatch.setattr(upload, "post", world["post"])
    code = scenario_run.main(
        ["upload", "--change", "chg", "--scenario", str(world["scn"])], world["deps"]
    )
    assert code == 0
    assert len(spans(world)) == 1
