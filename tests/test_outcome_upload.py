"""tools/outcome_upload.py: the evidence-scope cases and their runs go to Langfuse (evidence-scope D-9).

No network: `post` is a recording stub; the keys are fake environment values."""

import json

import pytest

from tools import outcome_upload

KEYS = {
    "LANGFUSE_BASE_URL": "http://lf.invalid",
    "LANGFUSE_PUBLIC_KEY": "pk-FAKE",
    "LANGFUSE_SECRET_KEY": "sk-FAKE",
}
PASS_SENTENCE = "PASS if the report states the missing fact outside `Evidence:`."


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
    cases = tmp_path / "cases"
    for n in (1, 2):
        graders = cases / f"c-{n}" / "graders"
        graders.mkdir(parents=True)
        (cases / f"c-{n}" / "prompt.md").write_text(f"Prompt of case {n}.\n")
        (graders / "outcome.md").write_text(
            f"---\ntype: llm\n---\n\n{PASS_SENTENCE}\nA second line.\n\n"
            "FAIL if it is only inside `Evidence:`.\n"
        )
        (graders / "skill-fired.md").write_text("---\ntype: tool_used\ntool: Skill\n---\n")
    calls, out = [], []

    def post(path, body):
        calls.append((path, body))
        return 200, json.dumps({"id": "ds-1"})

    def write(*rows):
        f = tmp_path / "results.jsonl"
        f.write_text("".join(json.dumps(r) + "\n" for r in rows))
        return f

    return {
        "cases": cases,
        "calls": calls,
        "out": out,
        "post": post,
        "write": write,
        "env": dict(KEYS),
    }


def row(case="c-1", run=1, **extra):
    return {
        "case": case,
        "run": run,
        "skill_fired": True,
        "outcome": True,
        "cost": 0.01,
        "report": "Status: done",
        **extra,
    }


def dataset(w):
    return outcome_upload.dataset_command(w["cases"], w["env"], w["post"], w["out"].append)


def runs(w, f, experiment="evidence-scope calibration"):
    return outcome_upload.runs_command(
        w["cases"], experiment, f, w["env"], w["post"], w["out"].append
    )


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
    return {a["key"]: a["value"].get("stringValue") for a in span["attributes"]}


def test_dataset_has_one_item_per_case_with_prompt_in_and_pass_sentence_out(world):
    assert dataset(world) == 0
    items = {b["id"]: b for p, b in world["calls"] if p.endswith("/dataset-items")}
    assert set(items) == {"evidence-scope-c-1", "evidence-scope-c-2"}
    item = items["evidence-scope-c-1"]
    assert item["datasetName"] == "evidence-scope"
    assert item["input"] == {"prompt": "Prompt of case 1.\n"}
    assert item["expectedOutput"] == {"pass": PASS_SENTENCE + "\nA second line."}


def test_dataset_creates_the_dataset_first(world):
    dataset(world)
    assert world["calls"][0][0].endswith("/datasets")
    assert world["calls"][0][1]["name"] == "evidence-scope"


def test_each_run_is_one_span_in_the_named_experiment(world):
    assert runs(world, world["write"](row(run=1), row(run=2), row("c-2"))) == 0
    found = spans(world)
    assert len(found) == 3
    assert {attrs(s)["langfuse.experiment.name"] for s in found} == {"evidence-scope calibration"}
    assert {attrs(s)["langfuse.experiment.item.id"] for s in found} == {
        "evidence-scope-c-1",
        "evidence-scope-c-2",
    }


def test_scores_are_skill_fired_outcome_and_cost_usd(world):
    runs(world, world["write"](row(skill_fired=False, outcome=False, cost=0.25)))
    scores = {b["name"]: b["value"] for p, b in world["calls"] if p.endswith("/scores")}
    assert scores == {"skill-fired": 0, "outcome": 0, "cost_usd": 0.25}


def test_a_run_with_no_outcome_posts_no_outcome_score(world):
    runs(world, world["write"](row(outcome=None)))
    assert {b["name"] for p, b in world["calls"] if p.endswith("/scores")} == {
        "skill-fired",
        "cost_usd",
    }


def test_the_same_run_gets_the_same_ids_on_a_second_upload(world):
    f = world["write"](row())
    runs(world, f)
    first = [b.get("id") or b["traceId"] for p, b in world["calls"] if p.endswith("/scores")] + [
        s["traceId"] for s in spans(world)
    ]
    world["calls"].clear()
    runs(world, f)
    again = [b.get("id") or b["traceId"] for p, b in world["calls"] if p.endswith("/scores")] + [
        s["traceId"] for s in spans(world)
    ]
    assert first == again


def test_no_path_or_key_outside_the_case_reaches_the_stub(world):
    f = world["write"](
        row(
            cwd="/home/someone/secret-dir",
            env={"X": "y"},
            token="sk-ant-FAKE",
            report="saw sk-FAKE and pk-FAKE in /home/someone",
        )
    )
    dataset(world)
    runs(world, f)
    sent = json.dumps(world["calls"])
    assert "/home/someone/secret-dir" not in sent
    assert "sk-ant-FAKE" not in sent
    assert "sk-FAKE" not in sent
    assert "pk-FAKE" not in sent
    assert str(world["cases"]) not in sent


def test_no_keys_no_upload(world):
    world["env"].pop("LANGFUSE_SECRET_KEY")
    assert dataset(world) == 2
    assert runs(world, world["write"](row())) == 2
    assert world["calls"] == []
    assert "LANGFUSE_SECRET_KEY" in world["out"][-1]


def test_a_result_for_an_unknown_case_posts_nothing(world):
    assert runs(world, world["write"](row(), row("c-9"))) == 2
    assert world["calls"] == []
    assert "c-9" in world["out"][-1]


def test_a_case_with_no_pass_sentence_is_refused(world):
    (world["cases"] / "c-2" / "graders" / "outcome.md").write_text("---\ntype: llm\n---\nnothing\n")
    assert dataset(world) == 2
    assert world["calls"] == []


def test_the_command_line_routes_both_commands(world, monkeypatch):
    monkeypatch.setattr(outcome_upload, "post", world["post"])
    assert outcome_upload.main(["dataset", str(world["cases"])], env=world["env"]) == 0
    f = world["write"](row())
    assert (
        outcome_upload.main(
            ["runs", str(world["cases"]), "evidence-scope before", str(f)], env=world["env"]
        )
        == 0
    )
    assert len(spans(world)) == 1
