"""A run of concept-classification in the mode `tree`: the asks, the record and the results."""

import random
import sys
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.framework_files import load_frameworks, shipped_ids
from classifier.adapters.recorded_answerer import RecordedTreeAnswerer
from classifier.adapters.run_record import RunRecord
from classifier.adapters.scripted_answerer import ScriptedTreeAnswerer
from classifier.domain.framework import Framework
from classifier.domain.results import RecordedTreeAnswer, ResultLine, TreeLine
from classifier.domain.settings import TREE_PROMPT, ClassInfo, RunInfo, TreeSettings
from classifier.domain.types import (
    BudgetExhaustedError,
    ClassContext,
    ClassifierError,
    TreeAnswer,
    TreeCall,
)
from classifier.entrypoints import cli
from classifier.services import tree_run
from classifier.services.calls import Budget, Pool
from classifier.services.run import BudgetedTreeAnswerer
from classifier.services.tree_run import ask_trees, tree_choices, tree_results

from tests.test_cc_compare import FIX, MODEL, _compare, _table
from tests.test_cc_scoring import CHAIN, EIGHT, FOUR_LEAVES, TOY, WITH_WAY_OUT, _tree

SHELF = ClassContext("Shelf", "A plank on a wall.", (), ("Furniture",), "rooms")
LAMP = ClassContext("Lamp", None, (), (), "rooms")
CLASSES = (SHELF, LAMP)
CLASS_INFOS = [ClassInfo(name=c.label, module=c.module, parents=c.parents) for c in CLASSES]
TOY_TREE = _tree(TOY)
LONG_TREE = _tree(CHAIN).model_copy(update={"id": "long"})

LIKELY = {
    "q1": {"word": "probably yes", "reason": "it may"},
    "q2": {"word": "probably no", "reason": "it may not"},
}
YES = {"word": "yes", "reason": "it does"}
NO = {"word": "no", "reason": "it does not"}


class Asked:
    """Keeps every call, and answers "yes" to each question."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, TreeCall]] = []

    def answer_tree(self, call: TreeCall, context: ClassContext) -> tuple[TreeAnswer, ...]:
        self.calls.append((context.label, call))
        return tuple(TreeAnswer(ask.question_id, ("yes",), "it does") for ask in call.asks)


def _settings(runs: int = 5, seed: int = 0, mode: str = "tree") -> TreeSettings:
    return TreeSettings(
        mode=mode,
        runs=runs,
        seed=seed,
        answerer="scripted",
        answers="/library/answers.yaml",
        answers_sha256="cd34",
    )


def _one_by_one() -> Pool:
    return Pool(1, Budget(1000))


def _calls(
    *frameworks: Framework, runs: int = 5, seed: int = 0, mode: str = "tree"
) -> list[TreeCall]:
    asked = Asked()
    ask_trees([SHELF], frameworks, _settings(runs, seed, mode), asked, _one_by_one())
    return [call for _, call in asked.calls]


def _order(call: TreeCall) -> list[str]:
    return [ask.question_id for ask in call.asks]


def _record(folder: Path, settings: TreeSettings) -> RunRecord:
    record = RunRecord.create(folder)
    record.write_info(
        RunInfo.model_validate(
            {
                "tool_version": "1.0",
                "prompt_version": TREE_PROMPT,
                "settings": settings,
                "model": {"files": ["/library/rooms.yaml"], "sha256": "ab12"},
                "frameworks": [{"id": "toy", "version": "1.0"}],
                "classes": CLASS_INFOS,
                "answered_by": "scripted",
                "started": "2026-12-29T10:00:00Z",
            }
        )
    )
    return record


def _run(
    folder: Path, script: dict, framework: Framework = TOY_TREE, runs: int = 5
) -> tuple[RunRecord, list[ResultLine]]:
    """A run of Shelf and Lamp on a file of answers, and its results from the record on disk."""
    answers = folder / "answers.yaml"
    answers.write_text(yaml.safe_dump({"Shelf": script, "Lamp": script}), encoding="utf-8")
    settings = _settings(runs)
    record = _record(folder / "run", settings)
    recorded = RecordedTreeAnswerer(ScriptedTreeAnswerer(answers), record, record.read_info())
    ask_trees(CLASSES, [framework], settings, recorded, _one_by_one())
    return record, tree_results(record.read_tree_answers(), CLASS_INFOS, [framework], settings)


def test_a_call_asks_every_question_of_a_framework_once_per_class_and_run():
    asked = Asked()
    ask_trees(CLASSES, [TOY_TREE, LONG_TREE], _settings(runs=2), asked, _one_by_one())
    assert [(label, call.framework_id, call.run) for label, call in asked.calls] == [
        (label, framework, run)
        for label in ("Shelf", "Lamp")  # Lamp has no definition, and is asked like any other
        for framework in ("toy", "long")
        for run in (0, 1)
    ]
    first = asked.calls[0][1]
    assert (first.framework_version, first.look) == ("1.0", 1)
    assert first.scale == ("yes", "probably yes", "probably no", "no")
    assert sorted(_order(first)) == ["q1", "q2"]
    assert {ask.options for ask in first.asks} == {("Yes", "No")}


def test_a_call_is_built_only_when_it_is_asked(monkeypatch):
    asked = Asked()
    asked_before = []

    def build(**given: object) -> TreeCall:
        asked_before.append(len(asked.calls))
        return TreeCall(**given)

    monkeypatch.setattr(tree_run, "TreeCall", build)
    ask_trees(CLASSES, [TOY_TREE, LONG_TREE], _settings(runs=2), asked, _one_by_one())
    assert asked_before == list(range(8))


def test_the_premise_holds_the_answers_that_lead_to_the_question():
    """Scenario: A question off the main path."""
    [call] = _calls(LONG_TREE, runs=1)
    asks = {ask.question_id: ask for ask in call.asks}
    assert asks["q1"].premise == ""
    assert asks["q2"].premise == "Suppose: q1? -> Yes"
    assert asks["q4"].premise == "Suppose: q1? -> Yes\nSuppose: q2? -> No\nSuppose: q3? -> Yes"
    assert asks["q4"].text == "q4?"


@pytest.mark.parametrize("name", shipped_ids())
def test_every_question_of_a_shipped_framework_is_asked_with_its_own_text(name):
    """INV-5."""
    [framework] = load_frameworks([name])
    for call in _calls(framework, runs=3):
        assert {ask.question_id: ask.text for ask in call.asks} == {
            asked.id: asked.text for asked in (*framework.questions, *framework.tags)
        }


def test_the_seed_and_the_run_decide_the_order_of_the_questions():
    orders = [_order(call) for call in _calls(LONG_TREE, runs=3, seed=4)]
    assert orders == [_order(call) for call in _calls(LONG_TREE, runs=3, seed=4)]
    expected = []
    for run in range(3):
        order = list(CHAIN)
        random.Random(4 + run).shuffle(order)
        expected.append(order)
    assert orders == expected
    assert orders[0] != orders[1]


def test_a_run_gives_one_line_with_one_band_for_each_class(tmp_path):
    """INV-2."""
    _, results = _run(tmp_path, LIKELY)
    assert [(line.key, line.best, line.runner_up, line.band) for line in results] == [
        (("Shelf", "rooms", "toy"), "B", "C", "leaning"),
        (("Lamp", "rooms", "toy"), "B", "C", "leaning"),
    ]
    first = results[0]
    assert (first.deciding, first.weakest, first.share) == (0.75, 0.75, 1)
    assert first.scores == pytest.approx({"A": 0.1875, "B": 0.5625, "C": 0.25})
    assert (first.assumption, first.outside, first.missing) == ("it may", None, ())
    assert (first.second_look, first.first, first.tags) == ("none", None, {})


def test_the_same_record_gives_the_same_results(tmp_path):
    """INV-3: also when read from the disk again, and whatever the order of its lines."""
    record, results = _run(tmp_path, LIKELY)
    lines = RunRecord(record.folder).read_tree_answers()
    turned = [replace(line, answers=line.answers[::-1]) for line in reversed(lines)]
    for given in (lines, lines, turned):
        assert tree_results(given, CLASS_INFOS, [TOY_TREE], _settings()) == results


def test_runs_that_disagree_still_give_a_best_category(tmp_path):
    """Scenario: A doubtful class."""
    result = _run(tmp_path, {"q1": [YES, NO, YES, NO, YES], "q2": YES})[1][0]
    assert (result.best, result.runner_up, result.band) == ("A", "C", "weak")
    assert (result.deciding, result.share) == (0.59, 0.6)
    assert result.assumption == "it does"


def test_the_first_of_two_equal_leaves_is_the_best(tmp_path):
    """Scenario: Two leaves with equal scores."""
    script = {question: [YES, NO] for question in FOUR_LEAVES}
    result = _run(tmp_path, script, _tree(FOUR_LEAVES), runs=2)[1][0]
    assert result.scores == pytest.approx(dict.fromkeys("ABCD", 0.25))
    assert (result.best, result.runner_up) == ("A", "B")


def test_a_missing_answer_is_named_and_makes_the_result_weak(tmp_path):
    missing = {"word": "0.9", "reason": "a number"}
    result = _run(tmp_path, {"q1": YES, "q2": [YES, YES, missing, YES, YES]})[1][0]
    assert (result.best, result.band, result.missing) == ("A", "weak", ("q2",))


PROBABLY = {"word": "probably yes", "reason": "it may"}
NUMBER = {"word": "0.9", "reason": "a number"}


@pytest.mark.parametrize(
    ("script", "best", "failed"),
    [
        ({"q1": NUMBER, "q2": NUMBER}, "C", True),
        ({"q1": NUMBER, "q2": YES}, "C", True),  # q2 is not on the path to C
        ({"q1": [NUMBER, NO], "q2": NUMBER}, "C", False),
        ({"q1": YES, "q2": NUMBER}, "A", False),
        ({"q1": [NUMBER, YES], "q2": NUMBER}, "A", False),
    ],
    ids=["none", "none-on-the-path", "one-run", "one-question", "one-of-both"],
)
def test_a_best_category_that_rests_on_no_answer_counts_as_failed(tmp_path, script, best, failed):
    result = _run(tmp_path, script, runs=2)[1][0]
    assert (result.best, result.band, result.failed) == (best, "weak", failed)


@pytest.mark.parametrize(
    ("script", "questions", "band", "outside"),
    [
        ({"q1": YES, "q2": NO}, TOY, "firm", None),
        ({"q1": PROBABLY, "q2": PROBABLY}, TOY, "leaning", None),
        ({"q1": [YES, YES, YES, NO, NO], "q2": YES}, TOY, "weak", None),
        ({"q1": YES, "q2": [YES, NUMBER, YES, YES, YES]}, TOY, "weak", None),
        ({"q1": NO, "q2": YES}, WITH_WAY_OUT, "weak", "q1: No"),
    ],
    ids=["all-sure", "all-probably", "three-to-two", "missing", "way-out-higher"],
)
def test_the_band_follows_the_answers(tmp_path, script, questions, band, outside):
    """Scenario: The band follows the answers. Scenario: A way out scores higher."""
    result = _run(tmp_path, script, _tree(questions))[1][0]
    assert (result.band, result.outside) == (band, outside)
    assert result.weakest_step == ("q1: Yes" if outside else None)  # else no step is below
    assert result.best in {"A", "B"}


def _line(run: int, look: int = 1) -> TreeLine:
    answers = tuple(RecordedTreeAnswer(question, ("yes",), "it does") for question in TOY)
    return TreeLine(
        f"k{run}", "Shelf", "rooms", "toy", "1.0", "tree", run, look, "scripted", answers
    )


@pytest.mark.parametrize(
    ("lines", "what"),
    [
        ([_line(0)], "run 1 has 0 recorded calls"),
        ([_line(0), _line(1, look=2)], "run 1 has 0 recorded calls"),
        ([_line(0), _line(1), _line(0)], "run 0 has 2 recorded calls"),
    ],
    ids=["missing", "second-look-only", "doubled"],
)
def test_a_run_without_exactly_one_line_is_refused(lines: Sequence[TreeLine], what: str):
    with pytest.raises(ClassifierError) as error:
        tree_results(lines, CLASS_INFOS[:1], [TOY_TREE], _settings(runs=2))
    assert "class 'Shelf' of 'rooms'" in str(error.value)
    assert f"framework 'toy': {what}" in str(error.value)


def _answered(run: int, **words: tuple[str | None, ...]) -> TreeLine:
    answers = tuple(RecordedTreeAnswer(question, given, "") for question, given in words.items())
    return replace(_line(run), answers=answers)


@pytest.mark.parametrize(
    ("words", "what"),
    [
        ({"q1": ("yes",)}, "lacks question 'q2'"),
        ({"q1": ("yes",), "q2": ("yes", "no")}, "has 2 words for question 'q2', needs 1"),
        ({"q1": ("yes",), "q2": ()}, "has 0 words for question 'q2', needs 1"),
        ({"q1": ("unclear",), "q2": ("yes",)}, "has 'unclear' for question 'q1'"),
    ],
    ids=["no-question", "too-many-words", "no-word", "word-of-another-scale"],
)
@pytest.mark.parametrize("read", [tree_results, tree_choices])
def test_a_recorded_call_that_cannot_be_scored_is_named(read, words, what):
    lines = [_line(0), _answered(1, **words)]
    with pytest.raises(ClassifierError) as error:
        read(lines, CLASS_INFOS[:1], [TOY_TREE], _settings(runs=2))
    assert f"class 'Shelf' of 'rooms': framework 'toy': run 1 {what}" in str(error.value)


def test_a_question_of_several_options_needs_a_word_for_each():
    several = _tree({"q1": EIGHT})
    given = tree_results(
        [_answered(0, q1=("no", "yes", *["no"] * 6))],
        CLASS_INFOS[:1],
        [several],
        _settings(runs=1),
    )
    assert given[0].best == "L2"
    with pytest.raises(ClassifierError, match="has 1 words for question 'q1', needs 8"):
        tree_results([_answered(0, q1=("yes",))], CLASS_INFOS[:1], [several], _settings(runs=1))


@pytest.mark.parametrize(
    ("first", "second", "choice"),
    [
        ("probably no", "yes", "Yes"),
        ("no", "probably yes", "No"),
        ("yes", "no", "Yes"),  # level: the first in the file
        ("no", None, "No"),
        (None, None, None),
    ],
)
def test_the_choice_at_a_question_is_the_highest_average_over_the_runs(first, second, choice):
    lines = [_answered(run, q1=(word,), q2=("no",)) for run, word in enumerate((first, second))]
    assert tree_choices(lines, CLASS_INFOS[:1], [TOY_TREE], _settings(runs=2)) == {
        ("Shelf", "rooms", "toy"): {"q1": choice, "q2": "No"}
    }


def test_a_second_look_leaves_the_result_of_the_first_as_it_is():
    no = tuple(RecordedTreeAnswer(question, ("no",), "it does not") for question in TOY)
    first = tree_results([_line(0)], CLASS_INFOS[:1], [TOY_TREE], _settings(runs=1))
    second = replace(_line(0, look=2), answers=no)
    assert tree_results([second, _line(0)], CLASS_INFOS[:1], [TOY_TREE], _settings(runs=1)) == first


def test_the_same_calls_given_again_make_no_call(tmp_path):
    record, results = _run(tmp_path, LIKELY)
    before = record.read_tree_answers()
    asked = Asked()
    again = RecordedTreeAnswerer(BudgetedTreeAnswerer(asked, Budget(0)), record, record.read_info())
    ask_trees(CLASSES, [TOY_TREE], _settings(), again, _one_by_one())
    assert asked.calls == []
    assert record.read_tree_answers() == before
    assert tree_results(before, CLASS_INFOS, [TOY_TREE], _settings()) == results


def test_the_cap_counts_a_whole_tree_as_one_call(tmp_path):
    settings = _settings()
    record = _record(tmp_path / "run", settings)
    asked = Asked()
    capped = RecordedTreeAnswerer(
        BudgetedTreeAnswerer(asked, Budget(3)), record, record.read_info()
    )
    with pytest.raises(BudgetExhaustedError):
        ask_trees(CLASSES, [TOY_TREE], settings, capped, _one_by_one())
    assert (len(asked.calls), len(record.read_tree_answers())) == (3, 3)


# The mode `question`


def _in_both_modes(folder: Path, framework: str) -> list[Path]:
    """A run of the mode `tree` and one of the mode `question`, on the same file of answers."""
    answers = FIX / f"answers-{framework}-tree.yaml"
    command = ["run", str(MODEL), "--framework", framework, "--answers", str(answers)]
    runs = [folder / mode for mode in ("tree", "question")]
    for run in runs:
        assert cli.main([*command, "--mode", run.name, "--out", str(run)]) == 0
    return runs


@pytest.mark.parametrize("name", shipped_ids())
def test_the_mode_question_asks_each_question_of_the_tree_in_a_call_of_its_own(name):
    """INV-5."""
    frameworks = load_frameworks([name])
    trees = _calls(*frameworks, runs=3, seed=4)
    single = _calls(*frameworks, runs=3, seed=4, mode="question")
    assert single == [replace(call, asks=(ask,)) for call in trees for ask in call.asks]


@pytest.mark.parametrize("name", ["d3", "ontoclean"])
def test_the_mode_question_gives_the_results_of_the_tree_for_the_same_answers(tmp_path, name):
    tree, question = _in_both_modes(tmp_path, name)
    for file in ("results.jsonl", "report.md", "report-detail.md"):
        assert (question / file).read_bytes() == (tree / file).read_bytes()
    info = RunRecord(question).read_info()
    lines = RunRecord(question).read_tree_answers()
    assert (info.prompt_version, info.settings.mode) == (TREE_PROMPT, "question")
    assert {(line.mode, len(line.answers)) for line in lines} == {("question", 1)}
    assert info.calls == len(lines)


def test_both_modes_are_scored_alike_but_for_their_calls(tmp_path):
    out = tmp_path / "table.md"
    assert _compare(out, *_in_both_modes(tmp_path, "d3")) == 0
    table = _table(out)
    assert table.pop("Calls") == ["40", "960"]
    assert [name for name, values in table.items() if len(set(values)) > 1] == [
        "Figure",
        "Setting: mode",
    ]


def _single(run: int, question: str, *words: str | None) -> TreeLine:
    answers = (RecordedTreeAnswer(question, words, ""),)
    return replace(_line(run), key=f"k{run}{question}", mode="question", answers=answers)


ONE_RUN = [_single(0, "q1", "yes"), _single(0, "q2", "yes")]


@pytest.mark.parametrize(
    ("lines", "what"),
    [
        ([*ONE_RUN, _single(1, "q1", "yes")], "run 1 lacks question 'q2'"),
        (
            [*ONE_RUN, _single(1, "q1", "yes"), replace(_single(1, "q2", "yes"), look=2)],
            "run 1 lacks question 'q2'",
        ),
        ([*ONE_RUN, ONE_RUN[1]], "run 0 has 2 answers to question 'q2', needs exactly one"),
        ([_single(0, "q1", "maybe"), ONE_RUN[1]], "run 0 has 'maybe' for question 'q1'"),
    ],
    ids=["missing", "second-look-only", "doubled", "word-of-another-scale"],
)
@pytest.mark.parametrize("read", [tree_results, tree_choices])
def test_a_question_without_exactly_one_line_is_named(read, lines, what):
    with pytest.raises(ClassifierError) as error:
        read(lines, CLASS_INFOS[:1], [TOY_TREE], _settings(runs=2, mode="question"))
    assert f"class 'Shelf' of 'rooms': framework 'toy': {what}" in str(error.value)


def test_an_unreadable_answer_of_one_question_is_a_missing_one():
    lines = [ONE_RUN[0], _single(0, "q2", None)]
    settings = _settings(runs=1, mode="question")
    [result] = tree_results(lines, CLASS_INFOS[:1], [TOY_TREE], settings)
    assert (result.band, result.missing) == ("weak", ("q2",))
