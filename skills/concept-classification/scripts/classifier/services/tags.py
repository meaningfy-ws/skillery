"""Answer a tag set for one class, each tag on its own."""

from classifier.domain.framework import Framework, Tag, TagSet
from classifier.domain.types import (
    ANSWERED,
    CANNOT_TELL,
    CLASSIFIED,
    DOUBTFUL_CONFIDENCES,
    ERROR,
    NO_DEFINITION,
    UNCERTAIN,
    Answerer,
    AnswererError,
    Ask,
    ClassContext,
    TagResult,
    TagSetResult,
    TagState,
)


def answer_tag_set(
    framework: Framework, tag_set: TagSet, context: ClassContext, answerer: Answerer
) -> TagSetResult:
    """The tag set is one of the framework's."""
    if not (context.definition or "").strip():  # nothing to classify, nothing to ask
        return TagSetResult(tag_set.id, NO_DEFINITION, ())
    tags = tuple(_answer_tag(framework, tag, context, answerer) for tag in tag_set.tags)
    return TagSetResult(tag_set.id, ANSWERED, tags)


def _answer_tag(
    framework: Framework, tag: Tag, context: ClassContext, answerer: Answerer
) -> TagResult:
    failed = TagResult(tag.id, ERROR, None, None, None, tag.text)
    ask = Ask(tag.id, tag.text, tuple(tag.values), framework.id, framework.version)
    try:
        answer = answerer.answer(ask, context)
    except AnswererError:  # this tag errs, the run goes on
        return failed
    if answer.choice == CANNOT_TELL:
        return TagResult(tag.id, UNCERTAIN, None, answer.reason, answer.confidence, tag.text)
    if answer.choice not in tag.values:
        return failed
    state: TagState = UNCERTAIN if answer.confidence in DOUBTFUL_CONFIDENCES else CLASSIFIED
    return TagResult(tag.id, state, answer.choice, answer.reason, answer.confidence, tag.text)
