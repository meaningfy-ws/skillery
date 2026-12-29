"""Run a selection of classes through the frameworks."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from classifier.domain.framework import Framework
from classifier.domain.results import ResultLine, TagLine
from classifier.domain.types import (
    ERROR,
    NO_TREE,
    Answer,
    Answerer,
    Ask,
    BudgetExhaustedError,
    ClassContext,
    ClassifierError,
    ClassRun,
    FrameworkEntry,
    TreeAnswer,
    TreeAnswerer,
    TreeCall,
    UnknownClassError,
    WalkResult,
)
from classifier.services.tags import answer_tag_set
from classifier.services.walk import walk

ERROR_LIMIT = 5  # classes in error in a row that mean the answerer is down

StopReason = Literal["budget", "api-down"]


class RepeatedClassError(ClassifierError):
    """Two selected classes have the same name and module; raised before any call."""


class _Budget:
    """The calls left under the cap."""

    def __init__(self, max_calls: int) -> None:
        self._left = max_calls

    def spend(self) -> None:
        if self._left <= 0:
            raise BudgetExhaustedError("the cap on calls is reached")
        self._left -= 1


class BudgetedAnswerer:
    """Counts the calls that reach the wrapped answerer, and stops at the cap."""

    def __init__(self, inner: Answerer, max_calls: int) -> None:
        self._inner = inner
        self._budget = _Budget(max_calls)

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        self._budget.spend()
        return self._inner.answer(ask, context)


class BudgetedTreeAnswerer:
    """The same for the mode `tree`, where one call asks a whole tree."""

    def __init__(self, inner: TreeAnswerer, max_calls: int) -> None:
        self._inner = inner
        self._budget = _Budget(max_calls)

    def answer_tree(self, call: TreeCall, context: ClassContext) -> tuple[TreeAnswer, ...]:
        self._budget.spend()
        return self._inner.answer_tree(call, context)


@dataclass(frozen=True)
class RunOutcome:
    runs: tuple[ClassRun, ...]
    stop_reason: StopReason | None = None


def run(
    contexts: Sequence[ClassContext], frameworks: Sequence[Framework], answerer: Answerer
) -> RunOutcome:
    """Classify each class; a fatal failure other than the cap propagates."""
    runs: list[ClassRun] = []
    errors_in_a_row = 0
    for context in contexts:
        try:
            done = _run_class(context, frameworks, answerer)
        except BudgetExhaustedError:  # the class half done is dropped
            return RunOutcome(tuple(runs), "budget")
        runs.append(done)
        errors_in_a_row = errors_in_a_row + 1 if all(map(_errored, done.entries)) else 0
        if errors_in_a_row >= ERROR_LIMIT:
            return RunOutcome(tuple(runs), "api-down")
    return RunOutcome(tuple(runs))


def result_lines(runs: Sequence[ClassRun]) -> list[ResultLine]:
    """One result per class and framework: the leaf the walk reached, if any, and the tags."""
    return [
        ResultLine(
            label=done.label,
            module=done.module,
            framework=entry.framework_id,
            best=entry.result.category,
            tags={
                tag.tag_id: TagLine(tag.value) for tag_set in entry.tag_sets for tag in tag_set.tags
            },
        )
        for done in runs
        for entry in done.entries
    ]


def select(contexts: Sequence[ClassContext], classes: Sequence[str]) -> list[ClassContext]:
    """The named classes, in every module that has them; all if none is named."""
    known = {context.label for context in contexts}
    unknown = [name for name in classes if name not in known]
    if unknown:
        raise UnknownClassError(f"not defined in the model: {', '.join(unknown)}")
    chosen = [context for context in contexts if not classes or context.label in classes]
    seen = set()
    for context in chosen:  # class and module name a result
        if (context.label, context.module) in seen:
            raise RepeatedClassError(
                f"class '{context.label}': several files named '{context.module}' define it; "
                "rename a file, or give one of them"
            )
        seen.add((context.label, context.module))
    return chosen


def _run_class(
    context: ClassContext, frameworks: Sequence[Framework], answerer: Answerer
) -> ClassRun:
    entries = tuple(_run_framework(context, framework, answerer) for framework in frameworks)
    return ClassRun(context.label, context.module, entries)


def _run_framework(
    context: ClassContext, framework: Framework, answerer: Answerer
) -> FrameworkEntry:
    has_tree = bool(framework.questions)
    return FrameworkEntry(
        framework_id=framework.id,
        version=framework.version,
        result=walk(framework, context, answerer) if has_tree else WalkResult(NO_TREE, None, ()),
        tag_sets=tuple(
            answer_tag_set(framework, tags, context, answerer) for tags in framework.tag_sets
        ),
    )


def _errored(entry: FrameworkEntry) -> bool:
    """The walk erred or, in a framework of tags only, every tag did."""
    if entry.result.outcome != NO_TREE:
        return entry.result.outcome == ERROR
    tags = [tag for tag_set in entry.tag_sets for tag in tag_set.tags]
    return bool(tags) and all(tag.state == ERROR for tag in tags)
