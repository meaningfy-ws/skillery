"""The settings of a run, and what the run records of itself."""

from pathlib import Path
from typing import Annotated, Literal

from pydantic import AfterValidator, AwareDatetime, ConfigDict, Field

from classifier.domain.framework import Node, Text

Mode = Literal["walk"]

WALK_PROMPT = "walk-1"  # the version of the text a question of the walk is asked with


def _absolute(path: str) -> str:
    if not Path(path).is_absolute():
        raise ValueError("needs an absolute path")
    return path


AbsolutePath = Annotated[str, AfterValidator(_absolute)]


class Record(Node):
    model_config = ConfigDict(frozen=True)


class Settings(Record):
    """What the user chose for a run, besides the frameworks and the classes."""

    mode: Mode
    runs: Literal[1] = 1  # the walk asks each question once
    seed: int = 0
    answerer: Literal["scripted"]
    answers: AbsolutePath
    answers_sha256: Text  # of the file's content: it may be edited between two runs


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
