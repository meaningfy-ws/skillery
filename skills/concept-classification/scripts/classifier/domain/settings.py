"""The settings of a run, and what the run records of itself."""

import re
from collections.abc import Mapping
from pathlib import Path
from typing import Annotated, ClassVar, Final, Literal, NamedTuple

from pydantic import (
    AfterValidator,
    AwareDatetime,
    ConfigDict,
    Field,
    SerializerFunctionWrapHandler,
    StrictBool,
    ValidationInfo,
    ValidatorFunctionWrapHandler,
    field_validator,
    model_serializer,
    model_validator,
)

from classifier.domain.framework import Node, Text
from classifier.domain.types import ClassContext

Mode = Literal["walk", "tree", "question"]
Scale = Literal["four", "five"]

WALK_PROMPT = "walk-1"  # the version of the text a question of the walk is asked with
TREE_PROMPT = "tree-1"  # and of the text that asks a whole tree, or one question of it
PROMPTS: Mapping[Mode, str] = {"walk": WALK_PROMPT, "tree": TREE_PROMPT, "question": TREE_PROMPT}
DESCRIBE_PROMPT = "describe-1"  # and of the text that asks for the description of a class

_FOUR = {"yes": 0.95, "probably yes": 0.75, "probably no": 0.25, "no": 0.05}
# The words of each scale, with the value of each unless the settings give another.
SCALES: Mapping[Scale, Mapping[str, float]] = {"four": _FOUR, "five": {**_FOUR, "unclear": 0.5}}

TREE: Final = "tree"  # the modes
QUESTION: Final = "question"
WALK: Final = "walk"
SCRIPTED: Final = "scripted"  # the answerers
CLAUDE: Final = "claude"
DEFAULT_MODEL = "haiku"
DEFAULT_SECOND_MODEL = "sonnet"
DEFAULT_JOBS = 6
MODEL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@\[\]-]*")

WordValue = Annotated[float, Field(gt=0, lt=1)]
Limit = Annotated[float, Field(ge=0, le=1)]


def _absolute(path: str) -> str:
    if not Path(path).is_absolute():
        raise ValueError("needs an absolute path")
    return path


AbsolutePath = Annotated[str, AfterValidator(_absolute)]


def _model_name(name: str) -> str:
    if not MODEL_NAME.fullmatch(name):
        raise ValueError(
            "a model name starts with a letter or a digit, and holds letters, digits and "
            "._:/@[]- only"
        )
    return name


ModelName = Annotated[str, AfterValidator(_model_name)]  # it becomes an argument of a command


class Record(Node):
    model_config = ConfigDict(frozen=True)

    left_out: ClassVar[tuple[str, ...]] = ()  # the fields not written while they are None

    @model_serializer(mode="wrap")
    def _written(self, write: SerializerFunctionWrapHandler) -> dict[str, object]:
        return {
            name: value
            for name, value in write(self).items()
            if value is not None or name not in self.left_out
        }


class _Answered(Record):
    """Who answers, and how; a setting that does not apply is None."""

    left_out = ("answers", "answers_sha256", "model", "jobs")

    seed: int = 0
    answerer: Literal["scripted", "claude"]
    answers: AbsolutePath | None = None
    answers_sha256: Text | None = None  # of the file's content: it may be edited between two runs
    model: ModelName | None = None
    jobs: Annotated[int, Field(ge=1)] | None = None  # calls at once; None in the first runs made

    @model_validator(mode="after")
    def _fit_the_answerer(self) -> "_Answered":
        from_file, from_model = ("answers", "answers_sha256"), ("model",)
        due, barred = (
            (from_model, from_file) if self.answerer == CLAUDE else (from_file, from_model)
        )
        for name in due:
            if getattr(self, name) is None:
                raise ValueError(f"{name}: the answerer {self.answerer} needs it")
        for name in barred:
            if getattr(self, name) is not None:
                raise ValueError(f"{name}: the answerer {self.answerer} makes no use of it")
        return self


class WalkSettings(_Answered):
    """What the user chose for a run of the walk, besides the frameworks and the classes."""

    mode: Literal["walk"]
    runs: Literal[1] = 1  # the walk asks each question once


class BandLimits(NamedTuple):
    """Below one of the first three a result is weak; from the last two on it is firm."""

    weak_deciding: Limit
    weak_weakest: Limit
    weak_share: Limit
    firm_weakest: Limit
    firm_share: Limit


class TreeSettings(_Answered):
    """What the user chose for a run that asks every question, in one call or in one call each."""

    left_out = (*_Answered.left_out, "describe", "second_look", "second_look_model")

    mode: Literal["tree", "question"]
    scale: Scale = "four"
    scale_values: dict[str, WordValue] = Field(default=None, validate_default=True)
    runs: Annotated[int, Field(ge=1)] = 5
    band_limits: BandLimits = BandLimits(0.6, 0.5, 0.6, 0.9, 0.8)
    calibrated_from: AbsolutePath | None = None  # a gold file
    describe: StrictBool | None = None  # None: no class is described
    second_look: StrictBool | None = None  # None, as in the first runs made: there is none
    second_look_model: ModelName | None = None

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
        # not the order of the scale: `unclear` comes last there
        words = sorted(defaults, key=lambda word: defaults[word], reverse=True)
        in_order = [values[word] for word in words]
        if in_order != sorted(in_order, reverse=True):
            raise ValueError(
                f"the values must not rise from the first word to the last: {', '.join(words)}"
            )
        return {word: values[word] for word in defaults}

    @model_validator(mode="after")
    def _fit_the_extra_calls(self) -> "TreeSettings":
        for name in ("describe", "second_look", "second_look_model"):
            if self.answerer != CLAUDE and getattr(self, name):
                raise ValueError(f"{name}: the answerer {self.answerer} makes no use of it")
        if bool(self.second_look) != (self.second_look_model is not None):
            raise ValueError("second_look_model: goes with a second look, and only with one")
        return self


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

    @classmethod
    def of(cls, context: ClassContext) -> "ClassInfo":
        return cls(name=context.label, module=context.module, parents=context.parents)


class RunInfo(Record):
    """The content of `run.yaml`."""

    left_out = ("models_reported",)

    tool_version: Text
    prompt_version: Text
    settings: Settings
    model: ModelInfo
    frameworks: tuple[FrameworkInfo, ...]
    classes: tuple[ClassInfo, ...]
    answered_by: Text  # the model name as given, or `scripted`
    models_reported: tuple[str, ...] | None = None  # the full names in the replies, if any came
    started: AwareDatetime
    ended: AwareDatetime | None = None  # with `calls`: None until the run ends or stops
    calls: Annotated[int, Field(ge=0)] | None = None
