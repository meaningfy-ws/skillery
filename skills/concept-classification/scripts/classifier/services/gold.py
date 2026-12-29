"""The gold set of a project, and the scores of a run against it."""

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from statistics import fmean
from typing import Annotated, Literal

from pydantic import Field, model_validator

from classifier.domain.framework import Framework, Node, Text
from classifier.domain.results import FIRM, WEAK, ResultKey, ResultLine
from classifier.domain.types import ClassifierError

# Per result, the option each answered question points to; None for a "cannot tell".
Choices = Mapping[ResultKey, Mapping[str, str | None]]


class GoldError(ClassifierError):
    """An entry of the gold set does not fit the run; the message names the entry."""


class GoldEntry(Node):
    """A person's label for one class under one framework."""

    label: Text = Field(alias="class")
    framework: Text
    categories: Annotated[list[Text], Field(min_length=1, max_length=2)] | None = None
    none_fits: Literal[True] | None = None

    @model_validator(mode="after")
    def _one_verdict(self) -> "GoldEntry":
        if (self.categories is None) == (self.none_fits is None):
            raise ValueError("needs either `categories` or `none_fits: true`")
        return self


class GoldSet(Node):
    model: Text
    model_version: Text
    labelled_by: Text
    labelled_on: date
    checked_by: Text
    entries: list[GoldEntry]


@dataclass(frozen=True)
class Ratio:
    """A share, kept as its part and its whole."""

    part: int
    whole: int

    @property
    def percent(self) -> float | None:
        return 100 * self.part / self.whole if self.whole else None


@dataclass(frozen=True)
class QuestionScore:
    """Of the entries whose gold path passes a question and whose run answered it, those right."""

    framework: str
    question: str
    right: Ratio


@dataclass(frozen=True)
class GoldScores:
    """The figures that need a gold set; `none_fits` entries count in `none_fits` only."""

    best_right: Ratio
    best_or_runner_up_right: Ratio
    questions: tuple[QuestionScore, ...]  # every question on a gold path
    wrong_marked_weak: Ratio
    firm_right: Ratio
    none_fits: Ratio  # the part: left without a category, or marked weak
    not_scored: dict[str, int]  # entries by framework id, of frameworks the run did not use


@dataclass(frozen=True)
class Scores:
    no_category: Ratio
    weak: Ratio
    mean_share: float | None  # None in the mode `walk`
    calls: int
    gold: GoldScores | None


def score(
    lines: Sequence[ResultLine],
    choices: Choices,
    frameworks: Sequence[Framework],
    gold: GoldSet | None,
    calls: int,
) -> Scores:
    """Score a run; without a gold set, only the figures that need none."""
    shares = [line.share for line in lines if line.share is not None]
    return Scores(
        no_category=_ratio(line.best is None for line in lines),
        weak=_ratio(line.band == WEAK for line in lines),
        mean_share=fmean(shares) if shares else None,
        calls=calls,
        gold=_score_gold(lines, choices, frameworks, gold) if gold else None,
    )


def entry_name(number: int, label: object, framework: object) -> str:
    """How an error names an entry: `number` is its position in the file, from 1."""
    return f"entry {number} (class '{label}', framework '{framework}')"


def _score_gold(
    lines: Sequence[ResultLine],
    choices: Choices,
    frameworks: Sequence[Framework],
    gold: GoldSet,
) -> GoldScores:
    _check(gold.entries, lines, frameworks)
    line_of = {(line.label, line.framework): line for line in lines}
    used = {framework.id for framework in frameworks}
    scored = [
        (entry, line_of[entry.label, entry.framework])
        for entry in gold.entries
        if entry.framework in used
    ]
    judged = [(entry.categories, line) for entry, line in scored if entry.categories]
    return GoldScores(
        best_right=_ratio(line.best in categories for categories, line in judged),
        best_or_runner_up_right=_ratio(
            line.best in categories or line.runner_up in categories for categories, line in judged
        ),
        questions=_score_questions(judged, choices, frameworks),
        wrong_marked_weak=_ratio(
            line.band == WEAK for categories, line in judged if line.best not in categories
        ),
        firm_right=_ratio(
            line.best in categories for categories, line in judged if line.band == FIRM
        ),
        none_fits=_ratio(
            line.best is None or line.band == WEAK for entry, line in scored if entry.none_fits
        ),
        not_scored=dict(
            Counter(entry.framework for entry in gold.entries if entry.framework not in used)
        ),
    )


def _ratio(hits: Iterable[bool]) -> Ratio:
    counted = list(hits)
    return Ratio(sum(counted), len(counted))


def _check(
    entries: Sequence[GoldEntry], lines: Sequence[ResultLine], frameworks: Sequence[Framework]
) -> None:
    """Refuse the first entry that would lower a score unseen."""
    known = {
        framework.id: {category.id for category in framework.categories} for framework in frameworks
    }
    seen: dict[tuple[str, str], int] = {}
    for number, entry in enumerate(entries, start=1):
        earlier = seen.setdefault((entry.label, entry.framework), number)
        problem = _class_problem(entry.label, lines) or _category_problem(entry, known)
        if earlier != number:
            problem = f"given twice, first as entry {earlier}"
        if problem:
            raise GoldError(f"{entry_name(number, entry.label, entry.framework)}: {problem}")


def _class_problem(label: str, lines: Sequence[ResultLine]) -> str | None:
    modules = sorted({line.module for line in lines if line.label == label})
    if not modules:
        return "the run has no such class; the gold file must fit the run's classes"
    if len(modules) > 1:
        return f"several modules define the class: {', '.join(modules)}"
    return None


def _category_problem(entry: GoldEntry, known: Mapping[str, set[str]]) -> str | None:
    if entry.framework not in known:
        return None
    unknown = [name for name in entry.categories or () if name not in known[entry.framework]]
    return f"the framework has no category '{', '.join(unknown)}'" if unknown else None


def _score_questions(
    judged: Sequence[tuple[list[str], ResultLine]],
    choices: Choices,
    frameworks: Sequence[Framework],
) -> tuple[QuestionScore, ...]:
    """In the order of the framework files."""
    hits: dict[tuple[str, str], list[bool]] = {}
    by_id = {framework.id: framework for framework in frameworks}
    for categories, line in judged:
        chosen = choices.get(line.key, {})
        for question, option in _path(by_id[line.framework], categories[0]):
            on_path = hits.setdefault((line.framework, question), [])
            if question in chosen:
                on_path.append(chosen[question] == option)
    return tuple(
        QuestionScore(framework.id, question.id, _ratio(hits[framework.id, question.id]))
        for framework in frameworks
        for question in framework.questions
        if (framework.id, question.id) in hits
    )


def _path(framework: Framework, category: str) -> list[tuple[str, str]]:
    """The questions that lead to a category, each with its option, from the leaf upwards."""
    steps = [
        ((question.id, option.label), option)
        for question in framework.questions
        for option in question.options
    ]
    step_to = {option.next: step for step, option in steps if option.next}
    step = next((step for step, option in steps if option.category == category), None)
    path = []
    while step:
        path.append(step)
        step = step_to.get(step[0])
    return path
