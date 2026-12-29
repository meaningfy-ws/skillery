"""The mode `tree`: ask whole trees, and work out the results from the recorded answers alone."""

from collections import defaultdict
from collections.abc import Sequence
from random import Random

from classifier.domain.bands import judge
from classifier.domain.framework import Framework
from classifier.domain.results import ResultLine, TreeLine
from classifier.domain.scoring import score_tree
from classifier.domain.settings import ClassInfo, TreeSettings
from classifier.domain.types import (
    ClassContext,
    ClassifierError,
    TreeAnswerer,
    TreeAsk,
    TreeCall,
)


class IncompleteRecordError(ClassifierError):
    """The record does not hold exactly one call for a class, a framework and a run."""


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
    recorded: dict[tuple[str, str, str, int], list[TreeLine]] = defaultdict(list)
    for line in lines:
        if line.look == 1:
            recorded[line.label, line.module, line.framework, line.run].append(line)
    results = []
    for about in classes:
        for framework in frameworks:
            runs = []
            for run in range(settings.runs):
                found = recorded[about.name, about.module, framework.id, run]
                if len(found) != 1:
                    raise IncompleteRecordError(
                        f"class '{about.name}' of '{about.module}': framework '{framework.id}': "
                        f"run {run} has {len(found)} recorded calls, needs exactly one"
                    )
                runs.append(found[0])
            results.append(_result(about, framework, runs, settings))
    return results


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
    words = [{answer.id: answer.words for answer in line.answers} for line in runs]
    reasons = [{answer.id: answer.reason for answer in line.answers} for line in runs]
    scored = score_tree(framework, words, settings.scale_values)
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
