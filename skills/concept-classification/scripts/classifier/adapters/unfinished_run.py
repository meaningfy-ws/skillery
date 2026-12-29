"""Read a run from its folder to go on with it: refused when what it rests on has changed."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

from classifier.adapters.finished_run import used_frameworks
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.recorded_answerer import NotRecordedError, RecordOnly, call_key
from classifier.adapters.run_record import ANSWERS_NAME, RUN_NAME, RecordError, RunRecord
from classifier.adapters.scripted_answerer import (
    SCRIPTED_ANSWERERS,
    ScriptedAnswerer,
    ScriptedTreeAnswerer,
)
from classifier.domain.framework import Framework
from classifier.domain.results import AnswerLine, DescriptionLine
from classifier.domain.settings import (
    DESCRIBE_PROMPT,
    PROMPTS,
    SCRIPTED,
    ClassInfo,
    RunInfo,
    TreeSettings,
)
from classifier.domain.types import ClassContext, Look
from classifier.services.count import CallCount, count_run
from classifier.services.describe import described, undescribed
from classifier.services.run import run
from classifier.services.second_look import weak_pairs
from classifier.services.tree_run import due_calls


@dataclass(frozen=True)
class UnfinishedRun:
    info: RunInfo
    classes: tuple[ClassContext, ...]
    frameworks: tuple[Framework, ...]
    count: CallCount  # of the whole run
    recorded: int  # calls that count, so not those of a second look at what is no longer weak
    left: int  # calls still to make, or the most it can be if `count` is; 0 only when none is
    scripted: ScriptedAnswerer | ScriptedTreeAnswerer | None  # None when a model is asked


def read_unfinished(record: RunRecord) -> UnfinishedRun:
    """The run of the record; nothing is written."""
    info = record.read_info()
    prompt = PROMPTS[info.settings.mode]
    if info.prompt_version != prompt:
        raise _changed(record, f"it asked with {info.prompt_version}, and this tool has {prompt}")
    if info.answered_by != (info.settings.model or SCRIPTED):
        raise RecordError(f"{record.folder / RUN_NAME}: answered_by is not the model of settings")
    frameworks = tuple(used_frameworks(record.folder, info))
    classes = _classes(record, info)
    if isinstance(info.settings, TreeSettings):
        count, recorded = _tree_calls(record, info, info.settings, classes, frameworks)
        left = count.total - recorded
    else:
        count = count_run(info.settings, classes, frameworks)
        lines = record.read_answers()
        recorded = len(lines)
        is_whole = _is_whole_walk(record, info, lines, product(classes, frameworks))
        left = 0 if is_whole else max(1, count.total - recorded)
    return UnfinishedRun(info, classes, frameworks, count, recorded, left, _scripted(record, info))


def _scripted(record: RunRecord, info: RunInfo) -> ScriptedAnswerer | ScriptedTreeAnswerer | None:
    if info.settings.answers is None:
        return None
    path = Path(info.settings.answers)
    scripted = SCRIPTED_ANSWERERS[info.settings.mode](path)
    if scripted.sha256 != info.settings.answers_sha256:
        raise _changed(record, f"the file of answers {path} has changed")
    return scripted


def _classes(record: RunRecord, info: RunInfo) -> tuple[ClassContext, ...]:
    """The classes of the run, read from the model again."""
    model = read_model(map(Path, info.model.files))
    if (tuple(map(str, model.files)), model.sha256) != (info.model.files, info.model.sha256):
        raise _changed(record, "the files of the model have changed")
    named = {(about.name, about.module) for about in info.classes}
    gone = named - {(context.label, context.module) for context in model.classes}
    if gone:
        names = ", ".join(sorted(f"'{name}' of '{module}'" for name, module in gone))
        raise _changed(record, f"the model has no class {names}")
    classes = tuple(c for c in model.classes if (c.label, c.module) in named)
    if tuple(map(ClassInfo.of, classes)) != info.classes:
        raise RecordError(f"{record.folder / RUN_NAME}: classes: they are not as in the model")
    return classes


def _tree_calls(
    record: RunRecord,
    info: RunInfo,
    settings: TreeSettings,
    classes: Sequence[ClassContext],
    frameworks: Sequence[Framework],
) -> tuple[CallCount, int]:
    """The calls of the run, and how many are recorded; the record may hold no others.

    Once the first look is whole, those of the second are known. A class that waits for its
    description has no call recorded: what it is to be asked is not known yet.
    """

    def keys(due: Iterable[tuple[ClassContext, Framework]], look: Look) -> set[str]:
        return {call_key(info, *call) for call in due_calls(due, settings, look)}

    count = count_run(settings, classes, frameworks)
    descriptions = _descriptions(record, info, settings)
    waiting = undescribed(classes, descriptions) if settings.describe else []
    ready = described([context for context in classes if context not in waiting], descriptions)
    pairs = list(product(ready, frameworks))
    first, second = keys(pairs, 1), keys(pairs if settings.second_look else [], 2)
    lines = record.read_tree_answers()
    recorded = {line.key for line in lines}
    if len(lines) != len(recorded & (first | second)):
        raise _foreign(record)
    if settings.second_look and not waiting and first <= recorded:
        second = keys(weak_pairs(lines, ready, frameworks, settings), 2)
        count = replace(count, second_look=len(second), exact=True)
    return count, len(descriptions) + len(recorded & (first | second))


def _descriptions(
    record: RunRecord, info: RunInfo, settings: TreeSettings
) -> list[DescriptionLine]:
    """The descriptions recorded, which must be of the model and the prompt a new one would be."""
    if not settings.describe:
        return []
    lines = record.read_descriptions(info.classes)
    for line in lines:
        if (line.model, line.prompt_version) != (settings.model, DESCRIBE_PROMPT):
            raise _changed(
                record,
                f"{line.model} described '{line.label}' with {line.prompt_version}, and a new "
                f"description is made by {settings.model} with {DESCRIBE_PROMPT}",
            )
    return lines


def _is_whole_walk(
    record: RunRecord,
    info: RunInfo,
    lines: Sequence[AnswerLine],
    pairs: Iterable[tuple[ClassContext, Framework]],
) -> bool:
    """Whether every walk is recorded to its end; the record may hold no lines but of the walks."""
    answerer, is_whole = RecordOnly(lines, info), True
    for context, framework in pairs:
        try:
            run([context], [framework], answerer)
        except NotRecordedError:
            is_whole = False
    if len(lines) != len(answerer.taken):
        raise _foreign(record)
    return is_whole


def _foreign(record: RunRecord) -> RecordError:
    return RecordError(
        f"{record.folder / ANSWERS_NAME}: it holds a call that is none of the run that "
        f"{RUN_NAME} describes, or one twice; make a new run"
    )


def _changed(record: RunRecord, what: str) -> RecordError:
    return RecordError(f"{record.folder}: the run cannot go on: {what}; make a new run")
