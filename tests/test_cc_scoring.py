"""Scoring every path of a tree in concept-classification.

The expected numbers come from the change's `evidence/scoring-hand-check.md` (H1 to H7).
"""

import sys
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.domain.framework import Framework, path_to
from classifier.domain.scoring import compared, score_tree, split_way_out, way_out_name

SCALE = {"Y": 0.95, "y": 0.75, "n": 0.25, "N": 0.05}
MISSING = "-"
OUT = "out"
PROVENANCE = {"source": "https://example.org/toy", "status": "derived"}

TOY = {"q1": {"Yes": "q2", "No": "C"}, "q2": {"Yes": "A", "No": "B"}}
CHAIN = {
    "q1": {"Yes": "q2", "No": "Z"},
    "q2": {"Yes": "S", "No": "q3"},
    "q3": {"Yes": "q4", "No": "M"},
    "q4": {"Yes": "N", "No": "q5"},
    "q5": {"Yes": "F", "No": "q6"},
    "q6": {"Yes": "P", "No": "G"},
}
FOUR_LEAVES = {
    "q1": {"Yes": "q2", "No": "q3"},
    "q2": {"Yes": "A", "No": "B"},
    "q3": {"Yes": "C", "No": "D"},
}
WITH_WAY_OUT = {"q1": {"Yes": "q2", "No": OUT}, "q2": {"Yes": "A", "No": "B"}}
EIGHT = {f"option {number}": f"L{number}" for number in range(1, 9)}


def _tree(questions: dict[str, dict[str, str]], categories: list[str] | None = None) -> Framework:
    """A framework from question id -> option label -> target: a question, `out` or a category.

    Without `categories`, they stand in the order in which the options name them.
    """
    targets = [target for options in questions.values() for target in options.values()]
    leaves = [target for target in targets if target != OUT and target not in questions]
    return Framework.model_validate(
        {
            "id": "toy",
            "name": "Toy tree",
            "version": "1.0",
            "attribution": {
                **PROVENANCE,
                "licence": "none",
                "retrieved": "2026-12-29",
                "checked_on": "2026-12-29",
                "changes": "none",
            },
            "questions": [
                {
                    **PROVENANCE,
                    "id": name,
                    "text": f"{name}?",
                    "concept": name,
                    "options": [
                        {"label": label, **_target(target, questions)}
                        for label, target in options.items()
                    ],
                }
                for name, options in questions.items()
            ],
            "categories": [
                {**PROVENANCE, "id": name, "label": name, "group": "All"}
                for name in categories or leaves
            ],
        }
    )


def _target(target: str, questions: dict) -> dict:
    if target == OUT:
        return {"exit": True}
    return {"next": target} if target in questions else {"category": target}


def _run(**words: str) -> dict[str, tuple[str | None, ...]]:
    """One run from question id -> its words, a letter each; `-` is a missing word."""
    return {
        question: tuple(None if word == MISSING else word for word in letters)
        for question, letters in words.items()
    }


def _exactly(expected: dict[str, float]):
    return pytest.approx(expected, abs=1e-12)


def test_the_worked_example_of_the_design():
    result = score_tree(_tree(TOY), [_run(q1="y", q2="n")] * 5, SCALE)
    assert result.scores == _exactly({"A": 0.1875, "B": 0.5625, "C": 0.25})
    assert result.values["q1"] == _exactly({"Yes": 0.75, "No": 0.25})
    assert result.values["q2"] == _exactly({"Yes": 0.25, "No": 0.75})
    assert (result.best, result.runner_up) == ("B", "C")
    assert result.run_bests == ("B",) * 5
    assert (result.outside, result.missing) == (None, ())


FIRM_CHAIN = {
    "Z": 0.05,
    "S": 0.0475,
    "M": 0.045125,
    "N": 0.04286875,
    "F": 0.0407253125,
    "P": 0.038689046875,
    "G": 0.735091890625,
}
PROBABLY_CHAIN = {
    "Z": 0.25,
    "S": 0.1875,
    "M": 0.140625,
    "N": 0.10546875,
    "F": 0.0791015625,
    "P": 0.059326171875,
    "G": 0.177978515625,
}


@pytest.mark.parametrize(
    ("yes", "no", "scores", "best", "runner_up"),
    [("Y", "N", FIRM_CHAIN, "G", "Z"), ("y", "n", PROBABLY_CHAIN, "Z", "S")],
)
def test_paths_of_different_length(yes, no, scores, best, runner_up):
    towards_g = _run(q1=yes, q2=no, q3=yes, q4=no, q5=no, q6=no)
    result = score_tree(_tree(CHAIN), [towards_g] * 5, SCALE)
    assert result.scores == _exactly(scores)
    assert (result.best, result.runner_up) == (best, runner_up)


def test_a_question_with_three_options():
    tree = _tree({"q1": {"a": "q2", "b": "B", "c": "C"}, "q2": {"Yes": "A1", "No": "A2"}})
    result = score_tree(tree, [_run(q1="ynN", q2="Y")] * 5, SCALE)
    assert result.values["q1"] == _exactly({"a": 15 / 21, "b": 5 / 21, "c": 1 / 21})
    assert result.scores == _exactly({"B": 5 / 21, "C": 1 / 21, "A1": 19 / 28, "A2": 1 / 28})
    assert (result.best, result.runner_up) == ("A1", "B")


def test_a_question_with_eight_options():
    result = score_tree(_tree({"q1": EIGHT}), [_run(q1="ynnnnnnn")], SCALE)
    assert result.scores == _exactly({"L1": 0.3} | {f"L{number}": 0.1 for number in range(2, 9)})


def test_yes_and_no_take_one_word_in_either_order_of_the_file():
    result = score_tree(_tree({"q1": {"No": "B", "Yes": "A"}}), [_run(q1="Y")], SCALE)
    assert result.scores == _exactly({"A": 0.95, "B": 0.05})


def test_a_way_out_above_the_best_category_is_outside():
    result = score_tree(_tree(WITH_WAY_OUT), [_run(q1="n", q2="Y")] * 5, SCALE)
    assert result.scores == _exactly({"A": 0.2375, "B": 0.0125, "q1: No": 0.75})
    assert (result.best, result.runner_up, result.outside) == ("A", "B", "q1: No")


def test_a_way_out_is_never_a_runs_own_best_category():
    tree = _tree({"q1": {"Yes": "q2", "No": OUT}, "q2": EIGHT})
    second = "ynnnnnnn"
    runs = [_run(q1="Y", q2=second)] * 3 + [_run(q1="N", q2=second)] * 2
    result = score_tree(tree, runs, SCALE)
    others = {f"L{number}": 0.059 for number in range(2, 9)}
    assert result.scores == _exactly({"L1": 0.177, "q1: No": 0.41} | others)
    assert (result.best, result.outside) == ("L1", "q1: No")
    assert result.run_bests == ("L1",) * 5


def test_a_way_out_level_with_the_best_category_is_not_outside():
    result = score_tree(_tree({"q1": {"a": OUT, "b": "B"}}), [_run(q1="YY")], SCALE)
    assert (result.best, result.runner_up, result.outside) == ("B", None, None)


def test_of_two_level_ways_out_the_first_in_the_file_is_outside():
    result = score_tree(_tree({"q1": {"a": "A", "b": OUT, "c": OUT}}), [_run(q1="NYY")], SCALE)
    assert result.outside == "q1: b"


def test_the_name_of_a_way_out_splits_into_its_question_and_its_option():
    name = way_out_name("q1", "No: none of these")
    assert name == "q1: No: none of these"
    assert split_way_out(name) == ("q1", "No: none of these")


def test_scores_are_compared_without_floating_point_noise():
    assert 0.1 + 0.2 != 0.3
    assert compared(0.1 + 0.2) == compared(0.3)
    assert compared(0.3) < compared(0.300001)


@pytest.mark.parametrize(
    ("first_answers", "scores", "run_bests"),
    [
        ("YYYNN", {"A": 0.5605, "B": 0.0295, "C": 0.41}, "AAACC"),
        ("YYYYN", {"A": 0.7315, "B": 0.0385, "C": 0.23}, "AAAAC"),
        ("YYYYy", {"A": 0.8645, "B": 0.0455, "C": 0.09}, "AAAAA"),
        ("YYYyy", {"A": 0.8265, "B": 0.0435, "C": 0.13}, "AAAAA"),
        ("Yn", {"A": 0.57, "B": 0.03, "C": 0.4}, "AC"),
    ],
)
def test_runs_that_disagree(first_answers, scores, run_bests):
    runs = [_run(q1=word, q2="Y") for word in first_answers]
    result = score_tree(_tree(TOY), runs, SCALE)
    assert result.scores == _exactly(scores)
    assert (result.best, result.runner_up) == ("A", "C")
    assert result.run_bests == tuple(run_bests)


def test_the_best_category_may_be_the_choice_of_no_run():
    runs = [_run(q1="Y", q2="n", q3="N"), _run(q1="N", q2="Y", q3="Y")]
    result = score_tree(_tree(FOUR_LEAVES), runs, SCALE)
    assert result.scores == _exactly({"A": 0.3, "B": 0.2, "C": 0.25, "D": 0.25})
    assert (result.best, result.runner_up) == ("A", "C")
    assert result.run_bests == ("B", "C")
    assert [run["q1"]["Yes"] for run in result.run_values] == [0.95, 0.05]


@pytest.mark.parametrize("unanswered", [_run(q1="Y", q2="-"), _run(q1="Y")])
def test_a_missing_answer_takes_the_neutral_value(unanswered):
    answered = _run(q1="Y", q2="Y")
    runs = [answered, answered, unanswered, answered, answered]
    result = score_tree(_tree(TOY), runs, SCALE)
    assert result.scores == _exactly({"A": 0.817, "B": 0.133, "C": 0.05})
    assert (result.best, result.runner_up) == ("A", "B")
    assert result.run_bests == ("A",) * 5
    assert result.missing == ("q2",)


def test_a_question_missing_in_every_run():
    result = score_tree(_tree(FOUR_LEAVES), [_run(q1="Y", q2="Y")] * 5, SCALE)
    assert result.scores == _exactly({"A": 0.9025, "B": 0.0475, "C": 0.025, "D": 0.025})
    assert result.missing == ("q3",)


def test_one_missing_word_makes_the_whole_question_missing():
    result = score_tree(_tree({"q1": {"a": "A", "b": "B", "c": "C"}}), [_run(q1="Y-N")], SCALE)
    assert result.scores == _exactly({"A": 1 / 3, "B": 1 / 3, "C": 1 / 3})
    assert result.missing == ("q1",)


@pytest.mark.parametrize("order", [["A", "B", "C"], ["C", "B", "A"]])
def test_equal_scores_keep_the_order_of_the_categories(order):
    tree = _tree({"q1": {"a": "A", "b": "B", "c": "C"}}, order)
    result = score_tree(tree, [_run(q1="YYY")], SCALE)
    assert [result.best, result.runner_up] == order[:2]


@pytest.mark.parametrize("order", ["ABCDEFGH", "HGFEDCBA"])
def test_scores_equal_on_paper_are_equal_whatever_the_order_of_the_steps(order):
    """A and H are both 0.5 x 0.95 x 0.95 x 0.75, multiplied in another order."""
    tree = _tree(
        {
            "q1": {"Yes": "q2", "No": "q5"},
            "q2": {"Yes": "q3", "No": "B"},
            "q3": {"Yes": "q4", "No": "C"},
            "q4": {"Yes": "A", "No": "D"},
            "q5": {"Yes": "q6", "No": "E"},
            "q6": {"Yes": "q7", "No": "F"},
            "q7": {"Yes": "H", "No": "G"},
        },
        list(order),
    )
    result = score_tree(tree, [_run(q2="Y", q3="Y", q4="y", q5="y", q6="Y", q7="Y")], SCALE)
    assert result.scores["A"] != result.scores["H"], "the case must hold floating-point noise"
    assert (result.best, result.runner_up) == (order[0], order[-1])


def test_a_category_no_option_reaches_has_no_score():
    result = score_tree(_tree(TOY, ["lost", "A", "B", "C"]), [_run(q1="Y", q2="Y")], SCALE)
    assert set(result.scores) == {"A", "B", "C"}


def test_the_path_to_a_category_goes_from_the_leaf_upwards():
    assert path_to(_tree(TOY), "B") == [("q2", "No"), ("q1", "Yes")]


@st.composite
def _trees_and_runs(draw):
    """A tree of up to 7 questions with at least one leaf, and the answers of 1 to 5 runs."""
    questions: dict[str, dict[str, str]] = {}
    leaves: list[str] = []
    waiting = ["q1"]
    asked = 1
    while waiting:
        name = waiting.pop(0)
        labels = [f"option {number}" for number in range(draw(st.integers(1, 8)))]
        if len(labels) == 2:
            labels = draw(st.sampled_from([labels, ["Yes", "No"], ["No", "Yes"]]))
        questions[name] = {}
        for label in labels:
            kind = draw(st.sampled_from(["question", "leaf", OUT]))
            if kind == "question" and asked < 7:
                asked += 1
                target = f"q{asked}"
                waiting.append(target)
            elif kind == OUT and leaves:
                target = OUT
            else:
                target = f"leaf {len(leaves)}"
                leaves.append(target)
            questions[name][label] = target
    word = st.sampled_from([*SCALE, None])
    answers = {}
    for name, options in questions.items():
        count = 1 if set(options) == {"Yes", "No"} else len(options)
        answers[name] = st.tuples(*[word] * count)
    run = st.fixed_dictionaries({}, optional=answers)
    runs = draw(st.lists(run, min_size=1, max_size=5))
    return _tree(questions, draw(st.permutations(leaves))), runs


@given(_trees_and_runs())
def test_the_scores_add_up_to_one_and_there_is_one_best_category(case):
    tree, runs = case
    result = score_tree(tree, runs, SCALE)
    categories = [category.id for category in tree.categories]
    ways_out = [option for question in tree.questions for option in question.options if option.exit]
    assert sum(result.scores.values()) == pytest.approx(1, abs=1e-9)
    assert len(result.scores) == len(categories) + len(ways_out)
    highest = max(round(result.scores[name], 12) for name in categories)
    level = [name for name in categories if round(result.scores[name], 12) == highest]
    assert result.best == level[0]
    assert len(result.run_bests) == len(runs)
