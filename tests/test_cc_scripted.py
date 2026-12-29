"""The scripted answerer of concept-classification, and the invented answers to D3 it reads."""

import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.framework_files import load_framework
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.scripted_answerer import ScriptedAnswerer, ScriptedTreeAnswerer
from classifier.domain.types import (
    CANNOT_TELL,
    Answer,
    Ask,
    ClassContext,
    FatalAnswererError,
    TreeAnswer,
    TreeAsk,
    TreeCall,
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
            ("? [Kite, Ball]\n: {}", "unhashable"),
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
            "list as a key",
        ],
    )
    def test_that_is_wrong_is_refused_when_loaded(
        self, tmp_path: Path, content: str, message: str
    ) -> None:
        with pytest.raises(FatalAnswererError) as error:
            scripted(tmp_path, content)

        assert str(error.value).startswith(f"{tmp_path / 'answers.yaml'}: ")
        assert message in str(error.value)

    @pytest.mark.parametrize("answerer", [ScriptedAnswerer, ScriptedTreeAnswerer])
    @pytest.mark.parametrize(
        ("reason", "kind"), [("*c", "a list"), ("{d: *c}", "a mapping")], ids=["list", "mapping"]
    )
    def test_with_a_nested_value_is_refused_without_writing_it_out(
        self, tmp_path: Path, answerer: type, reason: str, kind: str
    ) -> None:
        path = tmp_path / "answers.yaml"
        nested = [f"a: &a [{', '.join('x' * 10)}]"]
        nested += [f"{name}: &{name} [{', '.join([f'*{of}'] * 10)}]" for name, of in ("ba", "cb")]
        path.write_text("\n".join([*nested, entry(reason=reason)]), encoding="utf-8")

        with pytest.raises(FatalAnswererError) as error:
            answerer(path)

        refusal = str(error.value).removeprefix(f"{path}: ")
        assert f"reason: Input should be a valid string, not {kind}" in refusal
        assert "put it in quotes" not in refusal
        assert len(refusal) < 1000

    def test_that_is_missing_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(FatalAnswererError, match="absent.yaml"):
            ScriptedAnswerer(tmp_path / "absent.yaml")


SCALE = ("yes", "no")
FLIES = TreeAsk("1", "Does [] fly?", "", ("Yes", "No"))
MADE_OF = TreeAsk("2", "What is [] made of?", "Suppose: Does [] fly? -> Yes", ("Paper", "Silk"))


def reply(folder: Path, content: str, ask: TreeAsk = FLIES, run: int = 0) -> TreeAnswer:
    """The answer to one question about Kite, from the YAML text of its entry in the file."""
    path = folder / "answers.yaml"
    path.write_text(f'Kite: {{"{ask.question_id}": {content}}}', encoding="utf-8")
    call = TreeCall((ask,), "toy", "1", run, 1, SCALE)
    [answer] = ScriptedTreeAnswerer(path).answer_tree(call, KITE)
    return answer


class TestTreeAnswer:
    def test_holds_one_word_for_yes_and_no(self, tmp_path: Path) -> None:
        answer = reply(tmp_path, '{word: "yes", reason: It has wings.}', run=4)

        assert answer == TreeAnswer("1", ("yes",), "It has wings.")

    @pytest.mark.parametrize("positions", [("1", "2"), ('"1"', '"2"')], ids=["number", "text"])
    def test_holds_a_word_for_each_option(self, tmp_path: Path, positions: tuple[str, str]) -> None:
        first, second = positions
        content = f'{{words: {{{second}: "no", {first}: "yes"}}, reason: It is light.}}'

        assert reply(tmp_path, content, MADE_OF).words == ("yes", "no")

    @pytest.mark.parametrize("word", ["0.9", '"0.9"', "null", "perhaps"])
    def test_that_is_no_word_of_the_scale_is_missing(self, tmp_path: Path, word: str) -> None:
        """INV-4."""
        one = reply(tmp_path, f"{{word: {word}, reason: A guess.}}")
        each = reply(tmp_path, f'{{words: {{1: {word}, 2: "no"}}, reason: A guess.}}', MADE_OF)

        assert (one.words, each.words) == ((None,), (None, "no"))

    def test_may_differ_by_run(self, tmp_path: Path) -> None:
        content = '[{word: "yes", reason: It flies.}, {word: "no", reason: It is flown.}]'

        assert [reply(tmp_path, content, run=run).words for run in (0, 1)] == [("yes",), ("no",)]
        with pytest.raises(FatalAnswererError) as error:
            reply(tmp_path, content, run=2)
        assert "class 'Kite': question '1': run 2: no scripted answer" in str(error.value)

    @pytest.mark.parametrize(
        ("content", "ask", "message"),
        [
            ("{word: yes, reason: r}", FLIES, "word: Value error, a word is expected, not True"),
            ("{words: {1: no}, reason: r}", MADE_OF, "a word is expected, not False: put it in qu"),
            ('{words: {yes: "no"}, reason: r}', MADE_OF, "not True: put it in quotes"),
            ('[{word: "yes"}]', FLIES, "reason: Field required"),
            ('{word: "yes", sure: "no", reason: r}', FLIES, "sure: "),
            ("{reason: r}", FLIES, "the question needs `word`"),
            ('{word: "yes", reason: r}', MADE_OF, "the question needs `words`"),
        ],
        ids=["unquoted", "unquoted-no", "position", "no-reason", "field", "no-word", "one-word"],
    )
    def test_that_is_wrong_is_fatal(
        self, tmp_path: Path, content: str, ask: TreeAsk, message: str
    ) -> None:
        with pytest.raises(FatalAnswererError) as error:
            reply(tmp_path, content, ask)

        assert f"class 'Kite': question '{ask.question_id}': " in str(error.value)
        assert message in str(error.value)

    @pytest.mark.parametrize(("label", "question"), [("Kite", "3"), ("Ball", "1")])
    def test_that_is_not_scripted_is_fatal(self, tmp_path: Path, label: str, question: str) -> None:
        path = tmp_path / "answers.yaml"
        path.write_text('Kite: {"1": {word: "yes", reason: It flies.}}', encoding="utf-8")
        call = TreeCall((replace(FLIES, question_id=question),), "toy", "1", 0, 1, SCALE)

        with pytest.raises(FatalAnswererError) as error:
            ScriptedTreeAnswerer(path).answer_tree(call, replace(KITE, label=label))

        assert f"class '{label}': question '{question}': no scripted answer" in str(error.value)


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
