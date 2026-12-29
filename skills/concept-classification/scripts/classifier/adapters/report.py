"""Write the report and its detail: the same results give the same text, so no timestamp."""

from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory

from classifier.domain.framework import Framework
from classifier.domain.types import (
    CANNOT_TELL,
    ERROR,
    NO_TREE,
    UNCERTAIN,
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
    _atomic_write(out_dir / BRIEF_NAME, _brief(runs, frameworks))
    _atomic_write(out_dir / DETAIL_NAME, _detail(runs, frameworks))


def _brief(runs: Sequence[ClassRun], frameworks: Sequence[Framework]) -> str:
    lines = ["# Classification report"]
    for position, framework in enumerate(frameworks):
        lines += ["", f"## {_title(framework)}", "", "| Class | Category |", "|---|---|"]
        lines += [
            f"| {_cell(run.label)} | {_cell(_value(run.entries[position], framework))} |"
            for run in runs
        ]
    return "\n".join(lines) + "\n"


def _detail(runs: Sequence[ClassRun], frameworks: Sequence[Framework]) -> str:
    lines = ["# Classification detail"]
    for run in runs:
        lines += ["", f"## {_one_line(run.label)} ({run.module})"]
        for entry, framework in zip(run.entries, frameworks, strict=True):
            lines += ["", f"### {_title(framework)}", "", _outcome(entry, framework)]
            answers = _answers(entry, run.label)
            if answers:
                lines += ["", *(f"{number}. {text}" for number, text in enumerate(answers, 1))]
    return "\n".join(lines) + "\n"


def _title(framework: Framework) -> str:
    return f"{framework.name} ({framework.id}, version {framework.version})"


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
        "unclassified": f'the framework ends without one at "{result.concept}"',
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
    return [_one_line(f"{text.replace('[]', label)} -> {answer}") for text, answer in asked]


def _tag_answer(tag: TagResult) -> str:
    if tag.state == ERROR:
        return "no valid answer"
    return f"{tag.value or CANNOT_TELL_TEXT} ({_said(tag.confidence)}): {tag.reason}"


def _tags(entry: FrameworkEntry) -> list[TagResult]:
    return [tag for tag_set in entry.tag_sets for tag in tag_set.tags]


def _said(word: str | None) -> str:
    return CANNOT_TELL_TEXT if word == CANNOT_TELL else str(word)


def _one_line(text: str) -> str:
    return " ".join(text.split())


def _cell(text: str) -> str:
    return _one_line(text).replace("|", "\\|")


def _atomic_write(path: Path, text: str) -> None:
    """Replace the file in one step, so that a reader never sees half of it.

    The text is first written in a new folder of its own, where no link can lead it elsewhere.
    """
    with TemporaryDirectory(dir=path.parent, prefix=f".{path.name}-") as folder:
        partial = Path(folder) / path.name
        partial.write_text(text, encoding="utf-8")
        partial.replace(path)
