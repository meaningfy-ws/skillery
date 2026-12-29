"""How many calls a run will make, and the cap on those that one start of the command makes."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from math import prod
from threading import Lock
from typing import ParamSpec, TypeVar

from classifier.domain.framework import Framework
from classifier.domain.settings import TREE, Mode
from classifier.domain.types import BudgetExhaustedError, ClassContext

Given = ParamSpec("Given")
Result = TypeVar("Result")


@dataclass(frozen=True)
class CallCount:
    """The calls of a run, repeats left out; for the walk the most it can make."""

    classes: int  # that are asked
    per_class: int  # frameworks in the mode `tree`, questions and tags in the mode `walk`
    runs: int

    @property
    def total(self) -> int:
        return prod((self.classes, self.per_class, self.runs))


def count_calls(
    mode: Mode, contexts: Sequence[ClassContext], frameworks: Sequence[Framework], runs: int
) -> CallCount:
    if mode == TREE:
        return CallCount(len(contexts), len(frameworks), runs)
    defined = [context for context in contexts if (context.definition or "").strip()]
    return CallCount(len(defined), sum(map(_most_asks, frameworks)), runs)


def _most_asks(framework: Framework) -> int:
    """The questions on the longest path of the framework, and its tags."""
    by_id = {question.id: question for question in framework.questions}

    def longest(question_id: str) -> int:
        following = [option.next for option in by_id[question_id].options if option.next]
        return 1 + max(map(longest, following), default=0)

    path = longest(framework.questions[0].id) if framework.questions else 0
    return path + len(framework.tags)


class Budget:
    """The calls one start of the command may make; several threads may spend it at once."""

    def __init__(self, max_calls: int) -> None:
        self._max_calls = max_calls
        self._spent = 0
        self._lock = Lock()

    @property
    def spent(self) -> int:
        with self._lock:
            return self._spent

    def spend(self) -> None:
        with self._lock:
            if self._spent >= self._max_calls:
                raise BudgetExhaustedError("the cap on calls is reached")
            self._spent += 1

    def capped(self, start: Callable[Given, Result]) -> Callable[Given, Result]:
        """The function, each call of which is paid for first."""

        def paid(*args: Given.args, **kwargs: Given.kwargs) -> Result:
            self.spend()
            return start(*args, **kwargs)

        return paid
