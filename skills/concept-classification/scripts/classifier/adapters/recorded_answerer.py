"""Answer from the record of a run, and record each new answer."""

import json
from collections.abc import Sequence
from dataclasses import asdict
from hashlib import sha256
from typing import Any

from classifier.adapters.run_record import RunRecord
from classifier.domain.results import AnswerLine, RecordedAnswer, RecordedTreeAnswer, TreeLine
from classifier.domain.settings import RunInfo
from classifier.domain.types import (
    Answer,
    Answerer,
    AnswererError,
    Ask,
    ClassContext,
    ClassifierError,
    TreeAnswer,
    TreeAnswerer,
    TreeAsk,
    TreeCall,
)


class NotRecordedError(ClassifierError):
    """The record holds no answer to an ask, and none is to be asked for."""


def call_key(info: RunInfo, call: TreeCall, context: ClassContext) -> str:
    """The key of a call in the record of a run: all that may change the answer.

    A change of the order here changes every key.
    """
    about = asdict(context)
    if not context.statements:  # the key of a class without a description has no part for it
        del about["statements"]
    parts = [
        info.prompt_version,
        call.model or info.answered_by,
        about,
        call.framework_id,
        call.framework_version,
        [ask.question_id for ask in call.asks],
        call.scale,
        call.run,
        info.settings.seed,
        call.look,
    ]
    return sha256(json.dumps(parts).encode()).hexdigest()


class _Recorded:
    """Asks the wrapped answerer only what the record does not answer."""

    def __init__(self, record: RunRecord, info: RunInfo) -> None:
        self._record = record
        self._info = info

    def _line(self, call: TreeCall, context: ClassContext) -> dict[str, Any]:
        """The fields of the line of a call, without its answers."""
        return {
            "key": call_key(self._info, call, context),
            "label": context.label,
            "module": context.module,
            "framework": call.framework_id,
            "framework_version": call.framework_version,
            "mode": self._info.settings.mode,
            "run": call.run,
            "look": call.look,
            "model": call.model or self._info.answered_by,
        }


class RecordedAnswerer(_Recorded):
    """The recorded answerer of the mode `walk`: one question per call."""

    def __init__(self, inner: Answerer, record: RunRecord, info: RunInfo) -> None:
        super().__init__(record, info)
        self._inner = inner
        self._known = {line.key: line.answers[0] for line in record.read_answers()}

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        line = self._line(_as_call(ask), context)
        given = self._known.get(line["key"])
        if given is None:
            given = self._ask(ask, context)
            self._record.append_answer(AnswerLine(**line, answers=(given,)))
            self._known[line["key"]] = given
        return given.answer()

    def _ask(self, ask: Ask, context: ClassContext) -> RecordedAnswer:
        """What came of a new ask, its failure too."""
        try:
            answer = self._inner.answer(ask, context)
        except AnswererError as error:
            return RecordedAnswer(ask.question_id, None, None, str(error))
        return RecordedAnswer(ask.question_id, answer.choice, answer.confidence, answer.reason)


class RecordedTreeAnswerer(_Recorded):
    """The recorded answerer of the modes `tree` and `question`."""

    def __init__(self, inner: TreeAnswerer, record: RunRecord, info: RunInfo) -> None:
        super().__init__(record, info)
        self._inner = inner
        self._known = {line.key: line.answers for line in record.read_tree_answers()}

    def answer_tree(self, call: TreeCall, context: ClassContext) -> tuple[TreeAnswer, ...]:
        line = self._line(call, context)
        known = self._known.get(line["key"])
        if known:
            return tuple(TreeAnswer(given.id, given.words, given.reason) for given in known)
        answers = self._inner.answer_tree(call, context)
        given = tuple(RecordedTreeAnswer(a.question_id, a.words, a.reason) for a in answers)
        self._record.append_answer(TreeLine(**line, answers=given))
        self._known[line["key"]] = given
        return answers


class RecordOnly:
    """Answers a walk from the lines of its record, and keeps the key of each one it takes."""

    def __init__(self, lines: Sequence[AnswerLine], info: RunInfo) -> None:
        self._info = info
        self._known = {line.key: line.answers[0] for line in lines}
        self.taken: set[str] = set()

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        key = call_key(self._info, _as_call(ask), context)
        if key not in self._known:
            raise NotRecordedError(f"'{context.label}': '{ask.question_id}' is not recorded")
        self.taken.add(key)
        return self._known[key].answer()


def _as_call(ask: Ask) -> TreeCall:
    """An ask of the walk as a call: one question, asked once and without a scale."""
    return TreeCall(
        asks=(TreeAsk(ask.question_id, ask.text, "", ask.options),),
        framework_id=ask.framework_id,
        framework_version=ask.framework_version,
        run=0,
        look=1,
        scale=(),
    )
