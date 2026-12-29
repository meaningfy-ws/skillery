"""The mode `tree`: ask whole trees, and work out the results from the recorded answers alone."""

from collections import defaultdict
from collections.abc import Iterator, Sequence
from random import Random

from classifier.domain.bands import judge
from classifier.domain.framework import Framework
from classifier.domain.results import ResultLine, TreeLine
from classifier.domain.scoring import COMPARED_DECIMALS, TreeScores, score_tree
from classifier.domain.settings import ClassInfo, TreeSettings
from classifier.domain.types import (
    ClassContext,
    ClassifierError,
    TreeAnswerer,
    TreeAsk,
    TreeCall,
    takes_one_word,
)
from classifier.services.gold import Choices


class RecordedCallError(ClassifierError):
    """A recorded call is missing, doubled or cannot be scored; the message names it."""


def ask_trees(
    contexts: Sequence[ClassContext],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
    answerer: TreeAnswerer,
) -> None:
    """Make one call per class, framework and run; every failure propagates."""
    calls = [
        _call(framework, settings, run) for framework in frameworks for run in range(settings.runs)
    ]
    for context in contexts:
        for call in calls:
            answerer.answer_tree(call, context)


def tree_results(
    lines: Sequence[TreeLine],
    classes: Sequence[ClassInfo],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
) -> list[ResultLine]:
    """One result per class and framework, from the lines of the first look."""
    return [
        _result(about, framework, runs, settings)
        for about, framework, runs in _recorded(lines, classes, frameworks, settings)
    ]


def tree_choices(
    lines: Sequence[TreeLine],
    classes: Sequence[ClassInfo],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
) -> Choices:
    """Per question, the option of the highest averaged value; None when every run misses it."""
    return {
        (about.name, about.module, framework.id): _choices(_scored(framework, runs, settings))
        for about, framework, runs in _recorded(lines, classes, frameworks, settings)
    }


def _recorded(
    lines: Sequence[TreeLine],
    classes: Sequence[ClassInfo],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
) -> Iterator[tuple[ClassInfo, Framework, list[TreeLine]]]:
    """The checked calls of the first look, one per run, of each class and framework."""
    recorded: dict[tuple[str, str, str, int], list[TreeLine]] = defaultdict(list)
    for line in lines:
        if line.look == 1:
            recorded[line.label, line.module, line.framework, line.run].append(line)
    for about in classes:
        for framework in frameworks:
            runs = []
            for run in range(settings.runs):
                found = recorded[about.name, about.module, framework.id, run]
                problem = (
                    _problem(found[0], framework, settings)
                    if len(found) == 1
                    else f"has {len(found)} recorded calls, needs exactly one"
                )
                if problem:
                    raise RecordedCallError(
                        f"class '{about.name}' of '{about.module}': framework '{framework.id}': "
                        f"run {run} {problem}"
                    )
                runs.append(found[0])
            yield about, framework, runs


def _problem(line: TreeLine, framework: Framework, settings: TreeSettings) -> str | None:
    """The first answer of a call that cannot be scored, or None."""
    words = {answer.id: answer.words for answer in line.answers}
    for question in framework.questions:
        if question.id not in words:
            return f"lacks question '{question.id}'"
        given = words[question.id]
        due = 1 if takes_one_word([o.label for o in question.options]) else len(question.options)
        if len(given) != due:
            return f"has {len(given)} words for question '{question.id}', needs {due}"
        for word in given:
            if word is not None and word not in settings.scale_values:
                return f"has '{word}' for question '{question.id}', which is not on the scale"
    return None


def _scored(framework: Framework, runs: Sequence[TreeLine], settings: TreeSettings) -> TreeScores:
    words = [{answer.id: answer.words for answer in line.answers} for line in runs]
    return score_tree(framework, words, settings.scale_values)


def _choices(scored: TreeScores) -> dict[str, str | None]:
    return {
        question: None
        if all(question in missing for missing in scored.run_missing)
        # `max` keeps the first in the file when level
        else max(values, key=lambda option: round(values[option], COMPARED_DECIMALS))
        for question, values in scored.values.items()
    }


def _call(framework: Framework, settings: TreeSettings, run: int) -> TreeCall:
    premises = _premises(framework)
    asks = [
        TreeAsk(
            question_id=question.id,
            text=question.text,
            premise=premises[question.id],
            options=tuple(option.label for option in question.options),
        )
        for question in framework.questions
    ]
    Random(settings.seed + run).shuffle(asks)
    return TreeCall(
        asks=tuple(asks),
        framework_id=framework.id,
        framework_version=framework.version,
        run=run,
        look=1,
        scale=tuple(settings.scale_values),
    )


def _premises(framework: Framework) -> dict[str, str]:
    """By question id: the answers that lead to the question, one per line from the first on."""
    by_id = {question.id: question for question in framework.questions}
    first = framework.questions[0]
    premises = {first.id: ""}
    waiting = [first]
    while waiting:
        question = waiting.pop()
        for option in question.options:
            if option.next:
                step = f"Suppose: {question.text} -> {option.label}"
                premises[option.next] = "\n".join(filter(None, [premises[question.id], step]))
                waiting.append(by_id[option.next])
    return premises


def _result(
    about: ClassInfo, framework: Framework, runs: Sequence[TreeLine], settings: TreeSettings
) -> ResultLine:
    reasons = [{answer.id: answer.reason for answer in line.answers} for line in runs]
    scored = _scored(framework, runs, settings)
    judged = judge(framework, scored, reasons, settings.band_limits)
    return ResultLine(
        label=about.name,
        module=about.module,
        framework=framework.id,
        best=scored.best,
        runner_up=scored.runner_up,
        band=judged.band,
        deciding=judged.deciding,
        weakest=judged.weakest,
        share=judged.share,
        assumption=judged.assumption,
        outside=scored.outside,
        scores=scored.scores,
        missing=scored.missing,
    )
