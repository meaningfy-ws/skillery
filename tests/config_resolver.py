"""The one module of `tests/` that reads the environment; each read happens at call time."""

from __future__ import annotations

import os


def environment() -> dict[str, str]:
    """A copy of the environment."""
    return dict(os.environ)
