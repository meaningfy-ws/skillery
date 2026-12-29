"""The worksheet in Markdown: classes to label by hand, with no answer of the tool."""

from collections.abc import Sequence

from classifier.adapters.markdown import cell, inline
from classifier.domain.framework import Framework
from classifier.domain.types import ClassContext

INTRODUCTION = """\
For each class, write one or two category ids from the list at the end, or "none fits".
Do this before you look at any result of the tool."""


def worksheet_text(classes: Sequence[ClassContext], framework: Framework) -> str:
    title = inline(f"{framework.name} ({framework.id}, version {framework.version})")
    lines = [f"# Worksheet: {title}", "", INTRODUCTION]
    for number, context in enumerate(classes, start=1):
        lines += ["", f"## {number}. {inline(f'{context.label} ({context.module})')}", ""]
        lines += _class_lines(context)
    lines += ["", "## Categories", "", "| Id | Label | Definition |", "|---|---|---|"]
    lines += [_row(c.id, c.label, c.definition) for c in framework.categories]
    return "\n".join(lines) + "\n"


def _class_lines(context: ClassContext) -> list[str]:
    lines = [
        f"- Definition: {inline(context.definition or 'no definition')}",
        f"- Parents: {inline(', '.join(context.parents) or 'none')}",
        "- Your label:",
    ]
    if context.slots:
        lines += ["", "| Slot | Range | Description |", "|---|---|---|"]
        lines += [_row(slot.name, slot.range, slot.description) for slot in context.slots]
    return lines


def _row(*texts: str | None) -> str:
    return f"| {' | '.join(cell(text or '') for text in texts)} |"
