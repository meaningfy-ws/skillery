"""The answers to each call, and the result of one class under one framework, as recorded."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from classifier.domain.settings import Mode
from classifier.domain.types import Confidence

Band = Literal["weak", "leaning", "firm"]  # from the weakest on
SecondLook = Literal["none", "done", "pending"]
ResultKey = tuple[str, str, str]  # class label, module, framework id

WEAK: Band = "weak"
FIRM: Band = "firm"


@dataclass(frozen=True)
class RecordedAnswer:
    """The answer to one question or tag in the mode `walk`."""

    id: str
    choice: str
    confidence: Confidence
    reason: str


@dataclass(frozen=True)
class RecordedTreeAnswer:
    """The answer to one question of a call that asks a whole tree."""

    id: str
    words: tuple[str | None, ...]  # None for a missing word
    reason: str


@dataclass(frozen=True)
class CallLine:
    """What every line of `answers.jsonl` holds of its call."""

    key: str
    label: str  # of the class
    module: str
    framework: str
    framework_version: str
    mode: Mode
    run: int
    look: Literal[1, 2]  # 2: a second look
    model: str


@dataclass(frozen=True)
class AnswerLine(CallLine):
    """One call of the mode `walk`."""

    answers: tuple[RecordedAnswer, ...]


@dataclass(frozen=True)
class TreeLine(CallLine):
    """One call that asks a whole tree; the answers are in the order asked."""

    answers: tuple[RecordedTreeAnswer, ...]


@dataclass(frozen=True)
class TagLine:
    """The result of one tag, scored as a tree of one question; the mode `walk` fills `best` only."""

    best: str | None  # a value of the tag; None when the walk gave none
    runner_up: str | None = None
    band: Band | None = None
    deciding: float | None = None
    weakest: float | None = None  # the same as `deciding`: a tag has one step
    share: float | None = None
    assumption: str | None = None
    scores: dict[str, float] = field(default_factory=dict)  # by value
    missing: bool = False  # whether at least one run gave no answer


@dataclass(frozen=True)
class ResultLine:
    """One line of `results.jsonl`; the mode `walk` fills `best` and `tags` only.

    Without a tree of questions, the band and `tags` hold the result.
    """

    label: str  # of the class
    module: str
    framework: str
    best: str | None  # a category id; None when the walk ended without one
    runner_up: str | None = None
    band: Band | None = None  # the weakest of the tree's and of each tag's
    deciding: float | None = None  # the lead where the paths of the best two part
    weakest: float | None = None  # the lowest lead on the best path
    share: float | None = None  # the part of the runs whose own best category is this one
    assumption: str | None = None
    outside: str | None = None  # a way out above `best`: `<question id>: <option label>`
    scores: dict[str, float] = field(default_factory=dict)  # by leaf id
    missing: tuple[str, ...] = ()  # the ids of the questions without an answer
    second_look: SecondLook = "none"
    first: ResultLine | None = None  # the result that a second look replaced
    tags: dict[str, TagLine] = field(default_factory=dict)  # by tag id

    @property
    def key(self) -> ResultKey:
        return self.label, self.module, self.framework
