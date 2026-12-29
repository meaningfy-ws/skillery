"""Answer from the record of a run, and record each new answer."""

import json
from dataclasses import asdict
from hashlib import sha256

from classifier.adapters.run_record import AnswerLine, RecordedAnswer, RunRecord
from classifier.domain.settings import RunInfo
from classifier.domain.types import Answer, Answerer, Ask, BudgetExhaustedError, ClassContext

# What a line of the walk has in its key: each question is asked once, and has no scale.
WALK_RUN = 0
WALK_LOOK = 1
WALK_SCALE: tuple[str, ...] = ()


class RecordedAnswerer:
    """Asks the wrapped answerer only what the record does not answer; `calls` counts the calls."""

    def __init__(self, inner: Answerer, record: RunRecord, info: RunInfo) -> None:
        self.calls = 0
        self._inner = inner
        self._record = record
        self._info = info
        self._known = {line.key: line.answers[0] for line in record.read_answers()}

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        key = self._key(ask, context)
        known = self._known.get(key)
        if known:
            return Answer(known.choice, known.confidence, known.reason)
        answer = self._ask(ask, context)
        given = RecordedAnswer(ask.question_id, answer.choice, answer.confidence, answer.reason)
        self._record.append_answer(
            AnswerLine(
                key=key,
                label=context.label,
                module=context.module,
                framework=ask.framework_id,
                framework_version=ask.framework_version,
                mode=self._info.settings.mode,
                run=WALK_RUN,
                look=WALK_LOOK,
                model=self._info.answered_by,
                answers=(given,),
            )
        )
        self._known[key] = given
        return answer

    def _ask(self, ask: Ask, context: ClassContext) -> Answer:
        self.calls += 1
        try:
            return self._inner.answer(ask, context)
        except BudgetExhaustedError:  # refused at the cap, so no call was made
            self.calls -= 1
            raise

    def _key(self, ask: Ask, context: ClassContext) -> str:
        """Everything that may change the answer; a change of the order here changes every key."""
        parts = [
            self._info.prompt_version,
            self._info.answered_by,
            asdict(context),
            ask.framework_id,
            ask.framework_version,
            [ask.question_id],
            WALK_SCALE,
            WALK_RUN,
            self._info.settings.seed,
            WALK_LOOK,
        ]
        return sha256(json.dumps(parts).encode()).hexdigest()
