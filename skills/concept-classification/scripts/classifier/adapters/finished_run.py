"""Read a finished run from its folder, for its scores: the model's files are not needed."""

import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from classifier.adapters.framework_files import load_frameworks
from classifier.adapters.run_record import (
    ANSWERS_NAME,
    DESCRIPTIONS_NAME,
    RESULTS_NAME,
    RUN_NAME,
    RecordError,
    RunRecord,
)
from classifier.domain.framework import Framework
from classifier.domain.results import AnswerLine, DescriptionLine, ResultLine
from classifier.domain.settings import RunInfo, TreeSettings
from classifier.domain.types import CANNOT_TELL
from classifier.services.compare import RunFacts
from classifier.services.gold import Choices
from classifier.services.second_look import final_choices


@dataclass(frozen=True)
class FinishedRun:
    record: RunRecord
    info: RunInfo
    facts: RunFacts
    lines: tuple[ResultLine, ...]
    calls: int

    def frameworks(self) -> list[Framework]:
        return used_frameworks(self.record.folder, self.info)

    @property
    def calibrated(self) -> bool:
        """Whether its bands, if it has any, were set from a gold file."""
        settings = self.info.settings
        return not isinstance(settings, TreeSettings) or settings.calibrated_from is not None

    def choices(self, frameworks: Sequence[Framework]) -> Choices:
        settings = self.info.settings
        if isinstance(settings, TreeSettings):
            answers = self.record.read_tree_answers()
            return final_choices(answers, self.info.classes, frameworks, settings)
        return _walk_choices(self.record.read_answers())


def used_frameworks(folder: Path, info: RunInfo) -> list[Framework]:
    """The shipped files of the frameworks used, refused when one has changed since the run."""
    used: Mapping[str, str] = {framework.id: framework.version for framework in info.frameworks}
    shipped = load_frameworks(list(used))
    for framework in shipped:
        if framework.version != used[framework.id]:
            raise RecordError(
                f"{folder}: the run used {framework.id} version {used[framework.id]}, "
                f"and version {framework.version} ships now; make a new run"
            )
    return shipped


def every_description(record: RunRecord, info: RunInfo) -> list[DescriptionLine]:
    """The line of each class of the run; refused when one is missing."""
    lines = record.read_descriptions(info.classes)
    given = {line.key for line in lines}
    for about in info.classes:
        if (about.name, about.module) not in given:
            raise RecordError(
                f"{record.folder / DESCRIPTIONS_NAME}: it lacks class '{about.name}' of "
                f"'{about.module}'"
            )
    return lines


def read_run(folder: Path) -> FinishedRun:
    record = RunRecord(folder)
    info = record.read_info()
    lines = record.read_results()
    if info.calls is None:
        raise RecordError(f"{folder}: the run is not finished: {RUN_NAME} has no number of calls")
    due = [(c.name, c.module, f.id) for c in info.classes for f in info.frameworks]
    if sorted(line.key for line in lines) != sorted(due):
        raise RecordError(
            f"{folder}: {RESULTS_NAME} does not hold the classes and frameworks of {RUN_NAME}"
        )
    recorded = record.count_answers()
    if recorded < info.calls:  # more is no loss: a run may be made in several starts
        raise RecordError(
            f"{folder}: {ANSWERS_NAME} holds {recorded} of the {info.calls} calls "
            f"of {RUN_NAME}; make a new run"
        )
    settings = info.settings.model_dump(mode="json", exclude_unset=True)  # no default of today
    return FinishedRun(
        record=record,
        info=info,
        facts=RunFacts(
            name=Path(os.path.abspath(folder)).name,  # the path given may be "."
            model_sha256=info.model.sha256,
            classes=frozenset((c.name, c.module) for c in info.classes),
            settings={name: str(value) for name, value in settings.items()},
            frameworks={f.id: f.version for f in info.frameworks},
        ),
        lines=tuple(lines),
        calls=info.calls,
    )


def _walk_choices(answers: Sequence[AnswerLine]) -> Choices:
    choices: dict[tuple[str, str, str], dict[str, str | None]] = {}
    for line in answers:
        given = choices.setdefault((line.label, line.module, line.framework), {})
        for answer in line.answers:
            if answer.choice is not None:  # else the ask failed: the question has no answer
                given[answer.id] = None if answer.choice == CANNOT_TELL else answer.choice
    return choices
