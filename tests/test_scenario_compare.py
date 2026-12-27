"""The compare step (tools/scenarios/compare.py, scenario-runner D-8, DEC-5, DEC-20), on stub records.

No model runs and no file but the policy: records and baselines are dicts built here."""

import itertools
from dataclasses import dataclass, field

import pytest

from tools.scenarios import compare
from tools.scenarios.refusal import Refused

POLICY = compare.Policy(margin=0.15, runs=3, score_tolerance=0.0, max_reruns=2)
LIMITS = {
    "roles": {"lead": "claude-opus-5-5"},
    "max_sessions": 1,
    "max_workers": 2,
    "max_review_runs": 1,
}
MODELS = {"lead": "claude-opus-5-5"}
CLI = "2.1.347 (Claude Code)"
BASELINE = {
    "covers_hash": "H0",
    "models": MODELS,
    "cli": CLI,
    "runs": 3,
    "accepted": None,
    "medians": {"score": 1.0, "cost_usd": 0.80},
}


@dataclass(frozen=True)
class _RunFields:
    h: str = "H1"
    status: str = "ok"
    models: object = field(default_factory=lambda: MODELS)
    cli: object = CLI
    sessions: int = 1
    workers: int = 0
    review_runs: int = 0


_RUN_NUMBERS = itertools.count(1)


def rec(score=1.0, cost=0.80, **fields):
    given = _RunFields(**fields)
    return {
        "kind": "final",
        "run_id": f"r{next(_RUN_NUMBERS)}",
        "scenario": "shape-lint-size",
        "covers_hash": given.h,
        "status": given.status,
        "score": score,
        "cost_usd": cost,
        "models": given.models,
        "cli": given.cli,
        "sessions": given.sessions,
        "workers": given.workers,
        "review_runs": given.review_runs,
    }


def three(**kw):
    return [rec(**kw) for _ in range(3)]


@dataclass(frozen=True)
class _VerdictOptions:
    accept: object = None
    texts: tuple = ()
    limits: object = field(default_factory=lambda: LIMITS)
    h: str = "H1"


def verdict(records, baseline=BASELINE, **options):
    given = _VerdictOptions(**options)
    return compare.compare(
        "shape-lint-size",
        records,
        baseline,
        POLICY,
        given.h,
        given.limits,
        accept=given.accept,
        texts=given.texts,
    )


def test_example_2_cost_rise_beyond_the_margin_fails_with_both_figures_and_the_covers_line():
    v = verdict(three(cost=0.98))
    assert v.code == "FAIL cost"
    assert v.exit_code == 1
    assert v.line == (
        "FAIL shape-lint-size score 1.00→1.00 cost $0.80→$0.98 (+22 %) limits ok non-ok 0 "
        "covers: lead=claude-opus-5-5, CLI 2.1.347; not other inputs"
    )


def test_example_2_with_a_decision_naming_the_scenario_passes():
    texts = ["- **DEC-4** The cost of shape-lint-size rises by a fifth: owner approves.\n"]
    v = verdict(three(cost=0.98), accept="skill-types:DEC-4", texts=texts)
    assert v.code == "PASS"
    assert v.exit_code == 0
    assert v.accepted == "skill-types:DEC-4"
    assert v.line.startswith("PASS shape-lint-size score 1.00→1.00 cost $0.80→$0.98 (+22 %)")


def test_a_decision_that_does_not_name_the_scenario_leaves_the_fail():
    texts = ["- **DEC-4** The cost of another-scenario rises: owner approves.\n"]
    v = verdict(three(cost=0.98), accept="skill-types:DEC-4", texts=texts)
    assert v.code == "FAIL cost"
    assert v.accepted is None
    assert "DEC-4" in v.line


def test_a_decision_number_is_matched_whole_not_as_a_prefix():
    texts = ["- **DEC-40** shape-lint-size may cost more.\n"]
    assert verdict(three(cost=0.98), accept="c:DEC-4", texts=texts).code == "FAIL cost"


def test_a_decision_paragraph_may_name_the_scenario_on_a_later_line_and_in_design_style():
    texts = [
        '- <a id="dec-4"></a>**DEC-4 (by recommendation).** Cost rises for\n  shape-lint-size by a fifth.\n\n'
        "- **DEC-5** other.\n"
    ]
    assert verdict(three(cost=0.98), accept="c:DEC-4", texts=texts).code == "PASS"
    # a name in the next item does not count
    texts = ["- **DEC-4** Cost rises.\n- **DEC-5** shape-lint-size is meant here.\n"]
    assert verdict(three(cost=0.98), accept="c:DEC-4", texts=texts).code == "FAIL cost"


def test_accept_never_hides_a_score_or_limit_failure():
    texts = ["- **DEC-4** shape-lint-size\n"]
    assert verdict(three(score=0.5, cost=0.98), accept="c:DEC-4", texts=texts).code == "FAIL score"


def test_exactly_at_the_margin_passes():
    assert verdict(three(cost=0.92)).code == "PASS"
    assert verdict(three(cost=0.9201)).code == "FAIL cost"


def test_stale_when_an_ok_record_among_the_latest_has_an_older_hash():
    v = verdict([rec(h="OLD"), rec(), rec()])
    assert v.code == "STALE"
    assert v.exit_code == 1
    assert v.line.startswith("STALE shape-lint-size")
    assert "rerun" in v.line


def test_only_the_latest_runs_ok_records_count():
    v = verdict([rec(h="OLD", score=0.0, cost=9.0), *three()])
    assert v.code == "PASS"


def test_stale_comes_before_insufficient():
    assert verdict([rec(h="OLD"), rec()]).code == "STALE"


def test_insufficient_when_fewer_ok_records_than_the_policy_runs():
    v = verdict([rec(), rec()])
    assert v.code == "INSUFFICIENT"
    assert v.exit_code == 1
    assert "2 of 3" in v.line


def test_insufficient_comes_before_no_baseline():
    assert verdict([rec()], baseline=None).code == "INSUFFICIENT"


def test_non_ok_records_are_counted_and_never_scored():
    records = [
        rec(status="infra", score=None, cost=2.0),
        rec(status="invalid", score=None),
        *three(),
    ]
    v = verdict(records)
    assert v.code == "PASS"
    assert "non-ok 2" in v.line
    assert verdict([rec(status="error"), rec(), rec()]).code == "INSUFFICIENT"


def test_non_ok_records_of_an_older_hash_are_not_counted():
    assert "non-ok 0" in verdict([rec(status="infra", h="OLD", score=None), *three()]).line


def test_no_baseline_exits_zero_and_still_says_what_it_covers():
    v = verdict(three(), baseline=None)
    assert v.code == "NO-BASELINE"
    assert v.exit_code == 0
    assert v.line.endswith("covers: lead=claude-opus-5-5, CLI 2.1.347; not other inputs")


def test_incomparable_when_the_models_or_the_cli_differ():
    other = {"lead": "claude-sonnet-5-5"}
    v = verdict(three(models=other))
    assert v.code == "INCOMPARABLE"
    assert v.exit_code == 1
    assert "new baseline" in v.line
    assert verdict(three(cli="2.2.0 (Claude Code)")).code == "INCOMPARABLE"
    assert verdict([rec(), rec(), rec(cli="2.2.0 (Claude Code)")]).code == "INCOMPARABLE"


def test_incomparable_comes_before_the_score_check():
    assert verdict(three(models={"lead": "x"}, score=0.0)).code == "INCOMPARABLE"


def test_score_uses_the_median_and_the_policy_tolerance():
    assert verdict([rec(score=0.0), rec(score=1.0), rec(score=1.0)]).code == "PASS"  # median 1.0
    v = verdict([rec(score=0.5), rec(score=0.5), rec(score=1.0)])
    assert v.code == "FAIL score"
    assert "1.00→0.50" in v.line
    tolerant = compare.Policy(margin=0.15, runs=3, score_tolerance=0.1, max_reruns=2)
    ok = compare.compare("shape-lint-size", three(score=0.95), BASELINE, tolerant, "H1", LIMITS)
    assert ok.code == "PASS"
    assert (
        compare.compare("shape-lint-size", three(score=0.85), BASELINE, tolerant, "H1", LIMITS).code
        == "FAIL score"
    )


def test_a_better_score_never_fails():
    base = {**BASELINE, "medians": {"score": 0.5, "cost_usd": 0.8}}
    assert verdict(three(score=1.0), baseline=base).code == "PASS"


@pytest.mark.parametrize(
    "field, value, name",
    [
        ("sessions", 2, "max_sessions"),
        ("workers", 3, "max_workers"),
        ("review_runs", 2, "max_review_runs"),
    ],
)
def test_a_broken_structural_limit_fails_and_names_it(field, value, name):
    v = verdict([rec(**{field: value}), rec(), rec()])  # one run is enough: the limit is structural
    assert v.code == f"FAIL limit {name}"
    assert v.exit_code == 1
    assert f"limits FAIL {name}" in v.line


def test_a_limit_at_its_maximum_holds():
    assert verdict(three(sessions=1, workers=2, review_runs=1)).code == "PASS"


def test_a_limit_breach_is_reported_before_cost():
    assert verdict(three(workers=9, cost=5.0)).code == "FAIL limit max_workers"


def test_score_failure_is_reported_before_limit_and_cost():
    assert verdict(three(score=0.0, workers=9, cost=5.0)).code == "FAIL score"


def test_a_zero_cost_baseline_does_not_divide_by_zero():
    base = {**BASELINE, "medians": {"score": 1.0, "cost_usd": 0.0}}
    assert verdict(three(cost=0.0), baseline=base).code == "PASS"
    assert verdict(three(cost=0.1), baseline=base).code == "FAIL cost"


def test_every_verdict_line_names_models_and_cli():
    for v in (
        verdict([rec()]),
        verdict(three()),
        verdict(three(), baseline=None),
        verdict([rec(h="OLD")]),
    ):
        assert "covers: " in v.line
        assert "CLI 2.1.347; not other inputs" in v.line


def test_the_verdict_carries_the_records_it_scored_for_accept():
    records = [rec(status="infra", score=None), *three()]
    assert [r["run_id"] for r in verdict(records).records] == [r["run_id"] for r in records[1:]]


def test_parse_accept_needs_change_and_dec():
    assert compare.parse_accept("skill-types:DEC-4") == ("skill-types", "DEC-4")
    for bad in ("DEC-4", "skill-types:4", "../x:DEC-4", "a:b:DEC-4", "", "chg:DEC-٤"):
        with pytest.raises(Refused):
            compare.parse_accept(bad)


def test_decision_texts_read_the_change_and_its_archived_copy(tmp_path):
    base = tmp_path / "openspec" / "changes"
    (base / "chg").mkdir(parents=True)
    (base / "chg" / "proposal.md").write_text("live proposal")
    (base / "archive" / "2026-01-01-chg").mkdir(parents=True)
    (base / "archive" / "2026-01-01-chg" / "design.md").write_text("archived design")
    (base / "archive" / "2026-01-01-other").mkdir()
    (base / "archive" / "2026-01-01-other" / "design.md").write_text("not mine")
    assert sorted(compare.decision_texts(tmp_path, "chg")) == ["archived design", "live proposal"]


def test_decision_texts_of_an_unknown_change_is_empty(tmp_path):
    assert compare.decision_texts(tmp_path, "ghost") == []


def test_load_policy_reads_the_four_keys(tmp_path):
    path = tmp_path / "policy.yaml"
    path.write_text("margin: 0.15\nruns: 3\nscore_tolerance: 0\nmax_reruns: 2\n")
    assert compare.load_policy(path) == POLICY
    path.write_text("margin: 0.15\nruns: 3\n")
    with pytest.raises(Refused):
        compare.load_policy(path)
