"""The scores of every leaf and way out of one tree, from the answers of the runs."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from statistics import fmean

from classifier.domain.framework import Framework, Question
from classifier.domain.types import takes_one_word

# Per question or tag answered in a run: one word for a question of `Yes` and `No`, else one per
# option; None is missing.
Answers = Mapping[str, tuple[str | None, ...]]
Values = Mapping[str, Mapping[str, float]]  # question id to option label to value

YES = "Yes"
NO = "No"
COMPARED_DECIMALS = 12
WAY_OUT_SEPARATOR = ": "


@dataclass(frozen=True)
class TreeScores:
    """The scores of one class under one tree, with the values they come from."""

    values: Values  # averaged over the runs
    scores: dict[str, float]  # by category id, then by way out as `<question id>: <option label>`
    best: str
    runner_up: str | None  # None when the tree has one leaf only
    outside: str | None  # the highest way out, when it scores above the best category
    missing: tuple[str, ...]  # the ids of the questions missing in at least one run
    run_values: tuple[Values, ...]
    run_missing: tuple[frozenset[str], ...]  # per run, the ids of the questions missing in it
    run_bests: tuple[str, ...]  # each run's best category, from its own values alone


def compared(score: float) -> float:
    """A score or a value as it is compared: floating-point noise must not choose a category."""
    return round(score, COMPARED_DECIMALS)


def way_out_name(question_id: str, label: str) -> str:
    return f"{question_id}{WAY_OUT_SEPARATOR}{label}"


def split_way_out(name: str) -> tuple[str, str]:
    """The question id and the option label that `way_out_name` joined."""
    question_id, _, label = name.partition(WAY_OUT_SEPARATOR)
    return question_id, label


def score_tree(
    framework: Framework, runs: Sequence[Answers], scale: Mapping[str, float]
) -> TreeScores:
    """Score every path of a tree with at least one leaf, over at least one run."""
    questions = framework.questions
    run_values = tuple(
        {question.id: _values(question, answers, scale) for question in questions}
        for answers in runs
    )
    values = {
        question.id: {
            option.label: fmean(run[question.id][option.label] for run in run_values)
            for option in question.options
        }
        for question in questions
    }
    run_missing = tuple(
        frozenset(question.id for question in questions if _is_missing(question, answers))
        for answers in runs
    )
    scores = _scores(framework, values)
    best, *others = _ranked_categories(framework, scores)
    return TreeScores(
        values=values,
        scores=scores,
        best=best,
        runner_up=others[0] if others else None,
        outside=_outside(framework, scores, best),
        missing=tuple(
            question.id
            for question in questions
            if any(question.id in missing for missing in run_missing)
        ),
        run_values=run_values,
        run_missing=run_missing,
        run_bests=tuple(
            _ranked_categories(framework, _scores(framework, run))[0] for run in run_values
        ),
    )


def _is_missing(question: Question, answers: Answers) -> bool:
    """One missing word makes the whole question missing."""
    return None in answers.get(question.id, (None,))


def _values(question: Question, answers: Answers, scale: Mapping[str, float]) -> dict[str, float]:
    """The value of each option in one run; they add up to 1."""
    labels = [option.label for option in question.options]
    if _is_missing(question, answers):
        return dict.fromkeys(labels, 1 / len(labels))
    given = [scale[word] for word in answers[question.id] if word is not None]
    if takes_one_word(labels) and len(given) == 1:  # a tag of Yes and No has a word for each
        [yes] = given
        return {YES: yes, NO: 1 - yes}
    total = sum(given)
    return {label: value / total for label, value in zip(labels, given, strict=True)}


def _scores(framework: Framework, values: Values) -> dict[str, float]:
    """The product of the option values on each path, categories first, in the file's order."""
    by_id = {question.id: question for question in framework.questions}
    reached: dict[str, float] = {}
    waiting = [(framework.questions[0], 1.0)]
    while waiting:
        question, so_far = waiting.pop()
        for option in question.options:
            score = so_far * values[question.id][option.label]
            if option.next:
                waiting.append((by_id[option.next], score))
            else:
                reached[option.category or way_out_name(question.id, option.label)] = score
    names = [*(category.id for category in framework.categories), *_ways_out(framework)]
    return {name: reached[name] for name in names if name in reached}


def _ways_out(framework: Framework) -> list[str]:
    return [
        way_out_name(question.id, option.label)
        for question in framework.questions
        for option in question.options
        if option.exit
    ]


def _ranked(names: Sequence[str], scores: Mapping[str, float]) -> list[str]:
    """The names with a score, highest first; equal scores keep the order given."""
    scored = [name for name in names if name in scores]
    return sorted(scored, key=lambda name: compared(scores[name]), reverse=True)


def _ranked_categories(framework: Framework, scores: Mapping[str, float]) -> list[str]:
    return _ranked([category.id for category in framework.categories], scores)


def _outside(framework: Framework, scores: Mapping[str, float], best: str) -> str | None:
    ranked = _ranked(_ways_out(framework), scores)
    if ranked and compared(scores[ranked[0]]) > compared(scores[best]):
        return ranked[0]
    return None
