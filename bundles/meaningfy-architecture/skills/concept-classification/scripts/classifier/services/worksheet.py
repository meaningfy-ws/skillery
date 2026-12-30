"""Draw the classes that a person labels for the gold set."""

from collections.abc import Sequence
from random import Random

from classifier.domain.types import ClassContext


def draw(classes: Sequence[ClassContext], size: int, seed: int) -> list[ClassContext]:
    """One class from each module while the size allows, the rest from all left, in random order."""
    random = Random(seed)
    modules: dict[str, list[ClassContext]] = {}
    for context in classes:
        modules.setdefault(context.module, []).append(context)
    drawn = []
    for module in random.sample(list(modules), min(size, len(modules))):
        members = modules[module]
        drawn.append(members.pop(random.randrange(len(members))))
    left = [context for members in modules.values() for context in members]
    drawn += random.sample(left, min(size - len(drawn), len(left)))
    random.shuffle(drawn)  # else the picks of the modules would stand first
    return drawn
