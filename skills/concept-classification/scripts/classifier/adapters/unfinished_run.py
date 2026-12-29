"""Read a run from its folder to go on with it: refused when what it rests on has changed."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from classifier.adapters.finished_run import used_frameworks
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.recorded_answerer import MissingAnswer, RecordedAnswerer, RecordedKeys
from classifier.adapters.run_record import ANSWERS_NAME, RUN_NAME, RecordError, RunRecord
from classifier.adapters.scripted_answerer import (
    SCRIPTED_ANSWERERS,
    ScriptedAnswerer,
    ScriptedTreeAnswerer,
)
from classifier.domain.framework import Framework
from classifier.domain.settings import PROMPTS, SCRIPTED, ClassInfo, RunInfo, TreeSettings
from classifier.domain.types import BudgetExhaustedError, ClassContext
from classifier.services.calls import Budget, CallCount, Pool, count_calls
from classifier.services.run import run
from classifier.services.tree_run import ask_trees


@dataclass(frozen=True)
class UnfinishedRun:
    info: RunInfo
    classes: tuple[ClassContext, ...]
    frameworks: tuple[Framework, ...]
    count: CallCount  # of the whole run
    recorded: int  # calls
    left: int  # calls still to make; for the walk the most it can be, and 0 only when none is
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
    count = count_calls(info.settings.mode, classes, frameworks, info.settings.runs)
    if isinstance(info.settings, TreeSettings):
        recorded, left = _tree_calls(record, info, classes, frameworks)
    else:
        recorded = len(record.read_answers())
        is_whole = _is_whole_walk(record, info, classes, frameworks)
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
    classes: Sequence[ClassContext],
    frameworks: Sequence[Framework],
) -> tuple[int, int]:
    """The calls recorded, each of which must be one of the run, and those that are not."""
    due = RecordedKeys(record, info)
    ask_trees(classes, frameworks, info.settings, due, Pool(1, Budget(1)))
    lines = record.read_tree_answers()
    if len(lines) != len(due.keys & {line.key for line in lines}):
        raise RecordError(
            f"{record.folder / ANSWERS_NAME}: it holds a call that is none of the run that "
            f"{RUN_NAME} describes, or one twice; make a new run"
        )
    return len(lines), len(due.keys) - len(lines)


def _is_whole_walk(
    record: RunRecord,
    info: RunInfo,
    classes: Sequence[ClassContext],
    frameworks: Sequence[Framework],
) -> bool:
    try:
        run(classes, frameworks, RecordedAnswerer(MissingAnswer(), record, info))
    except BudgetExhaustedError:
        return False
    return True


def _changed(record: RunRecord, what: str) -> RecordError:
    return RecordError(f"{record.folder}: the run cannot go on: {what}; make a new run")
