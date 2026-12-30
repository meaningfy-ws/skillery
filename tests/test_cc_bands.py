"""The band of a result and its assumption in concept-classification.

The expected numbers come from the change's `evidence/scoring-hand-check.md` (H1 to H7). Scenarios:
the outline "The band follows the answers" of `features/concept-classification.feature`, and of the
spec: "The weak band", "The firm band", "A missing answer", "All runs agree", "All runs say
"probably"" and "A split at the deciding step".
"""

import sys
from pathlib import Path

import pytest
from hypothesis import given

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.domain.bands import BandResult, judge
from classifier.domain.framework import Framework, path_to
from classifier.domain.scoring import Answers, score_tree
from classifier.domain.settings import BandLimits

from tests.test_cc_scoring import (
    CHAIN,
    EIGHT,
    FOUR_LEAVES,
    OUT,
    SCALE,
    TOY,
    WITH_WAY_OUT,
    _run,
    _tree,
    _trees_and_runs,
)

LIMITS = BandLimits(0.6, 0.5, 0.6, 0.9, 0.8)
ONE_OF_EIGHT = "ynnnnnnn"
THREE_LEAVES = {"q1": {"a": "A", "b": "B", "c": "C"}}
# A is best through the second-best option of q1: its other branch is split over eight leaves.
SPLIT_BRANCH = {
    "q1": {"a": "q2", "b": "q3", "c": "C"},
    "q2": {"Yes": "A", "No": "B"},
    "q3": EIGHT,
}


def _judge(tree: Framework, runs: list[Answers], limits: BandLimits = LIMITS) -> BandResult:
    """The result of the runs; every answer has a reason that names its run, from 1, and question."""
    reasons = [
        {question: f"run {number} at {question}" for question in answers}
        for number, answers in enumerate(runs, start=1)
    ]
    return judge(tree, score_tree(tree, runs, SCALE), reasons, limits)


def _figures(result: BandResult) -> tuple[float, float, float, str]:
    return result.deciding, result.weakest, result.share, result.band


def _toy_runs(first_answers: str) -> list[Answers]:
    """Runs that differ at q1 only."""
    return [_run(q1=word, q2="Y") for word in first_answers]


@pytest.mark.parametrize(
    ("questions", "answers", "figures"),
    [
        (TOY, _run(q1="Y", q2="Y"), (0.95, 0.95, 1, "firm")),
        (TOY, _run(q1="y", q2="n"), (0.75, 0.75, 1, "leaning")),
        ({"q1": EIGHT}, _run(q1=ONE_OF_EIGHT), (0.75, 0.75, 1, "leaning")),
        (
            {"q1": {"a": "q2", "b": "B", "c": "C"}, "q2": {"Yes": "A1", "No": "A2"}},
            _run(q1="ynN", q2="Y"),
            (0.75, 0.75, 1, "leaning"),
        ),
        (THREE_LEAVES, _run(q1="YYY"), (0.5, 0.5, 1, "weak")),
    ],
    ids=["firm", "probably-of-2", "probably-of-8", "three-options", "three-level"],
)
def test_five_runs_alike(questions, answers, figures):
    """Outline, rows "yes" or "no" and "probably"; spec: all runs agree, all runs say "probably"."""
    assert _figures(_judge(_tree(questions), [answers] * 5)) == figures


@pytest.mark.parametrize(
    ("yes", "no", "figures"),
    [("Y", "N", (0.95, 0.95, 1, "firm")), ("y", "n", (0.25, 0.25, 1, "weak"))],
)
def test_paths_of_different_length(yes, no, figures):
    """H2: six firm steps cost no doubt; a short path chosen against the answers is weak."""
    towards_g = _run(q1=yes, q2=no, q3=yes, q4=no, q5=no, q6=no)
    assert _figures(_judge(_tree(CHAIN), [towards_g] * 5)) == figures


@pytest.mark.parametrize(
    ("first_answers", "figures", "assumption"),
    [
        ("YYYNN", (0.59, 0.59, 0.6, "weak"), "run 1 at q1"),
        ("YYYYN", (0.77, 0.77, 0.8, "leaning"), "run 1 at q1"),
        ("YYYYy", (0.91, 0.91, 1, "firm"), "run 1 at q1"),
        ("yYYYy", (0.87, 0.87, 1, "leaning"), "run 2 at q1"),
    ],
)
def test_runs_that_disagree(first_answers, figures, assumption):
    """H5. The first row is the outline's "three runs say yes and two say no", weak by its deciding
    step alone, and the spec's "A split at the deciding step"."""
    result = _judge(_tree(TOY), _toy_runs(first_answers))
    assert _figures(result) == figures
    assert result.assumption == assumption


def test_the_assumption_when_no_run_chose_the_best_category():
    """H5: run 1 has the highest value at the deciding question, though its own best is another."""
    runs = [_run(q1="Y", q2="n", q3="N"), _run(q1="N", q2="Y", q3="Y")]
    result = _judge(_tree(FOUR_LEAVES), runs)
    assert _figures(result) == (0.5, 0.5, 0, "weak")
    assert result.assumption == "run 1 at q1"


def test_weak_by_the_weakest_step_alone():
    """The spec's "The weak band". q1 a = 0.75 / 1.75 against b = 0.95 / 1.75, a lead of 15/34.

    A = 0.321, B = 0.107, each leaf of q3 0.068, C = 0.029: A and B part at q2.
    """
    result = _judge(_tree(SPLIT_BRANCH), [_run(q1="yYN", q2="y", q3="YYYYYYYY")] * 5)
    assert _figures(result) == (0.75, 0.441176, 1, "weak")
    assert result.assumption == "run 1 at q2"


@pytest.mark.parametrize(
    ("questions", "answers", "step"),
    [
        (SPLIT_BRANCH, _run(q1="yYN", q2="y", q3="YYYYYYYY"), "q1: a"),
        (
            {"q1": {"a": "q2", "b": "q3"}, "q2": {"c": "A", "d": "B"}, "q3": EIGHT},
            _run(q1="ny", q2="Yy", q3="YYYYYYYY"),
            "q1: a",
        ),
        (TOY, _run(q1="y", q2="Y"), None),
        (FOUR_LEAVES, _run(q1="Y", q2="Y"), None),
        ({"q1": {"Yes": "q2", "No": OUT}, "q2": {"a": "A", "b": OUT}}, _run(q1="y", q2="Yn"), None),
    ],
    ids=["below-the-deciding", "lead-below-a-half", "the-deciding", "level", "one-leaf"],
)
def test_the_weakest_step_is_named_when_it_is_not_the_deciding_one(questions, answers, step):
    assert _judge(_tree(questions), [answers]).weakest_step == step


def test_weak_by_the_share_alone():
    """H7, and the spec's "The weak band": the deciding step meets its limit exactly."""
    result = _judge(_tree(TOY), _toy_runs("Yn"))
    assert _figures(result) == (0.6, 0.6, 0.5, "weak")


def test_weak_by_a_way_out_alone():
    """H4, second case; the outline's "a way out scores higher than the best category"."""
    tree = _tree({"q1": {"Yes": "q2", "No": OUT}, "q2": EIGHT})
    runs = [_run(q1=word, q2=ONE_OF_EIGHT) for word in "YYYNN"]
    assert _figures(_judge(tree, runs)) == (0.75, 0.59, 1, "weak")


def test_a_way_out_against_a_step_of_the_best_path():
    """H4, first case."""
    result = _judge(_tree(WITH_WAY_OUT), [_run(q1="n", q2="Y")] * 5)
    assert _figures(result) == (0.95, 0.25, 1, "weak")


def test_weak_by_a_missing_answer_alone():
    """H6; the outline's "an answer on the best path is missing", the spec's "A missing answer"."""
    answered = _run(q1="Y", q2="Y")
    runs = [answered, answered, _run(q1="Y", q2="-"), answered, answered]
    assert _figures(_judge(_tree(TOY), runs)) == (0.86, 0.86, 1, "weak")


def test_an_answer_missing_off_the_best_path_costs_nothing():
    """H6, the tree of four leaves."""
    result = _judge(_tree(FOUR_LEAVES), [_run(q1="Y", q2="Y")] * 5)
    assert _figures(result) == (0.95, 0.95, 1, "firm")


@pytest.mark.parametrize(
    ("questions", "runs", "figures"),
    [
        (TOY, _toy_runs("YYYnn"), (0.67, 0.67, 0.6, "leaning")),
        (TOY, _toy_runs("YYYy"), (0.9, 0.9, 1, "firm")),
        (
            SPLIT_BRANCH,
            [_run(q1="yyN", q2="y", q3="YYYYYYYY")],
            (0.75, 0.5, 1, "leaning"),
        ),
    ],
    ids=["share", "firm-weakest", "weakest"],
)
def test_a_figure_that_meets_its_limit_exactly_passes(questions, runs, figures):
    """The limit of the deciding step is met in H7 above, that of the firm share below."""
    assert _figures(_judge(_tree(questions), runs)) == figures


@pytest.mark.parametrize(
    ("changed", "questions", "runs", "band"),
    [
        ({"weak_deciding": 0.59}, TOY, _toy_runs("YYYNN"), "leaning"),
        (
            {"weak_weakest": 0.44},
            SPLIT_BRANCH,
            [_run(q1="yYN", q2="y", q3="YYYYYYYY")],
            "leaning",
        ),
        ({"weak_share": 0.5}, TOY, _toy_runs("Yn"), "leaning"),
        ({"firm_weakest": 0.77}, TOY, _toy_runs("YYYYN"), "firm"),
        ({"firm_weakest": 0.77, "firm_share": 0.81}, TOY, _toy_runs("YYYYN"), "leaning"),
    ],
)
def test_other_limits_give_another_band(changed, questions, runs, band):
    assert _judge(_tree(questions), runs, LIMITS._replace(**changed)).band == band


@pytest.mark.parametrize(
    ("answers", "weakest", "assumption"),
    [
        (_run(q1="Y", q2="yn"), 0.75, "run 1 at q2"),
        (_run(q1="y", q2="yn"), 0.75, "run 1 at q1"),
    ],
)
def test_with_one_leaf_the_weakest_step_decides(answers, weakest, assumption):
    tree = _tree({"q1": {"Yes": "q2", "No": OUT}, "q2": {"a": "A", "b": OUT}})
    result = _judge(tree, [answers])
    assert (result.deciding, result.weakest) == (weakest, weakest)
    assert result.assumption == assumption


def test_a_question_with_one_option_has_lead_1():
    result = _judge(_tree({"q1": {"only": "A"}}), [_run(q1="N")])
    assert _figures(result) == (1, 1, 1, "firm")


def test_the_assumption_passes_over_a_run_whose_answer_is_missing():
    """The neutral value 0.5 of run 1 is the highest for Yes, but no answer stands behind it."""
    tree = _tree({"q1": {"Yes": "A", "No": "q2"}, "q2": EIGHT})
    runs = [_run(q1=word, q2="YYYYYYYY") for word in "-nn"]
    assert _judge(tree, runs).assumption == "run 2 at q1"


def test_no_assumption_when_every_run_misses_the_deciding_answer():
    assert _judge(_tree(THREE_LEAVES), [_run(q1="Y-N")] * 2).assumption is None


@pytest.mark.parametrize("answers", [("YYYN", "YYNY"), ("YYNY", "YYYN")])
def test_the_assumption_of_level_runs_is_the_earliest(answers):
    """Both give 0.95 / 2.9, summed in another order: before Python 3.12 the two sums differ by
    floating-point noise, which must not choose the later run."""
    tree = _tree({"q1": {"a": "A", "b": "B", "c": "C", "d": "D"}})
    result = _judge(tree, [_run(q1=words) for words in answers])
    assert result.assumption == "run 1 at q1"


@given(_trees_and_runs())
def test_one_band_and_no_step_against_the_answers_unless_weak(case):
    tree, runs = case
    scores = score_tree(tree, runs, SCALE)
    result = _judge(tree, runs)
    with_the_answers = all(
        scores.values[question][option] >= max(scores.values[question].values()) - 1e-9
        for question, option in path_to(tree, scores.best)
    )
    assert result.band in ("weak", "leaning", "firm")
    assert (result.weakest >= 0.5) == with_the_answers
    assert with_the_answers or result.band == "weak"
