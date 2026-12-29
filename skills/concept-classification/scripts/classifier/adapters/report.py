"""Write the report and its detail: the same results give the same text, so no timestamp."""

from collections.abc import Sequence
from pathlib import Path

from classifier.adapters.files import write_files
from classifier.adapters.markdown import cell, inline, line_start
from classifier.domain.framework import Framework
from classifier.domain.types import (
    CANNOT_TELL,
    ERROR,
    NO_TREE,
    UNCERTAIN,
    UNCLASSIFIED,
    ClassRun,
    FrameworkEntry,
    TagResult,
)

BRIEF_NAME = "report.md"
DETAIL_NAME = "report-detail.md"
NO_CATEGORY = "no category"
CANNOT_TELL_TEXT = "cannot tell"


def write_reports(runs: Sequence[ClassRun], frameworks: Sequence[Framework], out_dir: Path) -> None:
    """Write both files; `frameworks` are those of the run, in its order."""
    write_files(
        out_dir, {BRIEF_NAME: _brief(runs, frameworks), DETAIL_NAME: _detail(runs, frameworks)}
    )


def _brief(runs: Sequence[ClassRun], frameworks: Sequence[Framework]) -> str:
    lines = ["# Classification report"]
    for position, framework in enumerate(frameworks):
        lines += ["", f"## {_title(framework)}", "", "| Class | Category |", "|---|---|"]
        lines += [
            f"| {cell(run.label)} | {cell(_value(run.entries[position], framework))} |"
            for run in runs
        ]
    return "\n".join(lines) + "\n"


def _detail(runs: Sequence[ClassRun], frameworks: Sequence[Framework]) -> str:
    lines = ["# Classification detail"]
    for run in runs:
        lines += ["", f"## {inline(f'{run.label} ({run.module})')}"]
        for entry, framework in zip(run.entries, frameworks, strict=True):
            lines += ["", f"### {_title(framework)}", "", line_start(_outcome(entry, framework))]
            answers = _answers(entry, run.label)
            if answers:
                lines += ["", *(f"{number}. {text}" for number, text in enumerate(answers, 1))]
    return "\n".join(lines) + "\n"


def _title(framework: Framework) -> str:
    return inline(f"{framework.name} ({framework.id}, version {framework.version})")


def _value(entry: FrameworkEntry, framework: Framework) -> str:
    if entry.result.outcome == NO_TREE:
        pairs = [f"{tag.tag_id}: {tag.value}" for tag in _tags(entry) if tag.value]
        return ", ".join(pairs) or NO_CATEGORY
    return _category(entry, framework) or NO_CATEGORY


def _category(entry: FrameworkEntry, framework: Framework) -> str | None:
    labels = (c.label for c in framework.categories if c.id == entry.result.category)
    return next(labels, None)


def _outcome(entry: FrameworkEntry, framework: Framework) -> str:
    """How the walk ended, in plain words."""
    result = entry.result
    category = _category(entry, framework)
    if category:
        doubt = ", with a doubtful answer on the way" if result.outcome == UNCERTAIN else ""
        return f"{category}{doubt}."
    if result.outcome == NO_TREE and _tags(entry):
        return "Tags only."
    reasons = {
        UNCERTAIN: f'stopped at "{result.concept}" with "{CANNOT_TELL_TEXT}"',
        UNCLASSIFIED: f'the framework ends without one at "{result.concept}"',
        ERROR: "a question got no answer, or an answer outside its options",
    }
    return f"No category: {reasons.get(result.outcome, 'the class has no definition')}."


def _answers(entry: FrameworkEntry, label: str) -> list[str]:
    """Each question, with the class named in it, and what was answered."""
    asked = [
        (step.question, f"{_said(step.choice)} ({_said(step.confidence)}): {step.reason}")
        for step in entry.result.trail
    ]
    asked += [(tag.question, _tag_answer(tag)) for tag in _tags(entry)]
    return [
        f"{line_start(text.replace('[]', label))} -> {inline(answer)}" for text, answer in asked
    ]


def _tag_answer(tag: TagResult) -> str:
    if tag.state == ERROR:
        return "no valid answer"
    return f"{tag.value or CANNOT_TELL_TEXT} ({_said(tag.confidence)}): {tag.reason}"


def _tags(entry: FrameworkEntry) -> list[TagResult]:
    return [tag for tag_set in entry.tag_sets for tag in tag_set.tags]


def _said(word: str | None) -> str:
    return CANNOT_TELL_TEXT if word == CANNOT_TELL else str(word)
