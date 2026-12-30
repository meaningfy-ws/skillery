"""The answers to each call, and the result of one class under one framework, as recorded."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Annotated, Literal

from pydantic import Field

from classifier.domain.framework import MistakeType
from classifier.domain.settings import Mode
from classifier.domain.types import Answer, AnswererError, Confidence, Statement

Band = Literal["weak", "leaning", "firm"]  # from the weakest on
SecondLook = Literal["none", "done", "pending", "failed"]
ResultKey = tuple[str, str, str]  # class label, module, framework id

WEAK: Band = "weak"
FIRM: Band = "firm"
NOT_AGAIN: SecondLook = "none"  # it was not weak, or there is no second look
DONE: SecondLook = "done"
PENDING: SecondLook = "pending"  # a call of it is not recorded
FAILED: SecondLook = "failed"  # its own result rests on no answer: the first one stands


@dataclass(frozen=True)
class RecordedAnswer:
    """The answer to one question or tag in the mode `walk`, or the failure of its ask."""

    id: str
    choice: str | None  # None, as the confidence, when the ask failed
    confidence: Confidence | None
    reason: str  # of a failed ask, the text of the error

    def answer(self) -> Answer:
        """The answer as it was given; the failure of an ask is raised again."""
        if self.choice is None or self.confidence is None:
            raise AnswererError(self.reason)
        return Answer(self.choice, self.confidence, self.reason)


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
    """One call that asks a whole tree, or one question of it; the answers are in the order asked."""

    answers: tuple[RecordedTreeAnswer, ...]


@dataclass(frozen=True)
class DescriptionLine:
    """One line of `descriptions.jsonl`: what a model said of a class, or that it failed to."""

    label: str  # of the class
    module: str
    model: str
    prompt_version: str
    statements: Annotated[tuple[Statement, ...], Field(min_length=1)] | None  # None: it failed
    error: str | None = None  # of a failure

    @property
    def key(self) -> tuple[str, str]:
        return self.label, self.module


@dataclass(frozen=True)
class TagLine:
    """The result of one tag, scored as a tree of one question.

    The mode `walk` fills `best` and `failed` only.
    """

    best: str | None  # a value of the tag; None when the walk gave none
    runner_up: str | None = None
    band: Band | None = None
    deciding: float | None = None
    weakest: float | None = None  # the same as `deciding`: a tag has one step
    share: float | None = None
    assumption: str | None = None
    scores: dict[str, float] = field(default_factory=dict)  # by value
    missing: bool = False  # whether at least one run gave no answer
    failed: bool = False  # whether the ask of the walk failed, or no run gave an answer


@dataclass(frozen=True)
class ResultLine:
    """One line of `results.jsonl`; the mode `walk` fills `best`, `tags` and `failed` only.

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
    weakest_step: str | None = None  # likewise, the step of `weakest` when it is below `deciding`
    scores: dict[str, float] = field(default_factory=dict)  # by leaf id
    missing: tuple[str, ...] = ()  # the ids of the questions without an answer
    second_look: SecondLook = "none"
    first: ResultLine | None = None  # the result that a second look replaced
    tags: dict[str, TagLine] = field(default_factory=dict)  # by tag id
    # Whether the walk ended on an ask that failed, or no run gave an answer on the path to `best`;
    # a tag has its own.
    failed: bool = False

    @property
    def key(self) -> ResultKey:
        return self.label, self.module, self.framework


@dataclass(frozen=True)
class Finding:
    """A constraint that the results of a class and of one of its parents break."""

    label: str  # of the class
    module: str
    parent: str  # the name of the parent class
    parent_module: str
    tag: str | None  # the id of the tag the constraint is over; None: over the categories
    best: str  # the category id of the class, or its value of the tag
    parent_best: str
    message: str  # of the constraint
    mistake_type: MistakeType | None
    in_doubt: bool  # whether a band behind it is weak


@dataclass(frozen=True)
class NotChecked:
    """A class and one of its parents that not every constraint could be checked on."""

    label: str  # of the class
    module: str
    parent: str  # the name of the parent class
    reason: str


@dataclass(frozen=True)
class ConstraintCheck:
    """The check of one framework's constraints, over every class and each of its direct parents."""

    framework: str
    checked: int  # the pairs of a class and a parent that were checked
    findings: tuple[Finding, ...]
    not_checked: tuple[NotChecked, ...]
