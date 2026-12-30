"""The second look: a stronger model is asked again what the first look left weak.

What it is due, and what it gives, follow from the recorded answers of both looks.
"""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import replace
from itertools import product

from classifier.domain.framework import Framework
from classifier.domain.results import DONE, FAILED, PENDING, WEAK, ResultLine, TreeLine
from classifier.domain.settings import ClassInfo, TreeSettings
from classifier.domain.types import ClassContext
from classifier.services.gold import Choices
from classifier.services.tree_run import is_whole, tree_choices, tree_results


def final_results(
    lines: Sequence[TreeLine],
    classes: Sequence[ClassInfo],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
) -> list[ResultLine]:
    """One result per class and framework: of the second look where a weak one has a whole one.

    A second look that brought no answer replaces nothing, and one whose own result rests on no
    answer replaces only a first result of that kind.
    """
    results = tree_results(lines, classes, frameworks, settings)
    if not settings.second_look:
        return results
    calls = defaultdict(list)
    for line in lines:
        if line.look != 1:
            calls[line.label, line.module, line.framework].append(line)

    def final(first: ResultLine, about: ClassInfo, framework: Framework) -> ResultLine:
        if first.band != WEAK:
            return first
        own = calls[first.key]
        if not is_whole(own, framework, settings):
            return replace(first, second_look=PENDING)
        [second] = tree_results(own, [about], [framework], settings, look=2)
        is_answered = any(_is_answered(line) for line in own)
        if not is_answered or (_is_failed(second) and not _is_failed(first)):
            return replace(first, second_look=FAILED)
        return replace(second, second_look=DONE, first=first)

    pairs = product(classes, frameworks)
    return [final(first, *pair) for first, pair in zip(results, pairs, strict=True)]


def _is_answered(line: TreeLine) -> bool:
    """Whether the call brought one answer that counts: one missing word makes it a missing one."""
    return any(None not in answer.words for answer in line.answers)


def _is_failed(result: ResultLine) -> bool:
    """Whether the best category, or the value of a tag, rests on no answer."""
    return any(part.failed for part in (result, *result.tags.values()))


def weak_pairs(
    lines: Sequence[TreeLine],
    contexts: Sequence[ClassContext],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
) -> list[tuple[ClassContext, Framework]]:
    """Each class with a framework that is due a second look, had or not, after the first one."""
    if not settings.second_look:
        return []
    first = tree_results(lines, list(map(ClassInfo.of, contexts)), frameworks, settings)
    pairs = zip(product(contexts, frameworks), first, strict=True)
    return [pair for pair, result in pairs if result.band == WEAK]


def final_choices(
    lines: Sequence[TreeLine],
    classes: Sequence[ClassInfo],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
) -> Choices:
    """The choices of `tree_choices`, each from the look that gave the final result."""
    choices = dict(tree_choices(lines, classes, frameworks, settings))
    results = final_results(lines, classes, frameworks, settings)
    for result, (about, framework) in zip(results, product(classes, frameworks), strict=True):
        if result.second_look == DONE:
            choices |= tree_choices(lines, [about], [framework], settings, look=2)
    return choices
