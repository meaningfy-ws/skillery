"""The result of one class under one framework, as a run records it."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Band = Literal["weak", "leaning", "firm"]
SecondLook = Literal["none", "done", "pending"]
ResultKey = tuple[str, str, str]  # class label, module, framework id

WEAK: Band = "weak"
FIRM: Band = "firm"


@dataclass(frozen=True)
class ResultLine:
    """One line of `results.jsonl`; the mode `walk` fills `best` and `tags` only."""

    label: str  # of the class
    module: str
    framework: str
    best: str | None  # a category id; None when the walk ended without one
    runner_up: str | None = None
    band: Band | None = None
    deciding: float | None = None  # the lead where the paths of the best two part
    weakest: float | None = None  # the lowest lead on the best path
    share: float | None = None  # the part of the runs whose own best category is this one
    assumption: str | None = None
    outside: str | None = None  # the label of a way out that scores above the best category
    scores: dict[str, float] = field(default_factory=dict)  # by leaf id
    missing: tuple[str, ...] = ()  # the ids of the questions without an answer
    second_look: SecondLook = "none"
    first: ResultLine | None = None  # the result that a second look replaced
    tags: dict[str, str | None] = field(default_factory=dict)  # tag id to value

    @property
    def key(self) -> ResultKey:
        return self.label, self.module, self.framework
