"""The record of the command `run` of concept-classification, and the answers taken from it."""

import sys
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier import __version__
from classifier.adapters.framework_files import load_frameworks
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.recorded_answerer import RecordedAnswerer, RecordedTreeAnswerer
from classifier.adapters.run_record import RunRecord
from classifier.domain.results import RecordedAnswer, ResultLine
from classifier.domain.types import (
    Answer,
    AnswererError,
    Ask,
    BudgetExhaustedError,
    ClassContext,
    FatalAnswererError,
    TreeAnswer,
    TreeAsk,
    TreeCall,
)
from classifier.entrypoints import cli
from classifier.services.calls import Budget
from classifier.services.run import BudgetedAnswerer, result_lines, run

FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"
ANSWERS = FIX / "answers-d3-walk.yaml"
D3 = load_frameworks(["d3"])
CLASSES = read_model([MODEL]).classes

YES = Answer("Yes", "low", "because")
ASK = Ask("q1", "Does [] happen?", ("Yes", "No"), "toy", "1.0")
SHELF = ClassContext("Shelf", "A plank on a wall.", (), ("Furniture",), "rooms")


class Inner:
    """Gives one reply to every ask; a reply that is an exception is raised."""

    sha256 = "none"  # the command records it as that of the answers file

    def __init__(self, reply: Answer | Exception = YES):
        self.reply = reply
        self.calls = 0

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        self.calls += 1
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


@pytest.fixture
def finished(tmp_path) -> RunRecord:
    """The record of a finished run on the fixture model."""
    folder = tmp_path / "run"
    command = ["run", str(MODEL), "--framework", "d3", "--mode", "walk"]
    assert cli.main([*command, "--answers", str(ANSWERS), "--out", str(folder)]) == 0
    return RunRecord(folder)


def test_run_yaml_describes_the_run(finished):
    info = finished.read_info()
    raw = yaml.safe_load((finished.folder / "run.yaml").read_text(encoding="utf-8"))
    assert (raw["tool_version"], raw["prompt_version"]) == (__version__, "walk-1")
    assert (raw["answered_by"], raw["settings"]["answers"]) == ("scripted", str(ANSWERS))
    assert raw["model"] == {
        "files": [str(MODEL / "loans.yaml"), str(MODEL / "people.yaml")],
        "sha256": read_model([MODEL]).sha256,
    }
    assert raw["frameworks"] == [{"id": "d3", "version": D3[0].version}]
    assert [(c.name, c.module, c.parents) for c in info.classes] == [
        (c.label, c.module, c.parents) for c in CLASSES
    ]
    assert info.calls == len(finished.read_answers())
    assert info.started <= info.ended


def test_the_results_hold_the_leaf_reached_or_none(finished):
    assert [(line.label, line.best) for line in finished.read_results()] == [
        ("BookCopy", "non-agentive-physical-object"),
        ("BookLoan", "accomplishment"),
        ("LoanPeriod", "time-interval"),
        ("CopyCondition", None),
        ("ReadingRoom", "feature"),
        ("LibraryReader", "agentive-physical-object"),
        ("YoungReader", None),
        ("CardStanding", None),
    ]
    assert finished.read_results()[0] == ResultLine(
        "BookCopy", "loans", "d3", "non-agentive-physical-object"
    )


def test_the_same_answers_asked_again_make_no_call(finished):
    """Scenario: A run leaves a record that is reused."""
    before = (finished.folder / "answers.jsonl").read_bytes()
    inner = Inner(AssertionError("a call was made"))
    answerer = RecordedAnswerer(BudgetedAnswerer(inner, Budget(0)), finished, finished.read_info())
    outcome = run(CLASSES, D3, answerer)
    assert result_lines(outcome.runs) == finished.read_results()
    assert inner.calls == 0
    assert (finished.folder / "answers.jsonl").read_bytes() == before


@pytest.fixture
def empty(finished, tmp_path) -> RunRecord:
    """A record without answers, with the description of the finished run."""
    record = RunRecord.create(tmp_path / "empty")
    record.write_info(finished.read_info())
    return record


def test_a_new_answer_is_recorded_before_it_is_returned(empty):
    inner = Inner()
    answerer = RecordedAnswerer(inner, empty, empty.read_info())
    assert answerer.answer(ASK, SHELF) == inner.reply
    [line] = empty.read_answers()
    assert (line.label, line.module, line.framework, line.framework_version) == (
        "Shelf",
        "rooms",
        "toy",
        "1.0",
    )
    assert (line.mode, line.run, line.look, line.model) == ("walk", 0, 1, "scripted")
    assert (line.answers[0].id, line.answers[0].confidence) == ("q1", "low")
    assert answerer.answer(ASK, SHELF) == inner.reply
    assert (inner.calls, len(empty.read_answers())) == (1, 1)


@pytest.mark.parametrize(
    ("ask", "context"),
    [
        (replace(ASK, question_id="q2"), SHELF),
        (replace(ASK, framework_id="other"), SHELF),
        (replace(ASK, framework_version="1.1"), SHELF),
        (ASK, replace(SHELF, module="halls")),
        (ASK, replace(SHELF, definition="A board on a wall.")),
        (ASK, replace(SHELF, parents=())),
    ],
    ids=["question", "framework", "version", "module", "definition", "parents"],
)
def test_another_question_framework_or_class_is_asked(empty, ask, context):
    inner = Inner()
    answerer = RecordedAnswerer(inner, empty, empty.read_info())
    answerer.answer(ASK, SHELF)
    answerer.answer(ask, context)
    assert inner.calls == 2


@pytest.mark.parametrize(
    "change",
    [
        lambda info: {"prompt_version": "walk-2"},
        lambda info: {"answered_by": "another"},
        lambda info: {"settings": info.settings.model_copy(update={"seed": 1})},
    ],
    ids=["prompt", "model", "seed"],
)
def test_an_answer_to_another_prompt_model_or_seed_is_not_reused(empty, change):
    info, inner = empty.read_info(), Inner()
    RecordedAnswerer(inner, empty, info).answer(ASK, SHELF)
    other = info.model_copy(update=change(info))
    RecordedAnswerer(inner, empty, other).answer(ASK, SHELF)
    assert inner.calls == 2


CALL = TreeCall(
    asks=(TreeAsk("q1", "Is []?", "", ("Yes", "No")), TreeAsk("q2", "Does []?", "", ("Yes", "No"))),
    framework_id="toy",
    framework_version="1.0",
    run=0,
    look=1,
    scale=("yes", "no"),
)


class InnerTree:
    """Answers "yes" to every question of a call."""

    def __init__(self) -> None:
        self.calls = 0

    def answer_tree(self, call: TreeCall, context: ClassContext) -> tuple[TreeAnswer, ...]:
        self.calls += 1
        return tuple(TreeAnswer(ask.question_id, ("yes",), context.label) for ask in call.asks)


def test_a_call_of_a_tree_is_recorded_once_and_reused(empty):
    inner = InnerTree()
    answerer = RecordedTreeAnswerer(inner, empty, empty.read_info())
    answers = answerer.answer_tree(CALL, SHELF)
    again = RecordedTreeAnswerer(inner, empty, empty.read_info())
    assert answerer.answer_tree(CALL, SHELF) == again.answer_tree(CALL, SHELF) == answers
    assert inner.calls == 1
    [line] = empty.read_tree_answers()
    assert (line.label, line.module, line.framework, line.run, line.look) == (
        "Shelf",
        "rooms",
        "toy",
        0,
        1,
    )
    assert {given.id: given.words for given in line.answers} == {"q1": ("yes",), "q2": ("yes",)}


@pytest.mark.parametrize(
    "change",
    [
        {"run": 1},
        {"look": 2},
        {"scale": ("yes", "unclear", "no")},
        {"asks": CALL.asks[::-1]},
        {"asks": CALL.asks[:1]},
        {"framework_version": "1.1"},
    ],
    ids=["run", "look", "scale", "order", "questions", "version"],
)
def test_another_call_of_a_tree_is_made(empty, change):
    inner = InnerTree()
    answerer = RecordedTreeAnswerer(inner, empty, empty.read_info())
    answerer.answer_tree(CALL, SHELF)
    answerer.answer_tree(replace(CALL, **change), SHELF)
    assert inner.calls == 2


def test_a_failed_ask_is_recorded_and_fails_again_without_a_call(empty):
    inner = Inner(AnswererError("no reply"))
    for _start in range(2):
        answerer = RecordedAnswerer(inner, empty, empty.read_info())
        for _ask in range(2):
            with pytest.raises(AnswererError, match="no reply"):
                answerer.answer(ASK, SHELF)
    assert inner.calls == 1
    [line] = empty.read_answers()
    assert (line.label, line.answers) == ("Shelf", (RecordedAnswer("q1", None, None, "no reply"),))


@pytest.mark.parametrize("failure", [FatalAnswererError("no login"), BudgetExhaustedError("cap")])
def test_an_ask_that_ends_the_run_records_nothing(empty, failure):
    answerer = RecordedAnswerer(Inner(failure), empty, empty.read_info())
    with pytest.raises(type(failure)):
        answerer.answer(ASK, SHELF)
    assert empty.read_answers() == []


def _started_run(tmp_path: Path, *more: str, answers: Path = ANSWERS) -> RunRecord:
    folder = tmp_path / "stopped"
    command = ["run", str(MODEL), "--framework", "d3", "--mode", "walk", "--out", str(folder)]
    assert cli.main([*command, "--answers", str(answers), *more]) == 2
    return RunRecord(folder)


def test_a_run_that_stops_keeps_its_answers_and_has_no_results(tmp_path, capsys):
    partial = tmp_path / "partial.yaml"
    script = yaml.safe_load(ANSWERS.read_text(encoding="utf-8"))
    partial.write_text(yaml.safe_dump({"BookCopy": script["BookCopy"]}), encoding="utf-8")

    record = _started_run(tmp_path, answers=partial)

    captured = capsys.readouterr()
    assert captured.out == ""
    assert [part for part in ("BookLoan", str(record.folder)) if part not in captured.err] == []
    assert {path.name for path in record.folder.iterdir()} == {"run.yaml", "answers.jsonl"}
    assert {line.label for line in record.read_answers()} == {"BookCopy"}
    assert record.read_info().ended is not None


def test_the_cap_stops_the_run_after_that_many_calls(tmp_path, capsys):
    record = _started_run(tmp_path, "--max-calls", "3")
    refusal = capsys.readouterr().err
    assert [part for part in ("--max-calls 3", str(record.folder)) if part not in refusal] == []
    assert (len(record.read_answers()), record.read_info().calls) == (3, 3)


def test_a_run_whose_every_ask_fails_is_finished_and_each_failure_is_a_call(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "ScriptedAnswerer", lambda _path: Inner(AnswererError("no reply")))
    folder = tmp_path / "failed"
    command = ["run", str(MODEL), "--framework", "d3", "--mode", "walk", "--out", str(folder)]
    assert cli.main([*command, "--answers", str(ANSWERS)]) == 0
    record = RunRecord(folder)
    assert [line.failed for line in record.read_results()] == [True] * 7 + [False]  # no definition
    assert (len(record.read_answers()), record.read_info().calls) == (7, 7)
