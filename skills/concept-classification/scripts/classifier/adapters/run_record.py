"""The folder of a run: its description, every answer as it comes, and the results."""

import json
import os
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict
from datetime import date
from pathlib import Path
from threading import Lock
from typing import TypeVar

import yaml
from pydantic import TypeAdapter, ValidationError

from classifier.adapters.files import write_files
from classifier.domain.results import AnswerLine, DescriptionLine, ResultLine, TreeLine
from classifier.domain.settings import BandLimits, ClassInfo, RunInfo
from classifier.domain.types import ClassifierError

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None

RUN_NAME = "run.yaml"
ANSWERS_NAME = "answers.jsonl"
DESCRIPTIONS_NAME = "descriptions.jsonl"  # only in a run with the setting `describe`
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


ANSWER_LINE = TypeAdapter(AnswerLine)
TREE_LINE = TypeAdapter(TreeLine)
DESCRIPTION_LINE = TypeAdapter(DescriptionLine)
RESULT_LINE = TypeAdapter(ResultLine)


def default_folder(first_model: Path, name: str, day: date) -> Path:
    """The folder of a run when none is given: beside the first model file, or in its folder."""
    if name in NO_FOLDER_NAMES or SEPARATORS & set(name):
        raise RecordError(f"--name '{name}' is not the name of one folder")
    beside = first_model if first_model.is_dir() else first_model.parent
    return beside / "classification" / "runs" / f"{day.isoformat()}-{name}"


def refuse_taken(folder: Path) -> None:
    """Raise when `RunRecord.create` could not make the folder; nothing is made."""
    if os.path.lexists(folder):  # a dangling link too
        raise RecordError(_taken(folder))
    above = next(parent for parent in folder.parents if os.path.lexists(parent))
    if not above.is_dir():
        raise RecordError(f"the run folder {folder} cannot be made: {above} is no folder")


def _taken(folder: Path) -> str:
    return f"the run folder {folder} exists; choose another name, or go on with it by --resume"


class RunRecord:
    """The files of one run, in a folder that exists; `create` makes a new one."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self._answers = _LineFile(folder / ANSWERS_NAME)
        self._descriptions = _LineFile(folder / DESCRIPTIONS_NAME)

    @classmethod
    def create(cls, folder: Path) -> "RunRecord":
        folder.parent.mkdir(parents=True, exist_ok=True)
        try:
            folder.mkdir()  # fails on a link too, and for the second of two starts
        except FileExistsError as error:
            raise RecordError(_taken(folder)) from error
        (folder / ANSWERS_NAME).touch()
        return cls(folder)

    @contextmanager
    def locked(self) -> Iterator[None]:
        """Keep every other command from writing the run; refused when one is at it.

        The system frees the lock when the process dies. Without `fcntl` there is no lock.
        """
        path = self.folder / ANSWERS_NAME
        if path.is_symlink() or not path.is_file():  # a link would lead the answers elsewhere
            raise RecordError(f"{self.folder} is no run folder: it has no file {ANSWERS_NAME}")
        beside = self.folder / DESCRIPTIONS_NAME
        if os.path.lexists(beside) and (beside.is_symlink() or not beside.is_file()):
            raise RecordError(f"{beside} is a link or no file; make a new run")
        with path.open("r+b") as file:  # some file systems lock only what may be written
            if fcntl:
                try:
                    # not `lockf`: that lock ends when any handle on the file is closed
                    fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError as error:
                    raise RecordError(f"{self.folder}: another command is at this run") from error
            yield

    def write_info(self, info: RunInfo) -> None:
        write_files(self.folder, {RUN_NAME: _info_text(info)})

    def read_info(self) -> RunInfo:
        path = self.folder / RUN_NAME
        try:
            return RunInfo.model_validate(yaml.safe_load(path.read_bytes()))
        except ValidationError as error:  # before ValueError, which it is too
            raise RecordError(f"{path}: {problems(error)}") from error
        except (OSError, ValueError, yaml.YAMLError) as error:
            raise RecordError(f"{path}: {error}") from error

    def append_answer(self, line: AnswerLine | TreeLine) -> None:
        """Add the line and hand it to the system at once, so that a stopped run keeps it.

        Several threads may call it, on one record.
        """
        self._answers.append(line)

    def append_description(self, line: DescriptionLine) -> None:
        """The same for the description of a class; the first one makes the file."""
        (self.folder / DESCRIPTIONS_NAME).touch()
        self._descriptions.append(line)

    def read_descriptions(self, classes: Sequence[ClassInfo]) -> list[DescriptionLine]:
        """The lines in the order of the classes; refused when one is of no such class, or twice."""
        path = self.folder / DESCRIPTIONS_NAME
        order = [(about.name, about.module) for about in classes]
        lines = {}
        for line in _parse(path, self._description_lines(), DESCRIPTION_LINE):
            if line.key in lines or line.key not in order:
                raise RecordError(
                    f"{path}: it describes class '{line.label}' of '{line.module}' twice, or "
                    f"{RUN_NAME} does not name it; make a new run"
                )
            lines[line.key] = line
        return [lines[key] for key in order if key in lines]

    def count_descriptions(self) -> int:
        return len(self._description_lines())

    def _description_lines(self) -> list[bytes]:
        is_there = (self.folder / DESCRIPTIONS_NAME).exists()
        return self._descriptions.whole_lines() if is_there else []

    def read_answers(self) -> list[AnswerLine]:
        """The answers recorded in the mode `walk`; a last line that was cut is left out."""
        return self._read_calls(ANSWER_LINE)

    def read_tree_answers(self) -> list[TreeLine]:
        """The same for the modes `tree` and `question`."""
        return self._read_calls(TREE_LINE)

    def _read_calls(self, adapter: TypeAdapter[Line]) -> list[Line]:
        return _parse(self.folder / ANSWERS_NAME, self._answers.whole_lines(), adapter)

    def count_answers(self) -> int:
        """The calls recorded, in any mode."""
        return len(self._answers.whole_lines())

    def write_results(
        self,
        lines: Sequence[ResultLine],
        reports: Mapping[str, str] | None = None,
        info: RunInfo | None = None,
    ) -> None:
        """Write the results, the reports by file name and a changed `info`: all or none."""
        texts = {RESULTS_NAME: "".join(map(_json_line, lines)), **(reports or {})}
        if info:
            texts[RUN_NAME] = _info_text(info)
        write_files(self.folder, texts)

    def read_results(self) -> list[ResultLine]:
        path = self.folder / RESULTS_NAME
        if not path.exists():
            raise RecordError(f"{self.folder}: the run is not finished: it has no {RESULTS_NAME}")
        return _parse(path, _lines(path.read_bytes()), RESULT_LINE)


class _LineFile:
    """A file that gets one line at a time, from several threads; its last line may be cut."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._lock = Lock()  # guards the end of the file
        self._mended = False  # whether the file is known to end with a whole line

    def append(self, line: AnswerLine | TreeLine | DescriptionLine) -> None:
        content = _json_line(line).encode()
        with self._lock:
            if not self._mended:
                self._mend()
            self._mended = False  # a write that fails may leave a part of the line
            with self._path.open("ab") as file:
                file.write(content)
            self._mended = True

    def whole_lines(self) -> list[bytes]:
        return _without_cut_line(self._path.read_bytes())

    def _mend(self) -> None:
        """Take a cut last line away, so that the next one starts on a line of its own."""
        kept = b"\n".join(self.whole_lines())
        with self._path.open("r+b") as file:
            file.truncate(len(kept))
            file.seek(len(kept))
            file.write(b"\n" if kept else b"")


def _lines(content: bytes) -> list[bytes]:
    lines = content.split(b"\n")  # not `splitlines`: a text may hold other line ends
    return lines if lines[-1] else lines[:-1]


def _without_cut_line(content: bytes) -> list[bytes]:
    lines = _lines(content)
    try:
        json.loads(lines[-1] if lines else b"{}")
    except ValueError:
        return lines[:-1]
    except RecursionError:  # not known to be cut: kept, and named when it is read
        return lines
    return lines


def _json_line(line: AnswerLine | TreeLine | DescriptionLine | ResultLine) -> str:
    return json.dumps(_renamed(asdict(line), LABEL, CLASS), ensure_ascii=False) + "\n"


def _parse(path: Path, lines: Sequence[bytes], adapter: TypeAdapter[Line]) -> list[Line]:
    parsed = []
    for number, line in enumerate(lines, start=1):
        try:
            data = json.loads(line)
            json.dumps(data, ensure_ascii=False).encode()  # fails on what no report could hold
            parsed.append(adapter.validate_python(_renamed(data, CLASS, LABEL)))
        except ValidationError as error:  # before ValueError, which it is too
            raise RecordError(f"{path}: line {number}: {problems(error)}") from error
        except (ValueError, RecursionError) as error:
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


def _info_text(info: RunInfo) -> str:
    return yaml.safe_dump(info.model_dump(mode="json"), sort_keys=False, allow_unicode=True)


def problems(error: ValidationError) -> str:
    """Each problem with the field it is in."""
    return "; ".join(
        ": ".join([*filter(None, [_place(details["loc"])]), details["msg"]])
        for details in error.errors()
    )


def _place(loc: tuple[int | str, ...]) -> str:
    """The place of a problem, a band limit by its name: pydantic may give its position."""
    match loc:
        case (*outer, "band_limits", int(at)) if at < len(BandLimits._fields):
            loc = (*outer, "band_limits", BandLimits._fields[at])
    return ".".join(map(str, loc))
