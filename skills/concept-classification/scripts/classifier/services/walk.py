"""Walk a framework from its first question to an outcome, one answer at a time."""

from classifier.domain.framework import Framework, Option
from classifier.domain.types import (
    CANNOT_TELL,
    Answerer,
    AnswererError,
    Ask,
    ClassContext,
    Step,
    WalkResult,
)


def walk(framework: Framework, context: ClassContext, answerer: Answerer) -> WalkResult:
    if not (context.definition or "").strip():  # nothing to classify, nothing to ask
        return WalkResult("no-definition", None, ())
    questions = {question.id: question for question in framework.questions}
    question = framework.questions[0]
    trail: list[Step] = []
    while True:
        ask = Ask(question.id, question.text, tuple(option.label for option in question.options))
        try:
            answer = answerer.answer(ask, context)
        except AnswererError:  # this class errs, the run goes on
            return WalkResult("error", None, tuple(trail))
        trail.append(
            Step(
                question_id=question.id,
                question=question.text,
                choice=answer.choice,
                confidence=answer.confidence,
                reason=answer.reason,
                concept=question.concept,
            )
        )
        if answer.choice == CANNOT_TELL:
            return WalkResult("uncertain", None, tuple(trail), question.concept)
        option = next((o for o in question.options if o.label == answer.choice), None)
        if option is None:  # an answer outside the options
            return WalkResult("error", None, tuple(trail))
        if option.next is None:
            return _end(option, question.concept, tuple(trail))
        question = questions[option.next]


def _end(option: Option, concept: str, trail: tuple[Step, ...]) -> WalkResult:
    """The outcome at an option that leads to a leaf or to a way out."""
    if option.exit:
        return WalkResult("unclassified", None, trail, concept)
    outcome = "uncertain" if any(step.doubtful for step in trail) else "classified"
    return WalkResult(outcome, option.category, trail)
