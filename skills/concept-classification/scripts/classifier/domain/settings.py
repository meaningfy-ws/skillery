"""The settings of a run, and what the run records of itself."""

from collections.abc import Mapping
from pathlib import Path
from typing import Annotated, Literal, NamedTuple

from pydantic import (
    AfterValidator,
    AwareDatetime,
    ConfigDict,
    Field,
    ValidationInfo,
    ValidatorFunctionWrapHandler,
    field_validator,
)

from classifier.domain.framework import Node, Text

Mode = Literal["walk", "tree"]
Scale = Literal["four", "five"]

WALK_PROMPT = "walk-1"  # the version of the text a question of the walk is asked with
TREE_PROMPT = "tree-1"  # and of the text that asks a whole tree

_FOUR = {"yes": 0.95, "probably yes": 0.75, "probably no": 0.25, "no": 0.05}
# The words of each scale, with the value of each unless the settings give another.
SCALES: Mapping[Scale, Mapping[str, float]] = {"four": _FOUR, "five": {**_FOUR, "unclear": 0.5}}

WordValue = Annotated[float, Field(gt=0, lt=1)]
Limit = Annotated[float, Field(ge=0, le=1)]


def _absolute(path: str) -> str:
    if not Path(path).is_absolute():
        raise ValueError("needs an absolute path")
    return path


AbsolutePath = Annotated[str, AfterValidator(_absolute)]


class Record(Node):
    model_config = ConfigDict(frozen=True)


class WalkSettings(Record):
    """What the user chose for a run of the walk, besides the frameworks and the classes."""

    mode: Literal["walk"]
    runs: Literal[1] = 1  # the walk asks each question once
    seed: int = 0
    answerer: Literal["scripted"]
    answers: AbsolutePath
    answers_sha256: Text  # of the file's content: it may be edited between two runs


class BandLimits(NamedTuple):
    """Below one of the first three a result is weak; from the last two on it is firm."""

    weak_deciding: Limit
    weak_weakest: Limit
    weak_share: Limit
    firm_weakest: Limit
    firm_share: Limit


class TreeSettings(Record):
    """What the user chose for a run that asks the whole tree in one call."""

    mode: Literal["tree"]
    scale: Scale = "four"
    scale_values: dict[str, WordValue] = Field(default=None, validate_default=True)
    runs: Annotated[int, Field(ge=1)] = 5
    seed: int = 0
    answerer: Literal["scripted"]
    answers: AbsolutePath
    answers_sha256: Text  # as for the walk
    band_limits: BandLimits = BandLimits(0.6, 0.5, 0.6, 0.9, 0.8)
    calibrated_from: AbsolutePath | None = None  # a gold file

    @field_validator("scale_values", mode="wrap")
    @classmethod
    def _of_the_scale(
        cls, given: object, check: ValidatorFunctionWrapHandler, info: ValidationInfo
    ) -> dict[str, float]:
        """The values given, or those of the scale; always in the order of the scale."""
        scale = info.data.get("scale")
        if scale is None:  # it is refused already
            return {}
        defaults = SCALES[scale]
        values = check(defaults if given is None else given)
        if values.keys() != defaults.keys():
            raise ValueError(f"needs a value for each of these words only: {', '.join(defaults)}")
        return {word: values[word] for word in defaults}


Settings = Annotated[WalkSettings | TreeSettings, Field(discriminator="mode")]


class ModelInfo(Record):
    files: tuple[AbsolutePath, ...]
    sha256: Text


class FrameworkInfo(Record):
    id: Text
    version: Text


class ClassInfo(Record):
    name: Text
    module: Text
    parents: tuple[str, ...]


class RunInfo(Record):
    """The content of `run.yaml`."""

    tool_version: Text
    prompt_version: Text
    settings: Settings
    model: ModelInfo
    frameworks: tuple[FrameworkInfo, ...]
    classes: tuple[ClassInfo, ...]
    answered_by: Text  # the model name the answerer reports
    started: AwareDatetime
    ended: AwareDatetime | None = None  # with `calls`: None until the run ends or stops
    calls: Annotated[int, Field(ge=0)] | None = None
