"""The worksheet in Markdown: classes to label by hand, with no answer of the tool."""

from collections.abc import Sequence

from classifier.adapters.markdown import cell, inline
from classifier.domain.framework import Framework
from classifier.domain.types import ClassContext

FOR_CATEGORIES = (
    'For each class, write one or two category ids from the list at the end, or "none fits".'
)
FOR_TAGS = (
    'For each class and each tag, write one or two values from the list at the end, or "none fits".'
    '\nA value called "none" is an answer like the others; "none fits" says that no value listed '
    "is right."
)
BLIND = "Do this before you look at any result of the tool."


def worksheet_text(classes: Sequence[ClassContext], framework: Framework) -> str:
    title = inline(f"{framework.name} ({framework.id}, version {framework.version})")
    lines = [f"# Worksheet: {title}", ""]
    lines += [FOR_CATEGORIES] if framework.categories else []
    lines += [FOR_TAGS] if framework.tags else []
    lines += [BLIND]
    for number, context in enumerate(classes, start=1):
        lines += ["", f"## {number}. {inline(f'{context.label} ({context.module})')}", ""]
        lines += _class_lines(context, framework)
    if framework.categories:
        lines += ["", "## Categories", "", "| Id | Label | Definition |", "|---|---|---|"]
        lines += [_row(c.id, c.label, c.definition) for c in framework.categories]
    if framework.tags:
        lines += ["", "## Tags", "", 'In a question, "[]" stands for the class.', ""]
        lines += ["| Tag | Question | Values |", "|---|---|---|"]
        lines += [_row(tag.id, tag.text, ", ".join(tag.values)) for tag in framework.tags]
    return "\n".join(lines) + "\n"


def _class_lines(context: ClassContext, framework: Framework) -> list[str]:
    lines = [
        f"- Definition: {inline(context.definition or 'no definition')}",
        f"- Parents: {inline(', '.join(context.parents) or 'none')}",
    ]
    lines += ["- Your label:"] if framework.categories else []
    lines += [f"- Your value for the tag {inline(tag.id)}:" for tag in framework.tags]
    if context.slots:
        lines += ["", "| Slot | Range | Description |", "|---|---|---|"]
        lines += [_row(slot.name, slot.range, slot.description) for slot in context.slots]
    return lines


def _row(*texts: str | None) -> str:
    return f"| {' | '.join(cell(text or '') for text in texts)} |"
