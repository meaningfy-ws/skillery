"""The run service and the reports of concept-classification, over the invented fixture model."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.linkml_reader import read_model
from classifier.adapters.report import report_texts
from classifier.domain.framework import Framework
from classifier.domain.results import ResultLine, TagLine
from classifier.domain.types import (
    Answer,
    AnswererError,
    Ask,
    ClassContext,
    ClassifierError,
    ClassRun,
    FatalAnswererError,
    FrameworkEntry,
    UnknownClassError,
    WalkResult,
)
from classifier.services.run import BudgetedAnswerer, result_lines, run, select

MODEL = Path(__file__).parent / "fixtures" / "concept_classification" / "model"
CLASSES = read_model([MODEL]).classes

PROVENANCE = {"source": "https://example.org/toy", "status": "derived"}
HEAD = {
    "version": "1.0",
    "attribution": {
        **PROVENANCE,
        "licence": "none",
        "retrieved": "2026-12-29",
        "checked_on": "2026-12-29",
        "changes": "none",
    },
}
TREE = Framework.model_validate(
    {
        **HEAD,
        "id": "toy",
        "name": "Toy tree",
        "questions": [
            {
                **PROVENANCE,
                "id": "q1",
                "text": "Does [] happen?",
                "concept": "Happening",
                "options": [
                    {"label": "Yes", "category": "event"},
                    {"label": "No", "next": "q2"},
                ],
            },
            {
                **PROVENANCE,
                "id": "q2",
                "text": "Can [] be touched?",
                "concept": "Touchable",
                "options": [
                    {"label": "Yes", "category": "thing"},
                    {"label": "No", "exit": True},
                ],
            },
        ],
        "categories": [
            {**PROVENANCE, "id": "event", "label": "An event", "group": "all"},
            {**PROVENANCE, "id": "thing", "label": "A thing", "group": "all"},
        ],
    }
)
TAGS = Framework.model_validate(
    {
        **HEAD,
        "id": "toy-tags",
        "name": "Toy tags",
        "tagSets": [
            {
                "id": "toy-set",
                "tags": [
                    {**PROVENANCE, "id": "stable", "text": "Is [] stable?", "values": ["+", "-"]},
                    {**PROVENANCE, "id": "whole", "text": "Is [] a whole?", "values": ["+", "-"]},
                ],
            }
        ],
    }
)


def _says(choice: str, confidence: str = "high", reason: str = "because") -> Answer:
    return Answer(choice, confidence, reason)


# By class and question; every other ask is answered `Yes`, or `+` for a tag.
REPLIES = {
    ("BookCopy", "q1"): _says("No"),
    ("LoanPeriod", "q1"): _says("cannot_tell", "cannot_tell", "one | two\nlines"),
    ("CopyCondition", "q1"): _says("No"),
    ("CopyCondition", "q2"): _says("No"),
    ("ReadingRoom", "q1"): _says("No", "low"),
    ("LibraryReader", "q1"): AnswererError("no reply"),
    ("YoungReader", "q1"): _says("Perhaps"),
    ("BookCopy", "stable"): _says("-"),
    ("BookCopy", "whole"): _says("cannot_tell", "cannot_tell"),
    ("LoanPeriod", "stable"): AnswererError("no reply"),
    ("LoanPeriod", "whole"): AnswererError("no reply"),
}


class ToyAnswerer:
    def __init__(self, replies: dict[tuple[str, str], Answer | Exception] = REPLIES):
        self.replies = replies
        self.asked: list[str] = []

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        self.asked.append(context.label)
        reply = self.replies.get((context.label, ask.question_id), _says(ask.options[0]))
        if isinstance(reply, Exception):
            raise reply
        return reply


def _failing_at(question_id: str) -> ToyAnswerer:
    return ToyAnswerer({(c.label, question_id): AnswererError("no reply") for c in CLASSES})


def _reports(frameworks: list[Framework]) -> tuple[str, str]:
    texts = report_texts(run(CLASSES, frameworks, ToyAnswerer()).runs, frameworks)
    return texts["report.md"], texts["report-detail.md"]


def test_the_report_has_one_row_per_class_and_a_stopped_walk_has_no_category():
    """Scenario: The baseline walk gives a readable report."""
    brief, _ = _reports([TREE])
    assert brief == (
        "# Classification report\n"
        "\n"
        "## Toy tree (toy, version 1.0)\n"
        "\n"
        "| Class | Category |\n"
        "|---|---|\n"
        "| BookCopy | A thing |\n"
        "| BookLoan | An event |\n"
        "| LoanPeriod | no category |\n"
        "| CopyCondition | no category |\n"
        "| ReadingRoom | A thing |\n"
        "| LibraryReader | no category |\n"
        "| YoungReader | no category |\n"
        "| CardStanding | no category |\n"
    )


def test_a_framework_of_tags_shows_each_tag_that_was_asked():
    brief, _ = _reports([TREE, TAGS])
    table = brief.split("## Toy tags (toy-tags, version 1.0)\n\n")[1].splitlines()
    assert table[2] == "| BookCopy | stable: -, whole: no value |"
    assert table[3] == "| BookLoan | stable: +, whole: + |"
    assert table[4] == "| LoanPeriod | stable: no value, whole: no value |"
    assert table[-1] == "| CardStanding | no category |"


def test_the_detail_says_each_outcome_in_plain_words():
    _, detail = _reports([TREE])
    outcomes = {
        section.splitlines()[0]: section.splitlines()[4] for section in detail.split("\n## ")[1:]
    }
    failed = "No category: a question got no answer, or an answer outside its options."
    assert outcomes == {
        "BookCopy (loans)": "A thing.",
        "BookLoan (loans)": "An event.",
        "LoanPeriod (loans)": 'No category: stopped at "Happening" with "cannot tell".',
        "CopyCondition (loans)": 'No category: the framework ends without one at "Touchable".',
        "ReadingRoom (loans)": "A thing, with a doubtful answer on the way.",
        "LibraryReader (people)": failed,
        "YoungReader (people)": failed,
        "CardStanding (people)": "No category: the class has no definition.",
    }


def test_the_detail_has_the_answers_per_question():
    _, detail = _reports([TREE])
    sections = detail.split("\n## ")
    assert sections[1] == (
        "BookCopy (loans)\n"
        "\n"
        "### Toy tree (toy, version 1.0)\n"
        "\n"
        "A thing.\n"
        "\n"
        "1. Does BookCopy happen? -> No (high): because\n"
        "2. Can BookCopy be touched? -> Yes (high): because\n"
    )
    asked = "1. Does LoanPeriod happen? -> cannot tell (cannot tell): one | two lines"
    assert asked in sections[3].splitlines()


def test_the_detail_has_the_answers_per_tag():
    _, detail = _reports([TAGS])
    sections = detail.split("\n## ")
    assert sections[1].splitlines()[4:] == [
        "Tags only.",
        "",
        "1. Is BookCopy stable? -> - (high): because",
        "2. Is BookCopy a whole? -> cannot tell (cannot tell): because",
    ]
    assert sections[3].splitlines()[6] == "1. Is LoanPeriod stable? -> no valid answer"
    assert sections[-1].splitlines()[4:] == ["No category: the class has no definition."]


def test_a_class_name_with_a_bar_or_a_line_break_keeps_its_row():
    entry = FrameworkEntry("toy", "1.0", WalkResult("classified", "thing", ()))
    texts = report_texts((ClassRun("A|B\nC", "toy", (entry,)),), [TREE])
    assert texts["report.md"].splitlines()[-1] == "| A\\|B C | A thing |"
    assert "## A|B C (toy)" in texts["report-detail.md"].splitlines()


def test_markup_in_a_name_or_a_reason_shows_as_written():
    hostile = ClassContext("- <b>A</b>", "A plank.", (), (), "a_*b*")
    question = TREE.questions[0].model_copy(update={"text": "[] happens?"})
    tree = TREE.model_copy(update={"name": "Toy `tree`", "questions": [question]})
    answerer = ToyAnswerer({(hostile.label, "q1"): _says("Yes", reason="![x](y) & **z**\n# w")})
    texts = report_texts(run([hostile], [tree], answerer).runs, [tree])
    assert texts["report.md"].splitlines()[2:] == [
        r"## Toy \`tree\` (toy, version 1.0)",
        "",
        "| Class | Category |",
        "|---|---|",
        r"| - \<b>A\</b> | An event |",
    ]
    assert texts["report-detail.md"].splitlines()[2:] == [
        r"## - \<b>A\</b> (a\_\*b\*)",
        "",
        r"### Toy \`tree\` (toy, version 1.0)",
        "",
        "An event.",
        "",
        r"1. \- \<b>A\</b> happens? -> Yes (high): !\[x](y) & \*\*z\*\* # w",
    ]


def test_the_same_answers_give_the_same_reports():
    assert _reports([TREE, TAGS]) == _reports([TREE, TAGS])


def test_a_result_line_has_the_category_or_the_tag_values():
    tree, tags, *_ = result_lines(run(CLASSES, [TREE, TAGS], ToyAnswerer()).runs)
    assert tree == ResultLine("BookCopy", "loans", "toy", "thing")
    assert tags == ResultLine(
        "BookCopy",
        "loans",
        "toy-tags",
        None,
        tags={"stable": TagLine("-"), "whole": TagLine(None)},
    )


def test_the_named_classes_are_selected_in_every_module():
    other = ClassContext("BookCopy", "Another copy.", (), (), "archive")
    chosen = select([*CLASSES, other], ["BookLoan", "BookCopy"])
    assert [(c.module, c.label) for c in chosen] == [
        ("loans", "BookCopy"),
        ("loans", "BookLoan"),
        ("archive", "BookCopy"),
    ]


def test_a_class_that_two_files_of_one_name_define_is_refused_when_selected():
    twins = [*CLASSES, ClassContext("BookCopy", "Another copy.", (), (), "loans")]
    for names in ([], ["BookCopy"]):
        with pytest.raises(ClassifierError, match=r"'BookCopy'.*'loans'"):
            select(twins, names)
    assert [c.label for c in select(twins, ["BookLoan"])] == ["BookLoan"]


def test_an_unknown_class_is_refused():
    with pytest.raises(UnknownClassError, match="Bookshop"):
        select(CLASSES, ["BookCopy", "Bookshop"])


def test_the_call_cap_ends_the_run_and_drops_the_class_half_done():
    answerer = ToyAnswerer()
    # BookCopy takes two asks, BookLoan one, LoanPeriod one, CopyCondition two
    outcome = run(CLASSES, [TREE], BudgetedAnswerer(answerer, 5))
    assert outcome.stop_reason == "budget"
    assert [r.label for r in outcome.runs] == ["BookCopy", "BookLoan", "LoanPeriod"]
    assert len(answerer.asked) == 5


def test_a_run_within_the_call_cap_is_whole():
    outcome = run(CLASSES, [TREE], BudgetedAnswerer(ToyAnswerer(), 100))
    assert outcome.stop_reason is None
    assert len(outcome.runs) == len(CLASSES)


@pytest.mark.parametrize(("framework", "question_id"), [(TREE, "q1"), (TAGS, "stable")])
def test_five_classes_in_error_in_a_row_end_the_run(framework, question_id):
    answerer = _failing_at(question_id)
    if framework is TAGS:
        answerer.replies.update({(c.label, "whole"): AnswererError("no reply") for c in CLASSES})
    outcome = run(CLASSES, [framework], answerer)
    assert outcome.stop_reason == "api-down"
    assert len(outcome.runs) == 5


def test_a_class_that_is_answered_starts_the_count_of_errors_again():
    answerer = _failing_at("q1")
    answerer.replies["LoanPeriod", "q1"] = _says("Yes")
    assert run(CLASSES, [TREE], answerer).stop_reason is None


def test_one_failed_tag_is_not_a_class_in_error():
    assert run(CLASSES, [TAGS], _failing_at("stable")).stop_reason is None


def test_a_fatal_failure_passes_through():
    with pytest.raises(FatalAnswererError, match="no login"):
        run(CLASSES, [TREE], ToyAnswerer({("BookCopy", "q1"): FatalAnswererError("no login")}))
