"""How many calls a run will make; beside `calls.py`, as the count needs the calls that are due."""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from itertools import product
from math import prod

from classifier.domain.framework import Framework
from classifier.domain.settings import TreeSettings, WalkSettings
from classifier.domain.types import ClassContext
from classifier.services.tree_run import due_calls


@dataclass(frozen=True)
class CallCount:
    """The calls of a run, repeats left out."""

    classes: int  # that are asked
    per_class: int  # frameworks in the mode `tree`, questions and tags in the others
    runs: int
    descriptions: int = 0
    second_look: int = 0
    exact: bool = True  # else it is the most the run can make

    @property
    def first_look(self) -> int:
        return prod((self.classes, self.per_class, self.runs))

    @property
    def total(self) -> int:
        return self.descriptions + self.first_look + self.second_look


def count_run(
    settings: WalkSettings | TreeSettings,
    contexts: Sequence[ClassContext],
    frameworks: Sequence[Framework],
) -> CallCount:
    """The count before any call: a second look may be due at every result."""
    if isinstance(settings, WalkSettings):
        defined = sum(context.is_defined for context in contexts)
        return CallCount(defined, sum(map(_most_asks, frameworks)), settings.runs, exact=False)
    # as many are due of every class and in every run: those of one are counted
    one_run = settings.model_copy(update={"runs": 1})
    per_class = sum(1 for _ in due_calls(product(contexts[:1], frameworks), one_run, look=1))
    count = CallCount(len(contexts), per_class, settings.runs)
    if settings.describe:
        count = replace(count, descriptions=len(contexts))
    if settings.second_look:
        count = replace(count, second_look=count.first_look, exact=False)
    return count


def _most_asks(framework: Framework) -> int:
    """The questions on the longest path of the framework, and its tags."""
    by_id = {question.id: question for question in framework.questions}

    def longest(question_id: str) -> int:
        following = [option.next for option in by_id[question_id].options if option.next]
        return 1 + max(map(longest, following), default=0)

    path = longest(framework.questions[0].id) if framework.questions else 0
    return path + len(framework.tags)
