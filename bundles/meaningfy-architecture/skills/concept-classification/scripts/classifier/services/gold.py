"""The gold set of a project, and the scores of a run against it."""

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from statistics import fmean
from typing import Annotated, Literal

from pydantic import Field, model_validator

from classifier.domain.framework import Framework, Node, Text, path_to
from classifier.domain.results import FIRM, PENDING, WEAK, ResultKey, ResultLine, TagLine
from classifier.domain.types import ClassifierError

# Per result, the option each answered question points to; None for a "cannot tell".
Choices = Mapping[ResultKey, Mapping[str, str | None]]
BEST_TWO = 2  # the best and the runner-up: of a tag with two values they are all there is


class GoldError(ClassifierError):
    """An entry of the gold set does not fit the run; the message names the entry."""


class GoldEntry(Node):
    """A person's label for one class under one framework, or under one of its tags."""

    label: Text = Field(alias="class")
    framework: Text
    tag: Text | None = None  # `categories` are then values of this tag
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
class JudgedEntry:
    """An entry with what the run gave for it."""

    entry: GoldEntry
    line: ResultLine
    result: ResultLine | TagLine  # what the entry is scored against: the line, or one tag of it
    is_right: bool | None  # None for a `none_fits` entry
    shows_doubt: bool | None  # left without a category, or marked weak; None for a labelled entry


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
    question: str  # or the id of a tag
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
    two_values: int = 0  # entries left out of `best_or_runner_up_right`: it is always right there


@dataclass(frozen=True)
class Scores:
    no_category: Ratio  # with tags only: the lines without a tag or with a tag without a value
    failed: Ratio  # of the lines, those with a failed result or tag: they are not in `no_category`
    weak: Ratio  # of the lines with a band: the mode `walk` has none
    mean_share: float | None  # None in the mode `walk`
    calls: int
    gold: GoldScores | None
    tags_only: bool = False  # whether a framework of the run has tags only
    pending: int = 0  # the lines whose second look is still to be made


def score(
    lines: Sequence[ResultLine],
    choices: Choices,
    frameworks: Sequence[Framework],
    gold: GoldSet | None,
    calls: int,
) -> Scores:
    """Score a run; without a gold set, only the figures that need none."""
    tags_only = {framework.id for framework in frameworks if not framework.categories}
    results = [
        list(line.tags.values()) if line.framework in tags_only else [line] for line in lines
    ]
    shares = [part.share for parts in results for part in parts if part.share is not None]
    return Scores(
        no_category=_ratio(not parts or any(map(_is_empty, parts)) for parts in results),
        failed=_ratio(any(part.failed for part in parts) for parts in results),
        weak=_ratio(line.band == WEAK for line in lines if line.band),
        mean_share=fmean(shares) if shares else None,
        calls=calls,
        gold=_score_gold(lines, choices, frameworks, gold) if gold else None,
        tags_only=bool(tags_only),
        pending=sum(line.second_look == PENDING for line in lines),
    )


def _is_empty(result: ResultLine | TagLine) -> bool:
    """Whether the answers led to no category or value; a failed ask is no such answer."""
    return result.best is None and not result.failed


def _is_right(result: ResultLine | TagLine, categories: Sequence[str]) -> bool:
    """Whether the best is one of the label's; what rests on no answer is right by chance only."""
    return result.best in categories and not result.failed


def entry_name(number: int, label: object, framework: object, tag: object = None) -> str:
    """How an error names an entry: `number` is its position in the file, from 1."""
    of_tag = "" if tag is None else f", tag '{tag}'"
    return f"entry {number} (class '{label}', framework '{framework}'{of_tag})"


def _score_gold(
    lines: Sequence[ResultLine],
    choices: Choices,
    frameworks: Sequence[Framework],
    gold: GoldSet,
) -> GoldScores:
    judged = judge(lines, frameworks, gold)
    used = {framework.id for framework in frameworks}
    labelled = [one for one in judged if one.is_right is not None]
    pairs = {
        (framework.id, tag.id)
        for framework in frameworks
        for tag in framework.tags
        if len(tag.values) == BEST_TWO
    }
    beyond_two = [
        (one.entry.categories, one.result)
        for one in judged
        if one.entry.categories and (one.entry.framework, one.entry.tag) not in pairs
    ]
    return GoldScores(
        best_right=_ratio(bool(one.is_right) for one in labelled),
        best_or_runner_up_right=_ratio(
            not result.failed and (result.best in categories or result.runner_up in categories)
            for categories, result in beyond_two
        ),
        two_values=len(labelled) - len(beyond_two),
        questions=_score_questions(judged, choices, frameworks),
        wrong_marked_weak=_ratio(
            one.result.band == WEAK for one in labelled if one.result.band and not one.is_right
        ),
        firm_right=_ratio(bool(one.is_right) for one in labelled if one.result.band == FIRM),
        none_fits=_ratio(one.shows_doubt for one in judged if one.shows_doubt is not None),
        not_scored=dict(
            Counter(entry.framework for entry in gold.entries if entry.framework not in used)
        ),
    )


def judge(
    lines: Sequence[ResultLine], frameworks: Sequence[Framework], gold: GoldSet
) -> list[JudgedEntry]:
    """Each entry the run can be scored on, in the order of the gold file."""
    _check(gold.entries, lines, frameworks)
    line_of = {(line.label, line.framework): line for line in lines}
    used = {framework.id for framework in frameworks}
    return [
        _judged(entry, line_of[entry.label, entry.framework])
        for entry in gold.entries
        if entry.framework in used
    ]


def _judged(entry: GoldEntry, line: ResultLine) -> JudgedEntry:
    # the walk gives no tag to a class without a definition
    result = line.tags.get(entry.tag, TagLine(None)) if entry.tag else line
    if entry.categories:
        return JudgedEntry(entry, line, result, _is_right(result, entry.categories), None)
    shows_doubt = _is_empty(result) or (result.band == WEAK and not result.failed)
    return JudgedEntry(entry, line, result, None, shows_doubt)


def _ratio(hits: Iterable[bool]) -> Ratio:
    counted = list(hits)
    return Ratio(sum(counted), len(counted))


def _check(
    entries: Sequence[GoldEntry], lines: Sequence[ResultLine], frameworks: Sequence[Framework]
) -> None:
    """Refuse the first entry that would lower a score unseen."""
    used = {framework.id: framework for framework in frameworks}
    seen: dict[tuple[str, str, str | None], int] = {}
    for number, entry in enumerate(entries, start=1):
        earlier = seen.setdefault((entry.label, entry.framework, entry.tag), number)
        problem = _class_problem(entry.label, lines)
        if not problem and entry.framework in used:
            problem = _label_problem(entry, used[entry.framework])
        if earlier != number:
            problem = f"given twice, first as entry {earlier}"
        if problem:
            name = entry_name(number, entry.label, entry.framework, entry.tag)
            raise GoldError(f"{name}: {problem}")


def _class_problem(label: str, lines: Sequence[ResultLine]) -> str | None:
    modules = sorted({line.module for line in lines if line.label == label})
    if not modules:
        return "the run has no such class; the gold file must fit the run's classes"
    if len(modules) > 1:
        return f"several modules define the class: {', '.join(modules)}"
    return None


def _label_problem(entry: GoldEntry, framework: Framework) -> str | None:
    if entry.tag:
        values = next((tag.values for tag in framework.tags if tag.id == entry.tag), None)
        if values is None:
            return f"the framework has no tag '{entry.tag}'"
        lacks, known = f"the tag '{entry.tag}' has no value", set(values)
    elif not framework.categories:
        return "needs a `tag`: the framework has tags only"
    else:
        known = {category.id for category in framework.categories}
        lacks = "the framework has no category"
    unknown = [name for name in entry.categories or () if name not in known]
    return f"{lacks} '{', '.join(unknown)}'" if unknown else None


def _score_questions(
    judged: Sequence[JudgedEntry],
    choices: Choices,
    frameworks: Sequence[Framework],
) -> tuple[QuestionScore, ...]:
    """In the order of the framework files, the tags after the questions."""
    hits: dict[tuple[str, str], list[bool]] = {}
    by_id = {framework.id: framework for framework in frameworks}
    for one in judged:
        chosen = choices.get(one.line.key, {})
        for question, option in _gold_path(one.entry, by_id[one.line.framework]):
            on_path = hits.setdefault((one.line.framework, question), [])
            if question in chosen:
                on_path.append(chosen[question] == option)
    return tuple(
        QuestionScore(framework.id, question.id, _ratio(hits[framework.id, question.id]))
        for framework in frameworks
        for question in (*framework.questions, *framework.tags)
        if (framework.id, question.id) in hits
    )


def _gold_path(entry: GoldEntry, framework: Framework) -> list[tuple[str, str]]:
    """The questions the entry labels, each with its option: a tag is one question."""
    if not entry.categories:
        return []
    first = entry.categories[0]
    return [(entry.tag, first)] if entry.tag else path_to(framework, first)
