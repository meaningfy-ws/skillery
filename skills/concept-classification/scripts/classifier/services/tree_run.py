"""The modes `tree` and `question`: ask every question of a framework, whatever the answers.

The results are worked out from the recorded answers alone.
"""

from collections import defaultdict
from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import replace
from functools import partial
from itertools import product
from random import Random
from typing import Any, get_args

from classifier.domain.bands import BandResult, judge, rests_on_no_answer
from classifier.domain.framework import Framework, tag_tree
from classifier.domain.results import (
    Band,
    RecordedTreeAnswer,
    ResultLine,
    TagLine,
    TreeLine,
)
from classifier.domain.scoring import TreeScores, compared, score_tree
from classifier.domain.settings import TREE, ClassInfo, TreeSettings
from classifier.domain.types import (
    ClassContext,
    ClassifierError,
    Look,
    TreeAnswerer,
    TreeAsk,
    TreeCall,
)
from classifier.services.calls import Pool
from classifier.services.gold import Choices

Answers = Mapping[str, RecordedTreeAnswer]  # of one run, by question or tag id


class RecordedCallError(ClassifierError):
    """A recorded call is missing, doubled or cannot be scored; the message names it."""


def ask_trees(
    contexts: Sequence[ClassContext],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
    answerer: TreeAnswerer,
    pool: Pool,
) -> None:
    """The first look, at every class under every framework."""
    ask_pairs(product(contexts, frameworks), settings, answerer, pool, look=1)


def ask_pairs(
    pairs: Iterable[tuple[ClassContext, Framework]],
    settings: TreeSettings,
    answerer: TreeAnswerer,
    pool: Pool,
    look: Look,
) -> None:
    """Make the calls that are due; the pool raises what ends them early."""
    pool.run(
        partial(answerer.answer_tree, call, context)
        for call, context in due_calls(pairs, settings, look)
    )


def due_calls(
    pairs: Iterable[tuple[ClassContext, Framework]], settings: TreeSettings, look: Look
) -> Iterator[tuple[TreeCall, ClassContext]]:
    """The calls that one look at the pairs is due, whether they are recorded or not."""
    for context, framework in pairs:
        for call in _calls(framework, settings, look):
            yield call, context


def is_whole(lines: Sequence[TreeLine], framework: Framework, settings: TreeSettings) -> bool:
    """Whether every call that a second look at a class is due has one of its `lines`."""
    given = {(line.run, answer.id) for line in lines for answer in line.answers}
    return all(
        any((call.run, ask.question_id) in given for ask in call.asks)
        for call in _calls(framework, settings, look=2)
    )


def tree_results(
    lines: Sequence[TreeLine],
    classes: Sequence[ClassInfo],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
    look: Look = 1,
) -> list[ResultLine]:
    """One result per class and framework, from the lines of one look."""
    return [
        _result(about, framework, runs, settings)
        for about, framework, runs in _recorded(lines, classes, frameworks, settings, look)
    ]


def tree_choices(
    lines: Sequence[TreeLine],
    classes: Sequence[ClassInfo],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
    look: Look = 1,
) -> Choices:
    """Per question, the option of the highest averaged value, and per tag its value.

    None when every run of the look misses the answer.
    """
    return {
        (about.name, about.module, framework.id): {
            name: choice
            for tree in _trees(framework)
            for name, choice in _choices(_scored(tree, runs, settings)).items()
        }
        for about, framework, runs in _recorded(lines, classes, frameworks, settings, look)
    }


def _recorded(
    lines: Sequence[TreeLine],
    classes: Sequence[ClassInfo],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
    look: Look,
) -> Iterator[tuple[ClassInfo, Framework, list[Answers]]]:
    """The checked answers of a look, by run, of each class and framework."""
    recorded: dict[tuple[str, str, str, int], list[TreeLine]] = defaultdict(list)
    for line in lines:
        if line.look == look:
            recorded[line.label, line.module, line.framework, line.run].append(line)
    for about in classes:
        for framework in frameworks:
            runs = []
            for run in range(settings.runs):
                found = recorded[about.name, about.module, framework.id, run]
                problem = _problem(found, framework, settings)
                if problem:
                    raise RecordedCallError(
                        f"class '{about.name}' of '{about.module}': framework '{framework.id}': "
                        f"run {run} {problem}"
                    )
                runs.append({answer.id: answer for line in found for answer in line.answers})
            yield about, framework, runs


def _problem(lines: Sequence[TreeLine], framework: Framework, settings: TreeSettings) -> str | None:
    """Why the calls of one run cannot be scored, or None."""
    if settings.mode == TREE and len(lines) != 1:
        return f"has {len(lines)} recorded calls, needs exactly one"
    given = defaultdict(list)
    for line in lines:
        for answer in line.answers:
            given[answer.id].append(answer.words)
    problems = (
        _ask_problem(ask, given[ask.question_id], settings.scale_values) for ask in _asks(framework)
    )
    return next(filter(None, problems), None)


def _ask_problem(
    ask: TreeAsk, answers: Sequence[tuple[str | None, ...]], scale: Collection[str]
) -> str | None:
    """Why the answers to one ask cannot be scored, or None."""
    named = f"{'tag' if ask.is_tag else 'question'} '{ask.question_id}'"
    if not answers:
        return f"lacks {named}"
    if len(answers) > 1:
        return f"has {len(answers)} answers to {named}, needs exactly one"
    [words] = answers
    due = 1 if ask.one_word else len(ask.options)
    if len(words) != due:
        return f"has {len(words)} words for {named}, needs {due}"
    for word in words:
        if word is not None and word not in scale:
            return f"has '{word}' for {named}, which is not on the scale"
    return None


def _scored(framework: Framework, runs: Sequence[Answers], settings: TreeSettings) -> TreeScores:
    words = [{name: answer.words for name, answer in answers.items()} for answers in runs]
    return score_tree(framework, words, settings.scale_values)


def _trees(framework: Framework) -> list[Framework]:
    """What is scored on its own: the tree of questions, if there is one, and each tag."""
    own = [framework] if framework.questions else []
    return [*own, *(tag_tree(framework, tag) for tag in framework.tags)]


def _choices(scored: TreeScores) -> dict[str, str | None]:
    return {
        question: None
        if all(question in missing for missing in scored.run_missing)
        # `max` keeps the first in the file when level
        else max(values, key=lambda option: compared(values[option]))
        for question, values in scored.values.items()
    }


def _calls(framework: Framework, settings: TreeSettings, look: Look) -> Iterator[TreeCall]:
    """One call per run with all the asks, or in the mode `question` one for each ask."""
    for run in range(settings.runs):
        asks = _asks(framework)
        Random(settings.seed + run).shuffle(asks)
        size = len(asks) if settings.mode == TREE else 1
        for start in range(0, len(asks), size):
            yield TreeCall(
                asks=tuple(asks[start : start + size]),
                framework_id=framework.id,
                framework_version=framework.version,
                run=run,
                look=look,
                scale=tuple(settings.scale_values),
                model=None if look == 1 else settings.second_look_model,
            )


def _asks(framework: Framework) -> list[TreeAsk]:
    """Every question, then every tag, in the order of the file."""
    premises = _premises(framework)
    questions = [
        TreeAsk(
            question_id=question.id,
            text=question.text,
            premise=premises[question.id],
            options=tuple(option.label for option in question.options),
        )
        for question in framework.questions
    ]
    tags = [TreeAsk(tag.id, tag.text, "", tuple(tag.values), is_tag=True) for tag in framework.tags]
    return [*questions, *tags]


def _premises(framework: Framework) -> dict[str, str]:
    """By question id: the answers that lead to the question, one per line from the first on."""
    by_id = {question.id: question for question in framework.questions}
    waiting = framework.questions[:1]
    premises = {first.id: "" for first in waiting}
    while waiting:
        question = waiting.pop()
        for option in question.options:
            if option.next:
                step = f"Suppose: {question.text} -> {option.label}"
                premises[option.next] = "\n".join(filter(None, [premises[question.id], step]))
                waiting.append(by_id[option.next])
    return premises


def _result(
    about: ClassInfo, framework: Framework, runs: Sequence[Answers], settings: TreeSettings
) -> ResultLine:
    tags = {}
    for tag in framework.tags:
        tree = tag_tree(framework, tag)
        scored = _scored(tree, runs, settings)
        figures = _figures(tree, scored, _judged(tree, scored, runs, settings))
        tags[tag.id] = TagLine(**figures, missing=bool(scored.missing))
    line = ResultLine(about.name, about.module, framework.id, best=None, tags=tags)
    if framework.questions:
        scored = _scored(framework, runs, settings)
        judged = _judged(framework, scored, runs, settings)
        line = replace(
            line,
            **_figures(framework, scored, judged),
            outside=scored.outside,
            weakest_step=judged.weakest_step,
            missing=scored.missing,
        )
    bands = [part.band for part in (line, *tags.values()) if part.band]
    return replace(line, band=min(bands, key=get_args(Band).index, default=None))


def _judged(
    tree: Framework, scored: TreeScores, runs: Sequence[Answers], settings: TreeSettings
) -> BandResult:
    reasons = [{name: answer.reason for name, answer in answers.items()} for answers in runs]
    return judge(tree, scored, reasons, settings.band_limits)


def _figures(tree: Framework, scored: TreeScores, judged: BandResult) -> dict[str, Any]:
    """The fields that the result of a tree and that of a tag share."""
    return {
        "best": scored.best,
        "runner_up": scored.runner_up,
        "band": judged.band,
        "deciding": judged.deciding,
        "weakest": judged.weakest,
        "share": judged.share,
        "assumption": judged.assumption,
        "failed": rests_on_no_answer(tree, scored),
        "scores": scored.scores,
    }
