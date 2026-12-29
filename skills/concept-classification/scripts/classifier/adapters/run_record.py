"""The folder of a run: its description, every answer as it comes, and the results."""

import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Literal, TypeVar

import yaml
from pydantic import TypeAdapter, ValidationError

from classifier.adapters.files import write_files
from classifier.domain.results import ResultLine
from classifier.domain.settings import Mode, RunInfo
from classifier.domain.types import ClassifierError, Confidence

RUN_NAME = "run.yaml"
ANSWERS_NAME = "answers.jsonl"
RESULTS_NAME = "results.jsonl"

NO_FOLDER_NAMES = ("", ".", "..")
SEPARATORS = frozenset("/\\")

# One field: its name in Python, where `class` is taken, and in JSON.
LABEL = "label"
CLASS = "class"
FIRST = "first"  # the field that holds a result within a result

Line = TypeVar("Line")


class RecordError(ClassifierError):
    """The folder of a run cannot be made or read; the message names the folder or the file."""


@dataclass(frozen=True)
class RecordedAnswer:
    """The answer to one question or tag in the mode `walk`."""

    id: str
    choice: str
    confidence: Confidence
    reason: str


@dataclass(frozen=True)
class AnswerLine:
    """One line of `answers.jsonl`: one call."""

    key: str
    label: str  # of the class
    module: str
    framework: str
    framework_version: str
    mode: Mode
    run: int
    look: Literal[1, 2]  # 2: a second look
    model: str
    answers: tuple[RecordedAnswer, ...]


ANSWER_LINE = TypeAdapter(AnswerLine)
RESULT_LINE = TypeAdapter(ResultLine)


def default_folder(first_model: Path, name: str, day: date) -> Path:
    """The folder of a run when none is given: beside the first model file, or in its folder."""
    if name in NO_FOLDER_NAMES or SEPARATORS & set(name):
        raise RecordError(f"--name '{name}' is not the name of one folder")
    beside = first_model if first_model.is_dir() else first_model.parent
    return beside / "classification" / "runs" / f"{day.isoformat()}-{name}"


class RunRecord:
    """The files of one run, in a folder that exists; `create` makes a new one."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self._mended = False

    @classmethod
    def create(cls, folder: Path) -> "RunRecord":
        folder.parent.mkdir(parents=True, exist_ok=True)
        try:
            folder.mkdir()  # fails on a link too, and for the second of two starts
        except FileExistsError as error:
            raise RecordError(f"the run folder {folder} exists; choose another name") from error
        (folder / ANSWERS_NAME).touch()
        return cls(folder)

    def write_info(self, info: RunInfo) -> None:
        content = yaml.safe_dump(info.model_dump(mode="json"), sort_keys=False, allow_unicode=True)
        write_files(self.folder, {RUN_NAME: content})

    def read_info(self) -> RunInfo:
        path = self.folder / RUN_NAME
        try:
            return RunInfo.model_validate(yaml.safe_load(path.read_bytes()))
        except ValidationError as error:  # before ValueError, which it is too
            raise RecordError(f"{path}: {_problems(error)}") from error
        except (OSError, ValueError, yaml.YAMLError) as error:
            raise RecordError(f"{path}: {error}") from error

    def append_answer(self, line: AnswerLine) -> None:
        """Add the line and hand it to the system at once, so that a stopped run keeps it."""
        if not self._mended:
            self._mend_answers()
        with (self.folder / ANSWERS_NAME).open("ab") as file:
            file.write(_json_line(line).encode())

    def read_answers(self) -> list[AnswerLine]:
        """The answers recorded; a last line that was cut is left out."""
        path = self.folder / ANSWERS_NAME
        return _parse(path, _without_cut_line(path.read_bytes()), ANSWER_LINE)

    def write_results(
        self, lines: Sequence[ResultLine], reports: Mapping[str, str] | None = None
    ) -> None:
        """Write the results and the reports, by file name: all of them or none."""
        results = {RESULTS_NAME: "".join(map(_json_line, lines))}
        write_files(self.folder, {**results, **(reports or {})})

    def read_results(self) -> list[ResultLine]:
        path = self.folder / RESULTS_NAME
        if not path.exists():
            raise RecordError(f"{self.folder}: the run is not finished: it has no {RESULTS_NAME}")
        return _parse(path, _lines(path.read_bytes()), RESULT_LINE)

    def _mend_answers(self) -> None:
        """Take a cut last line away, so that the next one starts on a line of its own."""
        path = self.folder / ANSWERS_NAME
        kept = b"\n".join(_without_cut_line(path.read_bytes()))
        with path.open("r+b") as file:
            file.truncate(len(kept))
            file.seek(len(kept))
            file.write(b"\n" if kept else b"")
        self._mended = True


def _lines(content: bytes) -> list[bytes]:
    lines = content.split(b"\n")  # not `splitlines`: a text may hold other line ends
    return lines if lines[-1] else lines[:-1]


def _without_cut_line(content: bytes) -> list[bytes]:
    lines = _lines(content)
    try:
        json.loads(lines[-1] if lines else b"{}")
    except ValueError:
        return lines[:-1]
    return lines


def _json_line(line: AnswerLine | ResultLine) -> str:
    return json.dumps(_renamed(asdict(line), LABEL, CLASS), ensure_ascii=False) + "\n"


def _parse(path: Path, lines: Sequence[bytes], adapter: TypeAdapter[Line]) -> list[Line]:
    parsed = []
    for number, line in enumerate(lines, start=1):
        try:
            parsed.append(adapter.validate_python(_renamed(json.loads(line), CLASS, LABEL)))
        except ValidationError as error:  # before ValueError, which it is too
            raise RecordError(f"{path}: line {number}: {_problems(error)}") from error
        except ValueError as error:
            raise RecordError(f"{path}: line {number}: {error}") from error
    return parsed


def _renamed(data: object, old: str, new: str) -> object:
    """The content of a line, and of the result within it, with one field renamed."""
    if not isinstance(data, dict):
        return data
    return {
        new if name == old else name: _renamed(value, old, new) if name == FIRST else value
        for name, value in data.items()
    }


def _problems(error: ValidationError) -> str:
    return "; ".join(
        ": ".join([*filter(None, [".".join(map(str, details["loc"]))]), details["msg"]])
        for details in error.errors()
    )
