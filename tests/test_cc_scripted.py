"""The scripted answerer of concept-classification, and the invented answers to D3 it reads."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.framework_files import load_framework
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.scripted_answerer import ScriptedAnswerer
from classifier.domain.types import (
    CANNOT_TELL,
    Answer,
    Ask,
    ClassContext,
    FatalAnswererError,
    WalkResult,
)
from classifier.services.walk import walk

ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "tests/fixtures/concept_classification"
ANSWERS = FIXTURES / "answers-d3-walk.yaml"
D3 = load_framework(ROOT / "skills/concept-classification/assets/frameworks/d3.yaml")
CLASSES = {context.label: context for context in read_model([FIXTURES / "model"]).classes}

KITE = ClassContext(label="Kite", definition="A toy.", slots=(), parents=(), module="toys")
ASK = Ask("1.1", "Does [] fly?", ("Yes", "No"), "toy", "1")


def scripted(folder: Path, content: str) -> ScriptedAnswerer:
    path = folder / "answers.yaml"
    path.write_text(content, encoding="utf-8")
    return ScriptedAnswerer(path)


def entry(choice: str = '"Yes"', confidence: str = "high", reason: str = "It has wings.") -> str:
    return f'Kite: {{"1.1": {{choice: {choice}, confidence: {confidence}, reason: {reason}}}}}'


class TestAnswer:
    def test_gives_the_answer_of_the_class_to_the_question(self, tmp_path: Path) -> None:
        answer = scripted(tmp_path, entry()).answer(ASK, KITE)

        assert answer == Answer("Yes", "high", "It has wings.")

    def test_may_be_cannot_tell(self, tmp_path: Path) -> None:
        answer = scripted(tmp_path, entry(choice=CANNOT_TELL)).answer(ASK, KITE)

        assert answer.choice == CANNOT_TELL

    @pytest.mark.parametrize(
        ("label", "question_id"), [("Kite", "1.2"), ("Ball", "1.1")], ids=["question", "class"]
    )
    def test_that_is_not_scripted_is_fatal(
        self, tmp_path: Path, label: str, question_id: str
    ) -> None:
        answerer = scripted(tmp_path, entry())
        context = ClassContext(label, "A toy.", (), (), "toys")

        with pytest.raises(FatalAnswererError) as error:
            answerer.answer(Ask(question_id, "?", ("Yes", "No"), "toy", "1"), context)

        assert f"class '{label}': question '{question_id}': no scripted answer" in str(error.value)

    def test_outside_the_options_is_fatal(self, tmp_path: Path) -> None:
        answerer = scripted(tmp_path, entry(choice="Perhaps"))

        with pytest.raises(FatalAnswererError) as error:
            answerer.answer(ASK, KITE)

        assert "class 'Kite': question '1.1': 'Perhaps' is not one of Yes, No" in str(error.value)


class TestFile:
    @pytest.mark.parametrize(
        ("content", "message"),
        [
            (entry(choice="Yes"), "class 'Kite': question '1.1': choice: "),
            (entry(confidence="certain"), "class 'Kite': question '1.1': confidence: "),
            ('Kite: {"1.1": {choice: "Yes", confidence: low}}', "question '1.1': reason: "),
            (entry().replace('"1.1"', "1.1"), "class 'Kite': question '1.1': "),
            ('Kite: "Yes"', "class 'Kite': "),
            (f"{entry()}\n{entry()}", "Kite"),
            ("Kite: [unclosed", ""),
            ("", ""),
            (entry(reason=r'"half a character: \ud800"'), "invalid Unicode character"),
        ],
        ids=[
            "unquoted Yes",
            "unknown confidence",
            "no reason",
            "unquoted id",
            "class without questions",
            "class given twice",
            "malformed",
            "empty",
            "not encodable",
        ],
    )
    def test_that_is_wrong_is_refused_when_loaded(
        self, tmp_path: Path, content: str, message: str
    ) -> None:
        with pytest.raises(FatalAnswererError) as error:
            scripted(tmp_path, content)

        assert str(error.value).startswith(f"{tmp_path / 'answers.yaml'}: ")
        assert message in str(error.value)

    def test_that_is_missing_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(FatalAnswererError, match="absent.yaml"):
            ScriptedAnswerer(tmp_path / "absent.yaml")


@pytest.fixture(scope="module")
def d3_answerer() -> ScriptedAnswerer:
    return ScriptedAnswerer(ANSWERS)


class TestInventedAnswersToD3:
    @pytest.mark.parametrize("label", CLASSES)
    def test_cover_every_question(self, d3_answerer: ScriptedAnswerer, label: str) -> None:
        for question in D3.questions:
            options = tuple(o.label for o in question.options)
            ask = Ask(question.id, question.text, options, D3.id, D3.version)

            assert d3_answerer.answer(ask, CLASSES[label]).reason

    @pytest.mark.parametrize(
        ("label", "outcome", "category", "last_question"),
        [
            ("BookCopy", "classified", "non-agentive-physical-object", "1.1.2.1.2.2"),
            ("BookLoan", "classified", "accomplishment", "1.2.1"),
            ("LoanPeriod", "uncertain", "time-interval", "1.4.3.2"),
            ("CopyCondition", "unclassified", None, "1.3.1"),
            ("ReadingRoom", "classified", "feature", "1.1.2.1.2"),
            ("LibraryReader", "classified", "agentive-physical-object", "1.1.2.1.2.2"),
            ("YoungReader", "uncertain", None, "1.1.2"),
        ],
    )
    def test_end_the_walks_in_varied_ways(
        self,
        d3_answerer: ScriptedAnswerer,
        label: str,
        outcome: str,
        category: str | None,
        last_question: str,
    ) -> None:
        result = walk(D3, CLASSES[label], d3_answerer)

        assert (result.outcome, result.category) == (outcome, category)
        assert result.trail[-1].question_id == last_question

    def test_hold_one_low_confidence_on_the_way_to_a_leaf(
        self, d3_answerer: ScriptedAnswerer
    ) -> None:
        trail = walk(D3, CLASSES["LoanPeriod"], d3_answerer).trail

        assert [step.question_id for step in trail if step.confidence == "low"] == ["1#3"]

    def test_are_not_asked_for_the_class_without_definition(
        self, d3_answerer: ScriptedAnswerer
    ) -> None:
        result = walk(D3, CLASSES["CardStanding"], d3_answerer)

        assert result == WalkResult("no-definition", None, ())
