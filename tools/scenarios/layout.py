"""Load a scenario folder and fail on a shape the runner cannot trust (D-1, DEC-1, DEC-11)."""

import os
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

REQUIRED_FILES = ("input", "expected.md", "limits.yaml", "scenario.yaml", "score")
LIMIT_KEYS = frozenset({"roles", "max_sessions", "max_workers", "max_review_runs"})
SCENARIO_KEYS = ("id", "entry", "covers", "bundles", "prompt", "allowed_tools", "max_turns")
DEFAULT_TIMEOUT_S = 1800
MODEL_ID = re.compile(r"^claude-[a-z0-9]+(-[a-z0-9]+)+$")


class LayoutError(ValueError):
    """The scenario folder breaks the layout; the message names the folder and the cause."""


@dataclass(frozen=True)
class Scenario:
    path: Path
    id: str
    entry: str
    covers: tuple
    bundles: tuple
    prompt: str
    allowed_tools: tuple
    max_turns: int
    timeout_s: int
    limits: dict


def _read(path):
    data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict):
        raise LayoutError(f"{path.parent.name}: {path.name} is not a mapping")
    return data


def _check_limits(folder, limits):
    extra = sorted(set(limits) - LIMIT_KEYS)
    if extra:
        raise LayoutError(
            f"{folder.name}: limits.yaml key {extra[0]!r} is not one of {sorted(LIMIT_KEYS)}"
        )
    missing = sorted(LIMIT_KEYS - set(limits))
    if missing:
        raise LayoutError(f"{folder.name}: limits.yaml lacks {missing[0]!r}")
    roles = limits["roles"]
    if not isinstance(roles, dict) or "lead" not in roles:
        raise LayoutError(f"{folder.name}: limits.yaml roles must name `lead`")
    for role, model in roles.items():
        if not isinstance(model, str) or not MODEL_ID.match(model):
            raise LayoutError(f"{folder.name}: role {role!r} names {model!r}, not a full model id")
    for key in sorted(LIMIT_KEYS - {"roles"}):
        value = limits[key]
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise LayoutError(f"{folder.name}: limits.yaml {key} must be a non-negative integer")


def _check_tools(folder, tools):
    if not isinstance(tools, list) or not all(isinstance(t, str) for t in tools):
        raise LayoutError(f"{folder.name}: allowed_tools must be a list of strings")
    if any(t.strip() == "Bash" for t in tools):
        raise LayoutError(f"{folder.name}: bare Bash in allowed_tools; scope it, e.g. Bash(git *)")


def load_scenario(folder):
    """Return the scenario in `folder`, or raise LayoutError naming what is wrong."""
    folder = Path(folder)
    for name in REQUIRED_FILES:
        if not (folder / name).exists():
            raise LayoutError(f"{folder.name}: missing {name}")
    if not (folder / "input").is_dir():
        raise LayoutError(f"{folder.name}: input is not a folder")
    if not os.access(folder / "score", os.X_OK):
        raise LayoutError(f"{folder.name}: score is not executable")
    raw = _read(folder / "scenario.yaml")
    for key in SCENARIO_KEYS:
        if key not in raw:
            raise LayoutError(f"{folder.name}: scenario.yaml lacks {key!r}")
    _check_tools(folder, raw["allowed_tools"])
    limits = _read(folder / "limits.yaml")
    _check_limits(folder, limits)
    return Scenario(
        path=folder,
        id=raw["id"],
        entry=raw["entry"],
        covers=tuple(raw["covers"]),
        bundles=tuple(raw["bundles"]),
        prompt=raw["prompt"],
        allowed_tools=tuple(raw["allowed_tools"]),
        max_turns=raw["max_turns"],
        timeout_s=raw.get("timeout_s", DEFAULT_TIMEOUT_S),
        limits=limits,
    )
