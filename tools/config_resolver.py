"""The one module of `tools/` that reads the environment; each read happens at call time."""

from __future__ import annotations

import os


def environment() -> dict[str, str]:
    """A copy of the environment."""
    return dict(os.environ)


def require(name: str) -> str:
    """The value of a variable; a `KeyError` when it is not set, as `os.environ[name]` raises."""
    return os.environ[name]


def optional(name: str, default: str | None = None) -> str | None:
    """The value of a variable, or the default when it is not set."""
    return os.environ.get(name, default)
