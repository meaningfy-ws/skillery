"""The baseline walk of concept-classification: one question at a time, over a tree and over tags."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.domain.framework import Framework, TagSet
from classifier.domain.types import (
    Answer,
    AnswererError,
    Ask,
    ClassContext,
    FatalAnswererError,
    Step,
    TagResult,
    TagSetResult,
    WalkResult,
)
from classifier.services.tags import answer_tag_set
from classifier.services.walk import walk

PROVENANCE = {"source": "https://example.org/toy", "status": "derived"}

TREE = Framework.model_validate(
    {
        "id": "toy",
        "name": "Toy",
        "version": "1",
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
                "id": "q1",
                "text": "Does it happen?",
                "concept": "Happening",
                "options": [
                    {"label": "Yes", "category": "event"},
                    {"label": "No", "next": "q2"},
                ],
            },
            {
                **PROVENANCE,
                "id": "q2",
                "text": "Can it be touched?",
                "concept": "Touchable",
                "options": [
                    {"label": "Yes", "category": "thing"},
                    {"label": "No", "exit": True},
                ],
            },
        ],
        "categories": [
            {**PROVENANCE, "id": "event", "label": "Event", "group": "all"},
            {**PROVENANCE, "id": "thing", "label": "Thing", "group": "all"},
        ],
    }
)

TAGS = TagSet.model_validate(
    {
        "id": "toy-tags",
        "tags": [
            {**PROVENANCE, "id": "stable", "text": "Is it stable?", "values": ["+", "-"]},
            {**PROVENANCE, "id": "whole", "text": "Is it a whole?", "values": ["+", "-"]},
        ],
    }
)

STEP_1 = Step("q1", "Does it happen?", "No", "high", "because", "Happening")


class ToyAnswerer:
    """Answers by question id; a reply that is an exception is raised."""

    def __init__(self, **replies: Answer | Exception):
        self.replies = replies
        self.asks: list[Ask] = []

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        self.asks.append(ask)
        reply = self.replies[ask.question_id]
        if isinstance(reply, Exception):
            raise reply
        return reply


def _says(choice: str, confidence: str = "high") -> Answer:
    return Answer(choice, confidence, "because")


def _toy_class(definition: str | None = "A plank on a wall.") -> ClassContext:
    return ClassContext("Shelf", definition, (), (), "toy")


def _step_2(choice: str, confidence: str = "high") -> Step:
    return Step("q2", "Can it be touched?", choice, confidence, "because", "Touchable")


def test_the_answers_lead_to_a_leaf():
    answerer = ToyAnswerer(q1=_says("No"), q2=_says("Yes"))
    result = walk(TREE, _toy_class(), answerer)
    assert result == WalkResult("classified", "thing", (STEP_1, _step_2("Yes")))
    assert answerer.asks == [
        Ask("q1", "Does it happen?", ("Yes", "No"), "toy", "1"),
        Ask("q2", "Can it be touched?", ("Yes", "No"), "toy", "1"),
    ]


def test_a_way_out_gives_no_category_and_names_the_last_concept():
    result = walk(TREE, _toy_class(), ToyAnswerer(q1=_says("No"), q2=_says("No")))
    assert result == WalkResult("unclassified", None, (STEP_1, _step_2("No")), "Touchable")


def test_cannot_tell_stops_the_walk():
    answerer = ToyAnswerer(q1=_says("cannot_tell", "cannot_tell"))
    result = walk(TREE, _toy_class(), answerer)
    step = Step("q1", "Does it happen?", "cannot_tell", "cannot_tell", "because", "Happening")
    assert result == WalkResult("uncertain", None, (step,), "Happening")
    assert len(answerer.asks) == 1


@pytest.mark.parametrize(
    ("confidence", "outcome"),
    [
        ("high", "classified"),
        ("medium", "classified"),
        ("low", "uncertain"),
        ("cannot_tell", "uncertain"),
    ],
)
def test_a_doubtful_step_on_the_way_makes_the_category_uncertain(confidence, outcome):
    answerer = ToyAnswerer(q1=_says("No", confidence), q2=_says("Yes"))
    result = walk(TREE, _toy_class(), answerer)
    assert (result.outcome, result.category) == (outcome, "thing")


def test_an_unknown_option_is_an_error_that_keeps_the_trail():
    result = walk(TREE, _toy_class(), ToyAnswerer(q1=_says("No"), q2=_says("Perhaps")))
    assert result == WalkResult("error", None, (STEP_1, _step_2("Perhaps")))


def test_a_failed_ask_is_an_error_that_keeps_the_trail():
    result = walk(TREE, _toy_class(), ToyAnswerer(q1=_says("No"), q2=AnswererError("no reply")))
    assert result == WalkResult("error", None, (STEP_1,))


@pytest.mark.parametrize("definition", [None, "", "  \n"])
def test_a_class_without_a_definition_is_not_asked_about(definition):
    answerer = ToyAnswerer()
    context = _toy_class(definition)
    assert walk(TREE, context, answerer) == WalkResult("no-definition", None, ())
    assert answer_tag_set(TREE, TAGS, context, answerer) == TagSetResult(
        "toy-tags", "no-definition", ()
    )
    assert answerer.asks == []


@pytest.mark.parametrize("failure", [FatalAnswererError("no login"), RuntimeError("a bug")])
def test_a_fatal_failure_and_a_bug_pass_through(failure):
    answerer = ToyAnswerer(q1=failure, stable=failure)
    with pytest.raises(type(failure)):
        walk(TREE, _toy_class(), answerer)
    with pytest.raises(type(failure)):
        answer_tag_set(TREE, TAGS, _toy_class(), answerer)


def test_the_answers_set_the_tags():
    answerer = ToyAnswerer(stable=_says("+"), whole=_says("-", "medium"))
    assert answer_tag_set(TREE, TAGS, _toy_class(), answerer) == TagSetResult(
        "toy-tags",
        "answered",
        (
            TagResult("stable", "classified", "+", "because", "high", "Is it stable?"),
            TagResult("whole", "classified", "-", "because", "medium", "Is it a whole?"),
        ),
    )
    assert answerer.asks == [
        Ask("stable", "Is it stable?", ("+", "-"), "toy", "1"),
        Ask("whole", "Is it a whole?", ("+", "-"), "toy", "1"),
    ]


FAILED_TAG = TagResult("stable", "error", None, None, None, "Is it stable?")


@pytest.mark.parametrize(
    ("reply", "expected"),
    [
        (
            _says("cannot_tell", "low"),
            TagResult("stable", "uncertain", None, "because", "low", "Is it stable?"),
        ),
        (
            _says("+", "low"),
            TagResult("stable", "uncertain", "+", "because", "low", "Is it stable?"),
        ),
        (_says("Perhaps"), FAILED_TAG),
        (AnswererError("no reply"), FAILED_TAG),
    ],
    ids=["cannot-tell", "low-confidence", "unknown-value", "failed-ask"],
)
def test_a_doubtful_or_failed_tag_does_not_stop_the_next(reply, expected):
    result = answer_tag_set(TREE, TAGS, _toy_class(), ToyAnswerer(stable=reply, whole=_says("+")))
    assert result.tags == (
        expected,
        TagResult("whole", "classified", "+", "because", "high", "Is it a whole?"),
    )
