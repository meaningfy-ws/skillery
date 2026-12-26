"""Approvals of the scenario runner (change `scenario-runner`, design D-2, INV-1).

INV-1: no model run starts without a dated row listing its scenario and models with room for its
estimate, nor with `CI` set. The property at the end checks `decide` against an independent oracle
over generated tables; it skips where Hypothesis is missing.
"""

import datetime as dt
import re
from pathlib import Path

import pytest

from tools.scenarios import approvals as ap

REPO = Path(__file__).resolve().parent.parent
TODAY = dt.date(2026, 12, 15)
HEADER = (
    "| Date | Id | Scope | Models | Runs | Cap USD | Ceiling USD |\n|---|---|---|---|---|---|---|\n"
)
ROW = "| 2026-12-15 | A-1 | s/one, s/two | claude-opus-5-5 | 3 | 2.00 | 10.00 |\n"
KW = dict(
    approval_id="A-1",
    scenario="s/one",
    models=("claude-opus-5-5",),
    runs=3,
    baseline_cost=None,
    spent=0.0,
    runs_used=0,
    today=TODAY,
    env={},
)


def decide(text=HEADER + ROW, **over):
    return ap.decide(text, **{**KW, **over})


def test_paths_are_fixed_from_the_change_id():
    assert (
        ap.approvals_path("scenario-runner", REPO)
        == REPO / "openspec/changes/scenario-runner/inputs/approvals.md"
    )
    assert (
        ap.evidence_path("scenario-runner", REPO)
        == REPO / "openspec/changes/scenario-runner/evidence/scenario-runs.jsonl"
    )


@pytest.mark.parametrize("bad", ["", "..", "a/b", "../x", "a b", "/etc", ".hidden"])
def test_a_change_id_that_could_leave_the_folder_is_refused(bad):
    with pytest.raises(ap.Refused):
        ap.approvals_path(bad, REPO)


def test_a_covering_row_allows_and_caps_each_run():
    d = decide()
    assert d.per_run_cap == 2.0
    assert d.estimate == 6.0
    assert d.row.id == "A-1"


def test_per_run_cap_is_the_smaller_of_cap_and_what_is_left():
    d = decide(
        text=HEADER + "| 2026-12-15 | A-1 | s/one | claude-opus-5-5 | 3 | 2.00 | 10.00 |\n",
        baseline_cost=0.5,
        spent=8.5,
    )
    assert d.estimate == 1.5
    assert d.per_run_cap == 1.5


def test_estimate_uses_the_baseline_median_cost_else_the_cap():
    assert decide(baseline_cost=0.5).estimate == 1.5
    assert decide(baseline_cost=None).estimate == 6.0


@pytest.mark.parametrize(
    "text, why",
    [
        (HEADER, "no row"),
        (HEADER + ROW.replace("A-1", "A-2"), "no row"),
        (HEADER + ROW.replace("2026-12-15", "2026-12-16"), "future"),
        (HEADER + ROW.replace("s/one, s/two", "*"), "scope"),
        (HEADER + ROW.replace("s/one, s/two", "s/two"), "scope"),
        (HEADER + ROW.replace("claude-opus-5-5", "*"), "model"),
        (HEADER + ROW.replace("claude-opus-5-5", "claude-haiku-5-5"), "model"),
        (HEADER + "| 2026-12-15 | A-1 | s/one | claude-opus-5-5 | 3 | 2.00 |\n", "malformed"),
        (HEADER + ROW.replace("2026-12-15", "soon"), "malformed"),
        (HEADER + ROW.replace("3 | 2.00", "0 | 2.00"), "malformed"),
        (HEADER + ROW.replace("| 2.00 |", "| 0 |"), "malformed"),
        ("", "no row"),
    ],
)
def test_a_row_that_does_not_cover_the_request_refuses(text, why):
    with pytest.raises(ap.Refused) as e:
        decide(text=text)
    assert why in str(e.value)


def test_alias_models_in_a_row_or_request_do_not_match():
    with pytest.raises(ap.Refused):
        decide(models=("opus",))


def test_runs_beyond_the_row_refuse_counting_earlier_runs():
    with pytest.raises(ap.Refused, match="runs"):
        decide(runs=2, runs_used=2)
    assert decide(runs=1, runs_used=2).estimate == 2.0


def test_estimate_above_what_is_left_refuses():
    with pytest.raises(ap.Refused, match="ceiling"):
        decide(spent=4.5)  # 4.5 + 6.00 > 10.00
    assert decide(spent=4.0).per_run_cap == 2.0


@pytest.mark.parametrize("env", [{"CI": "true"}, {"CI": "1"}, {"CI": ""}])
def test_ci_refuses_even_with_a_covering_row(env):
    with pytest.raises(ap.Refused, match="CI"):
        decide(env=env)


def test_a_refusal_names_the_approval_and_the_estimate():
    with pytest.raises(ap.Refused) as e:
        decide(text=HEADER, baseline_cost=2.0)
    assert "A-1" in str(e.value)
    assert "6.00" in str(e.value)
    with pytest.raises(ap.Refused, match="unknown"):
        decide(text=HEADER)


def test_a_duplicate_id_refusal_says_what_to_do_and_names_the_estimate():
    with pytest.raises(ap.Refused, match="remove or rename") as e:
        decide(text=HEADER + ROW + ROW, baseline_cost=2.0)
    assert "A-1" in str(e.value)
    assert "estimate 6.00 USD" in str(e.value)
    with pytest.raises(
        ap.Refused, match=r"estimate 6\.00 USD"
    ):  # no baseline: the highest Cap of the rows
        decide(text=HEADER + ROW + ROW)


def test_the_approvals_file_holds_the_owners_a1_a2_and_a3_rows_and_no_other():
    """D-26: rows A-1, A-2 and A-3, each written once on the owner's instruction; no other."""
    text = (
        REPO / "openspec/changes/archive/2026-12-17-scenario-runner/inputs/approvals.md"
    ).read_text()
    rows = ap.parse_rows(text)
    assert [(r.id, r.scope, r.models, r.runs, r.cap, r.ceiling) for r in rows] == [
        ("A-1", ("shape-lint-size",), ("claude-sonnet-5-5",), 3, 8.0, 24.0),
        ("A-2", ("shape-lint-size", "small-plan-one-task"), ("claude-sonnet-5-5",), 12, 5.0, 30.0),
        ("A-3", ("c-1", "c-2", "c-3", "c-4", "c-5"), ("claude-haiku-5-5",), 36, 0.05, 0.5),
    ]
    with pytest.raises(ap.Refused):
        decide(text=text, approval_id="A-4")


def test_no_workflow_names_scenario_run():
    hits = [
        str(p)
        for p in (REPO / ".github").rglob("*")
        if p.is_file() and "scenario_run" in p.read_text(errors="ignore")
    ]
    assert hits == []


# ---- INV-1 property ----
try:
    from hypothesis import example, given, settings
    from hypothesis import strategies as st
except ImportError:  # CI has no Hypothesis
    st = None

if st is not None:
    IDS = st.sampled_from(["A-1", "A-2"])
    SCEN = st.sampled_from(["s/one", "s/two", "s/three"])
    MODELS = st.sampled_from(["claude-opus-5-5", "claude-haiku-5-5", "claude-sonnet-5-5"])
    ROWS = st.lists(
        st.fixed_dictionaries(
            {
                "date": st.integers(-3, 3),
                "id": IDS,
                "scope": st.lists(SCEN | st.just("*"), min_size=1, max_size=3),
                "models": st.lists(MODELS | st.just("*"), min_size=1, max_size=3),
                "runs": st.integers(1, 5),
                "cap": st.integers(1, 40),
                "ceiling": st.integers(1, 200),
            }
        ),
        max_size=4,
    )

    def render(rows):
        out = HEADER
        for r in rows:
            d = TODAY + dt.timedelta(days=r["date"])
            out += (
                f"| {d} | {r['id']} | {', '.join(r['scope'])} | {', '.join(r['models'])} | {r['runs']} "
                f"| {r['cap'] / 4:.2f} | {r['ceiling'] / 4:.2f} |\n"
            )
        return out

    def oracle(rows, req):
        if req["env"] or sum(r["id"] == req["id"] for r in rows) > 1:
            return False  # D-25: a duplicate id is ambiguous, so refused
        for r in rows:
            cap, ceil = r["cap"] / 4, r["ceiling"] / 4
            est = req["runs"] * (req["baseline"] if req["baseline"] is not None else cap)
            if (
                r["id"] == req["id"]
                and r["date"] <= 0
                and "*" not in r["scope"]
                and "*" not in r["models"]
                and req["scenario"] in r["scope"]
                and set(req["models"]) <= set(r["models"])
                and req["used"] + req["runs"] <= r["runs"]
                and req["spent"] + est <= ceil + 1e-9
            ):
                return True
        return False

    REQ = st.fixed_dictionaries(
        {
            "id": IDS,
            "scenario": SCEN,
            "models": st.lists(MODELS, min_size=1, max_size=2, unique=True),
            "runs": st.integers(1, 5),
            "used": st.integers(0, 5),
            "spent": st.integers(0, 200).map(lambda n: n / 4),
            "baseline": st.none() | st.integers(1, 40).map(lambda n: n / 4),
            "env": st.sampled_from([{}, {}, {}, {"CI": "true"}]),
        }
    )

    _ROW = {
        "date": 0,
        "id": "A-1",
        "scope": ["s/one"],
        "models": ["claude-opus-5-5"],
        "runs": 1,
        "cap": 4,
        "ceiling": 40,
    }
    _REQ = {
        "id": "A-1",
        "scenario": "s/two",
        "models": ["claude-opus-5-5"],
        "runs": 1,
        "used": 0,
        "spent": 0.0,
        "baseline": None,
        "env": {},
    }

    @settings(max_examples=400, deadline=None)
    @example([_ROW, {**_ROW, "scope": ["s/one", "s/two"]}], _REQ)  # D-25: two rows, one id: refused
    @example([{**_ROW, "scope": ["s/one", "s/two"]}, _ROW], _REQ)  # same, the covering row first
    @given(ROWS, REQ)
    def test_inv1_a_run_starts_only_with_a_dated_covering_row_and_no_ci(rows, req):
        try:
            d = ap.decide(
                render(rows),
                approval_id=req["id"],
                scenario=req["scenario"],
                models=tuple(req["models"]),
                runs=req["runs"],
                baseline_cost=req["baseline"],
                spent=req["spent"],
                runs_used=req["used"],
                today=TODAY,
                env=req["env"],
            )
            allowed = True
        except ap.Refused:
            allowed = False
        assert allowed == oracle(rows, req)
        if allowed:
            assert 0 < d.per_run_cap <= d.row.cap
            assert req["spent"] + d.estimate <= d.row.ceiling + 1e-9
            assert d.per_run_cap <= d.row.ceiling - req["spent"] + 1e-9
else:

    def test_inv1_property_needs_hypothesis():
        pytest.skip("Hypothesis not installed")


def test_the_module_reads_no_other_path_option():
    assert not re.search(r"--approvals|argparse", Path(ap.__file__).read_text())
