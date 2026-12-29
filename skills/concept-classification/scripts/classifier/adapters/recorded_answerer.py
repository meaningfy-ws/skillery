"""Answer from the record of a run, and record each new answer."""

import json
from collections.abc import Callable
from dataclasses import asdict
from hashlib import sha256
from typing import Any, TypeVar

from classifier.adapters.run_record import RunRecord
from classifier.domain.results import AnswerLine, RecordedAnswer, RecordedTreeAnswer, TreeLine
from classifier.domain.settings import RunInfo
from classifier.domain.types import (
    Answer,
    Answerer,
    Ask,
    BudgetExhaustedError,
    ClassContext,
    TreeAnswer,
    TreeAnswerer,
    TreeAsk,
    TreeCall,
)

Reply = TypeVar("Reply")


class _Recorded:
    """Asks the wrapped answerer only what the record does not answer; `calls` counts the calls."""

    def __init__(self, record: RunRecord, info: RunInfo) -> None:
        self.calls = 0
        self._record = record
        self._info = info

    def _counted(self, ask: Callable[[], Reply]) -> Reply:
        self.calls += 1
        try:
            return ask()
        except BudgetExhaustedError:  # refused at the cap, so no call was made
            self.calls -= 1
            raise

    def _line(self, call: TreeCall, context: ClassContext) -> dict[str, Any]:
        """The fields of the line of a call, without its answers."""
        return {
            "key": self._key(call, context),
            "label": context.label,
            "module": context.module,
            "framework": call.framework_id,
            "framework_version": call.framework_version,
            "mode": self._info.settings.mode,
            "run": call.run,
            "look": call.look,
            "model": self._info.answered_by,
        }

    def _key(self, call: TreeCall, context: ClassContext) -> str:
        """Everything that may change the answer; a change of the order here changes every key."""
        parts = [
            self._info.prompt_version,
            self._info.answered_by,
            asdict(context),
            call.framework_id,
            call.framework_version,
            [ask.question_id for ask in call.asks],
            call.scale,
            call.run,
            self._info.settings.seed,
            call.look,
        ]
        return sha256(json.dumps(parts).encode()).hexdigest()


class RecordedAnswerer(_Recorded):
    """The recorded answerer of the mode `walk`: one question per call."""

    def __init__(self, inner: Answerer, record: RunRecord, info: RunInfo) -> None:
        super().__init__(record, info)
        self._inner = inner
        self._known = {line.key: line.answers[0] for line in record.read_answers()}

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        line = self._line(_as_call(ask), context)
        known = self._known.get(line["key"])
        if known:
            return Answer(known.choice, known.confidence, known.reason)
        answer = self._counted(lambda: self._inner.answer(ask, context))
        given = RecordedAnswer(ask.question_id, answer.choice, answer.confidence, answer.reason)
        self._record.append_answer(AnswerLine(**line, answers=(given,)))
        self._known[line["key"]] = given
        return answer


class RecordedTreeAnswerer(_Recorded):
    """The recorded answerer of the mode `tree`: one call per tree, class and run."""

    def __init__(self, inner: TreeAnswerer, record: RunRecord, info: RunInfo) -> None:
        super().__init__(record, info)
        self._inner = inner
        self._known = {line.key: line.answers for line in record.read_tree_answers()}

    def answer_tree(self, call: TreeCall, context: ClassContext) -> tuple[TreeAnswer, ...]:
        line = self._line(call, context)
        known = self._known.get(line["key"])
        if known:
            return tuple(TreeAnswer(given.id, given.words, given.reason) for given in known)
        answers = self._counted(lambda: self._inner.answer_tree(call, context))
        given = tuple(RecordedTreeAnswer(a.question_id, a.words, a.reason) for a in answers)
        self._record.append_answer(TreeLine(**line, answers=given))
        self._known[line["key"]] = given
        return answers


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
