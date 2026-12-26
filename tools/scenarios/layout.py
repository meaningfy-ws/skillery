"""Load a scenario folder and fail on a shape the runner cannot trust (D-1, DEC-1, DEC-11)."""

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict

import yaml

REQUIRED_FILES = ("input", "expected.md", "limits.yaml", "scenario.yaml", "score")
LIMIT_KEYS = frozenset({"roles", "max_sessions", "max_workers", "max_review_runs"})
SCENARIO_KEYS = ("id", "entry", "covers", "bundles", "prompt", "allowed_tools", "max_turns")
DEFAULT_TIMEOUT_S = 1800
MODEL_ID = re.compile(r"^claude-[a-z0-9]+(-[a-z0-9]+)+$")
LEAD_ROLE = "lead"
BARE_BASH = "Bash"


class LayoutError(ValueError):
    """The scenario folder breaks the layout; the message names the folder and the cause."""


class Limits(TypedDict):
    """limits.yaml, as `_check_limits` accepts it."""

    roles: dict[str, str]
    max_sessions: int
    max_workers: int
    max_review_runs: int


class _ScenarioFile(TypedDict, total=False):
    """scenario.yaml; only `allowed_tools` and the presence of the keys are checked."""

    id: str
    entry: str
    covers: list[str]
    bundles: list[str]
    prompt: str
    allowed_tools: list[str]
    max_turns: int
    timeout_s: int


@dataclass(frozen=True)
class Scenario:
    path: Path
    id: str
    entry: str
    covers: tuple[str, ...]
    bundles: tuple[str, ...]
    prompt: str
    allowed_tools: tuple[str, ...]
    max_turns: int
    timeout_s: int
    limits: Limits


def _check_mapping(path: Path, data: object) -> None:
    if not isinstance(data, dict):
        raise LayoutError(f"{path.parent.name}: {path.name} is not a mapping")


def _check_limits(folder: Path, limits: Mapping[str, object]) -> None:
    extra = sorted(set(limits) - LIMIT_KEYS)
    if extra:
        raise LayoutError(
            f"{folder.name}: limits.yaml key {extra[0]!r} is not one of {sorted(LIMIT_KEYS)}"
        )
    missing = sorted(LIMIT_KEYS - set(limits))
    if missing:
        raise LayoutError(f"{folder.name}: limits.yaml lacks {missing[0]!r}")
    roles = limits["roles"]
    if not isinstance(roles, dict) or LEAD_ROLE not in roles:
        raise LayoutError(f"{folder.name}: limits.yaml roles must name `lead`")
    for role, model in roles.items():
        if not isinstance(model, str) or not MODEL_ID.match(model):
            raise LayoutError(f"{folder.name}: role {role!r} names {model!r}, not a full model id")
    for key in sorted(LIMIT_KEYS - {"roles"}):
        value = limits[key]
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise LayoutError(f"{folder.name}: limits.yaml {key} must be a non-negative integer")


def _check_tools(folder: Path, tools: object) -> None:
    if not isinstance(tools, list) or not all(isinstance(t, str) for t in tools):
        raise LayoutError(f"{folder.name}: allowed_tools must be a list of strings")
    if any(t.strip() == BARE_BASH for t in tools):
        raise LayoutError(f"{folder.name}: bare Bash in allowed_tools; scope it, e.g. Bash(git *)")


def load_scenario(folder: str | Path) -> Scenario:
    """Return the scenario in `folder`, or raise LayoutError naming what is wrong."""
    folder = Path(folder)
    for name in REQUIRED_FILES:
        if not (folder / name).exists():
            raise LayoutError(f"{folder.name}: missing {name}")
    if not (folder / "input").is_dir():
        raise LayoutError(f"{folder.name}: input is not a folder")
    if not os.access(folder / "score", os.X_OK):
        raise LayoutError(f"{folder.name}: score is not executable")
    raw: _ScenarioFile = yaml.safe_load((folder / "scenario.yaml").read_text())
    _check_mapping(folder / "scenario.yaml", raw)
    for key in SCENARIO_KEYS:
        if key not in raw:
            raise LayoutError(f"{folder.name}: scenario.yaml lacks {key!r}")
    _check_tools(folder, raw["allowed_tools"])
    limits: Limits = yaml.safe_load((folder / "limits.yaml").read_text())
    _check_mapping(folder / "limits.yaml", limits)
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
