"""The accept step (tools/scenarios/baseline.py, scenario-runner D-9, INV-3): one example per path.

Paths of INV-3: create (first accept), update (after PASS), replace (cost rise with a DEC naming the
scenario), delete (file removed, then NO-BASELINE), bulk (one scenario per call: tests/test_scenario_cli.py),
internal (`compare` writes nothing). No model runs; records are stubs."""

import json

import pytest

from tools.scenarios import baseline, compare
from tools.scenarios.refusal import Refused

POLICY = compare.Policy(margin=0.15, runs=3, score_tolerance=0.0, max_reruns=2)
LIMITS = {"roles": {"lead": "m"}, "max_sessions": 1, "max_workers": 2, "max_review_runs": 1}
MODELS = {"lead": "claude-opus-5-5"}
CLI = "2.1.347 (Claude Code)"


def rec(score=1.0, cost=0.80, **kw):
    base = {
        "kind": "final",
        "run_id": "r",
        "scenario": "demo",
        "covers_hash": "H1",
        "status": "ok",
        "score": score,
        "cost_usd": cost,
        "models": MODELS,
        "cli": CLI,
        "sessions": 1,
        "workers": 0,
        "review_runs": 0,
        "decisions": 2,
        "start_tokens": 100,
    }
    return {**base, **kw}


def judge(records, existing, **kw):
    return compare.compare("demo", records, existing, POLICY, "H1", LIMITS, **kw)


def three(**kw):
    return [rec(**kw) for _ in range(3)]


def test_create_writes_the_first_baseline_from_no_baseline(tmp_path):
    verdict = judge(three(), None)
    assert verdict.code == "NO-BASELINE"
    path = baseline.accept(tmp_path, "demo", verdict, "H1")
    assert path == tmp_path / "baseline.json"
    data = json.loads(path.read_text())
    assert data["scenario"] == "demo"
    assert data["covers_hash"] == "H1"
    assert data["runs"] == 3
    assert data["models"] == MODELS
    assert data["cli"] == CLI
    assert data["accepted"] is None
    assert data["medians"]["score"] == 1.0
    assert data["medians"]["cost_usd"] == 0.80
    assert baseline.load(tmp_path) == data


def test_medians_come_from_the_scored_records_only(tmp_path):
    records = [
        rec(cost=9.0, status="infra", score=None),
        rec(cost=0.5),
        rec(cost=0.7, score=0.5),
        rec(cost=0.9),
    ]
    verdict = judge(records, None)
    data = json.loads(baseline.accept(tmp_path, "demo", verdict, "H1").read_text())
    assert data["medians"]["cost_usd"] == 0.7
    assert data["medians"]["score"] == 1.0
    assert data["medians"]["decisions"] == 2
    assert data["medians"]["start_tokens"] == 100


def test_update_after_pass_replaces_the_file_with_the_new_medians(tmp_path):
    baseline.accept(tmp_path, "demo", judge(three(), None), "H1")
    verdict = judge(three(cost=0.85), baseline.load(tmp_path))
    assert verdict.code == "PASS"
    baseline.accept(tmp_path, "demo", verdict, "H1")
    assert baseline.load(tmp_path)["medians"]["cost_usd"] == 0.85


def test_replace_a_cost_rise_with_a_decision_that_names_the_scenario(tmp_path):
    baseline.accept(tmp_path, "demo", judge(three(), None), "H1")
    texts = ["- **DEC-4** demo may cost more: the owner accepts.\n"]
    verdict = judge(three(cost=0.98), baseline.load(tmp_path), accept="chg:DEC-4", texts=texts)
    baseline.accept(tmp_path, "demo", verdict, "H1")
    data = baseline.load(tmp_path)
    assert data["medians"]["cost_usd"] == 0.98
    assert data["accepted"] == "chg:DEC-4"


def test_delete_then_accept_is_a_first_baseline_again(tmp_path):
    baseline.accept(tmp_path, "demo", judge(three(), None), "H1")
    (tmp_path / "baseline.json").unlink()
    assert baseline.load(tmp_path) is None
    verdict = judge(three(cost=2.0), baseline.load(tmp_path))
    assert verdict.code == "NO-BASELINE"
    baseline.accept(tmp_path, "demo", verdict, "H1")
    assert baseline.load(tmp_path)["medians"]["cost_usd"] == 2.0


@pytest.mark.parametrize(
    "make",
    [
        lambda e: judge(three(score=0.5), e),  # FAIL score
        lambda e: judge(three(workers=9), e),  # FAIL limit
        lambda e: judge(three(cost=0.98), e),  # FAIL cost, no decision
        lambda e: judge(three(cost=0.98), e, accept="c:DEC-4", texts=["- **DEC-4** other\n"]),
        lambda e: judge(three(cli="3.0"), e),  # INCOMPARABLE
        lambda e: judge([rec(covers_hash="OLD"), rec(), rec()], e),  # STALE
        lambda e: judge([rec(), rec()], e),  # INSUFFICIENT
    ],
)
def test_every_other_verdict_is_refused_and_the_baseline_is_unchanged(tmp_path, make):
    baseline.accept(tmp_path, "demo", judge(three(), None), "H1")
    before = (tmp_path / "baseline.json").read_bytes()
    with pytest.raises(Refused):
        baseline.accept(tmp_path, "demo", make(baseline.load(tmp_path)), "H1")
    assert (tmp_path / "baseline.json").read_bytes() == before


def test_a_refused_first_accept_leaves_no_file(tmp_path):
    with pytest.raises(Refused):
        baseline.accept(tmp_path, "demo", judge([rec(), rec()], None), "H1")
    assert list(tmp_path.iterdir()) == []


def test_a_no_baseline_verdict_is_refused_when_a_baseline_now_exists(tmp_path):
    stale = judge(three(), None)
    baseline.accept(tmp_path, "demo", judge(three(), None), "H1")
    with pytest.raises(Refused, match="exists"):
        baseline.accept(tmp_path, "demo", stale, "H1")


def test_a_verdict_without_the_policy_runs_is_refused(tmp_path):
    forged = compare.Verdict("PASS", "PASS demo", records=(rec(),))
    with pytest.raises(Refused):
        baseline.accept(tmp_path, "demo", forged, "H1", runs=3)
    assert list(tmp_path.iterdir()) == []


def test_compare_never_writes_the_baseline(tmp_path):
    baseline.accept(tmp_path, "demo", judge(three(), None), "H1")
    before = sorted((p.name, p.read_bytes()) for p in tmp_path.iterdir())
    for records in (three(), three(cost=5.0), [rec()]):
        judge(records, baseline.load(tmp_path))
    assert sorted((p.name, p.read_bytes()) for p in tmp_path.iterdir()) == before


def test_an_unreadable_baseline_refuses_rather_than_reading_as_none(tmp_path):
    (tmp_path / "baseline.json").write_text("{not json")
    with pytest.raises(Refused):
        baseline.load(tmp_path)
    (tmp_path / "baseline.json").write_text("[]")
    with pytest.raises(Refused):
        baseline.load(tmp_path)


def test_the_write_is_atomic_and_leaves_no_temporary_file(tmp_path):
    baseline.accept(tmp_path, "demo", judge(three(), None), "H1")
    assert [p.name for p in tmp_path.iterdir()] == ["baseline.json"]
