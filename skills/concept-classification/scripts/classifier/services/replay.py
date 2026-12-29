"""Walk again on the answers a finished run recorded, without the model."""

from collections.abc import Sequence

from classifier.domain.framework import Framework
from classifier.domain.results import AnswerLine, RecordedAnswer
from classifier.domain.settings import ClassInfo
from classifier.domain.types import (
    CANNOT_TELL,
    Answer,
    Ask,
    ClassContext,
    ClassifierError,
    ClassRun,
)
from classifier.services.run import run


class ReplayError(ClassifierError):
    """The record lacks an answer that the walk needs, or holds one outside the options."""


class _Replayed:
    """Gives the recorded answers, found by class, module, framework and question."""

    def __init__(self, lines: Sequence[AnswerLine]) -> None:
        self._answers: dict[tuple[str, str, str, str], RecordedAnswer] = {
            (line.label, line.module, line.framework, answer.id): answer
            for line in lines
            for answer in line.answers
        }

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        where = (
            f"class '{context.label}' of '{context.module}': framework '{ask.framework_id}': "
            f"question '{ask.question_id}'"
        )
        given = self._answers.get(
            (context.label, context.module, ask.framework_id, ask.question_id)
        )
        if given is None:
            raise ReplayError(f"{where}: no recorded answer")
        answer = given.answer()
        if answer.choice not in (*ask.options, CANNOT_TELL):
            raise ReplayError(f"{where}: '{answer.choice}' is not one of {', '.join(ask.options)}")
        return answer


def replay(
    lines: Sequence[AnswerLine], classes: Sequence[ClassInfo], frameworks: Sequence[Framework]
) -> tuple[ClassRun, ...]:
    """The walks of a run whose every class was reached.

    A class without a line had no definition, and was not asked: a failed ask has its line.
    """
    asked = {(line.label, line.module) for line in lines}
    contexts = [
        ClassContext(
            label=about.name,
            # the walk asks only whether there is one
            definition="recorded" if (about.name, about.module) in asked else None,
            slots=(),
            parents=about.parents,
            module=about.module,
        )
        for about in classes
    ]
    return run(contexts, frameworks, _Replayed(lines)).runs
