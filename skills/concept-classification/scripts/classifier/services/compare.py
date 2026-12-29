"""Compare runs: what differs in their settings, and which stand on the same model and classes."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from classifier.domain.types import ClassifierError
from classifier.services.gold import Scores

FRAMEWORKS = "frameworks"
FEWEST_RUNS = 2


class CompareError(ClassifierError):
    """There is nothing to compare."""


@dataclass(frozen=True)
class RunFacts:
    name: str
    model_sha256: str
    classes: frozenset[tuple[str, str]]  # label and module
    settings: Mapping[str, str]
    frameworks: Mapping[str, str]  # id to version

    def comparable_with(self, other: "RunFacts") -> bool:
        return (self.model_sha256, self.classes) == (other.model_sha256, other.classes)


@dataclass(frozen=True)
class Row:
    name: str
    comparable: bool  # with the first run
    scores: Scores
    settings: tuple[str | None, ...]  # for each name in `Comparison.settings`; None: not recorded


@dataclass(frozen=True)
class Comparison:
    settings: tuple[str, ...]  # the names of those that differ
    rows: tuple[Row, ...]  # in the order given


def compare(runs: Sequence[tuple[RunFacts, Scores]]) -> Comparison:
    if len(runs) < FEWEST_RUNS:
        raise CompareError("a comparison needs at least two runs")
    first = runs[0][0]
    recorded = [_settings(facts) for facts, _ in runs]
    names = dict.fromkeys(name for settings in recorded for name in settings)
    differing = tuple(
        name for name in names if len({settings.get(name) for settings in recorded}) > 1
    )
    return Comparison(
        settings=differing,
        rows=tuple(
            Row(
                facts.name,
                facts.comparable_with(first),
                scores,
                tuple(map(settings.get, differing)),
            )
            for (facts, scores), settings in zip(runs, recorded, strict=True)
        ),
    )


def _settings(facts: RunFacts) -> dict[str, str]:
    """The settings, with the frameworks as one more; their order means nothing."""
    listed = ", ".join(f"{name} {version}" for name, version in sorted(facts.frameworks.items()))
    return {**facts.settings, FRAMEWORKS: listed}
