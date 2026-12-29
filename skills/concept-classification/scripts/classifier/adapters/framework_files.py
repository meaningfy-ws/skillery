"""Read framework files: those shipped with the skill, by id, or any one by its path."""

from collections.abc import Sequence
from pathlib import Path

import yaml

from classifier.domain.framework import Framework, FrameworkError, parse_framework

FRAMEWORKS = Path(__file__).resolve().parents[3] / "assets" / "frameworks"


def shipped_ids() -> list[str]:
    return sorted(path.stem for path in FRAMEWORKS.glob("*.yaml"))


def load_frameworks(ids: Sequence[str]) -> list[Framework]:
    """The shipped frameworks of these ids, in their order; an id given twice loads once."""
    shipped = shipped_ids()
    unknown = [name for name in ids if name not in shipped]
    if unknown:
        raise FrameworkError(
            f"unknown framework: {', '.join(unknown)}; the frameworks are: {', '.join(shipped)}"
        )
    return [load_framework(FRAMEWORKS / f"{name}.yaml") for name in dict.fromkeys(ids)]


def load_framework(path: Path) -> Framework:
    """Read a framework file; any failure is a `FrameworkError` that names the file."""
    try:
        return parse_framework(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (FrameworkError, OSError, ValueError, yaml.YAMLError) as error:
        raise FrameworkError(f"{path}: {error}") from error
