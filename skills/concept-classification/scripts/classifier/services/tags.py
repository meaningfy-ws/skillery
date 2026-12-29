"""Answer a tag set for one class, each tag on its own."""

from classifier.domain.framework import Tag, TagSet
from classifier.domain.types import (
    CANNOT_TELL,
    DOUBTFUL_CONFIDENCES,
    Answerer,
    AnswererError,
    Ask,
    ClassContext,
    TagResult,
    TagSetResult,
)


def answer_tag_set(tag_set: TagSet, context: ClassContext, answerer: Answerer) -> TagSetResult:
    if not (context.definition or "").strip():  # nothing to classify, nothing to ask
        return TagSetResult(tag_set.id, "no-definition", ())
    tags = tuple(_answer_tag(tag, context, answerer) for tag in tag_set.tags)
    return TagSetResult(tag_set.id, "answered", tags)


def _answer_tag(tag: Tag, context: ClassContext, answerer: Answerer) -> TagResult:
    failed = TagResult(tag.id, "error", None, None, None, tag.text)
    try:
        answer = answerer.answer(Ask(tag.id, tag.text, tuple(tag.values)), context)
    except AnswererError:  # this tag errs, the run goes on
        return failed
    if answer.choice == CANNOT_TELL:
        return TagResult(tag.id, "uncertain", None, answer.reason, answer.confidence, tag.text)
    if answer.choice not in tag.values:
        return failed
    state = "uncertain" if answer.confidence in DOUBTFUL_CONFIDENCES else "classified"
    return TagResult(tag.id, state, answer.choice, answer.reason, answer.confidence, tag.text)
