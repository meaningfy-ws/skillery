"""The band of a result and the assumption behind it, from the steps of its path and the runs."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from classifier.domain.framework import Framework, path_to
from classifier.domain.results import FIRM, WEAK, Band
from classifier.domain.scoring import TreeScores, compared, way_out_name
from classifier.domain.settings import BandLimits

LEAD_DECIMALS = 6

Reasons = Mapping[str, str]  # question id to the reason one run gave
Steps = Mapping[str, str]  # question id to the option taken, from the first question on


@dataclass(frozen=True)
class BandResult:
    band: Band
    deciding: float  # the lead where the paths of the best two part
    weakest: float  # the lowest lead on the best path
    weakest_step: str | None  # where that is, if below `deciding`: `<question id>: <option label>`
    share: float  # the part of the runs whose own best category is the reported one
    assumption: str | None  # None when every run misses the answer at the deciding question


def judge(
    framework: Framework, scores: TreeScores, reasons: Sequence[Reasons], limits: BandLimits
) -> BandResult:
    """Judge the best category; `reasons` holds one mapping per run, in the order of the runs."""
    steps = _steps(framework, scores.best)
    leads = {question: _lead(scores.values[question], option) for question, option in steps.items()}
    weakest_step = min(leads, key=lambda question: leads[question])
    deciding_step = _parting(framework, steps, scores.runner_up) or weakest_step
    deciding, weakest = leads[deciding_step], leads[weakest_step]
    share = scores.run_bests.count(scores.best) / len(scores.run_bests)
    is_weak = (
        deciding < limits.weak_deciding
        or weakest < limits.weak_weakest
        or share < limits.weak_share
        or scores.outside is not None
        or not steps.keys().isdisjoint(scores.missing)
    )
    is_firm = weakest >= limits.firm_weakest and share >= limits.firm_share
    return BandResult(
        band=WEAK if is_weak else FIRM if is_firm else "leaning",
        deciding=deciding,
        weakest=weakest,
        weakest_step=(
            way_out_name(weakest_step, steps[weakest_step]) if weakest < deciding else None
        ),
        share=share,
        assumption=_assumption(scores, reasons, deciding_step, steps[deciding_step]),
    )


def rests_on_no_answer(framework: Framework, scores: TreeScores) -> bool:
    """Whether every run misses the answer to every question on the best path: nothing was judged.

    The shape of the tree alone then made it the best.
    """
    steps = _steps(framework, scores.best)
    return all(steps.keys() <= missing for missing in scores.run_missing)


def _steps(framework: Framework, category: str) -> Steps:
    return dict(reversed(path_to(framework, category)))


def _lead(values: Mapping[str, float], taken: str) -> float:
    """The value taken against the best other one: 0.5 when level, 1 without another option."""
    others = [value for option, value in values.items() if option != taken]
    if not others:
        return 1.0
    return round(values[taken] / (values[taken] + max(others)), LEAD_DECIMALS)


def _parting(framework: Framework, steps: Steps, runner_up: str | None) -> str | None:
    """The question where the path of the runner-up leaves the best one."""
    if runner_up is None:
        return None
    other = _steps(framework, runner_up)
    return next(question for question, option in steps.items() if other[question] != option)


def _assumption(
    scores: TreeScores, reasons: Sequence[Reasons], question: str, option: str
) -> str | None:
    """The reason of the earliest run with the highest value for the option taken."""
    answered = [
        (compared(values[question][option]), given)
        for values, given, missing in zip(
            scores.run_values, reasons, scores.run_missing, strict=True
        )
        if question not in missing
    ]
    if not answered:
        return None
    _, given = max(answered, key=lambda run: run[0])
    return given[question]
