"""The description: a model says once what an instance of each class is, before any question."""

from collections.abc import Callable, Sequence
from dataclasses import replace
from functools import partial
from typing import Protocol

from classifier.domain.results import DescriptionLine
from classifier.domain.settings import DESCRIBE_PROMPT
from classifier.domain.types import AnswererError, ClassContext, Statement
from classifier.services.calls import Pool


class Describer(Protocol):
    """What the classifier asks of a model that describes a class."""

    def describe(self, context: ClassContext) -> tuple[Statement, ...]: ...


def describe_classes(
    contexts: Sequence[ClassContext],
    model: str,
    describer: Describer,
    keep: Callable[[DescriptionLine], None],
    pool: Pool,
) -> None:
    """Make one call per class and hand its line to `keep`, that of a failure too."""

    def ask(context: ClassContext) -> None:
        statements, failure = None, None
        try:
            statements = describer.describe(context)
        except AnswererError as error:
            failure = str(error)
        keep(
            DescriptionLine(
                label=context.label,
                module=context.module,
                model=model,
                prompt_version=DESCRIBE_PROMPT,
                statements=statements,
                error=failure,
            )
        )

    pool.run(partial(ask, context) for context in contexts)


def undescribed(
    contexts: Sequence[ClassContext], lines: Sequence[DescriptionLine]
) -> list[ClassContext]:
    """The classes whose description is still due; a failure is recorded, and not asked again."""
    done = {line.key for line in lines}
    return [context for context in contexts if (context.label, context.module) not in done]


def described(
    contexts: Sequence[ClassContext], lines: Sequence[DescriptionLine]
) -> tuple[ClassContext, ...]:
    """The classes, each with the statements recorded of it, if there are any."""
    by_class = {line.key: line.statements for line in lines}
    return tuple(
        replace(context, statements=by_class.get((context.label, context.module)) or ())
        for context in contexts
    )
