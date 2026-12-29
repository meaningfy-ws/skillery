"""An answerer that reads its answers from a YAML file: for tests and demos, it calls no model.

The file maps a class name to its answers by question id or tag id:

    BookCopy:
      "1.1": {choice: "No", confidence: high, reason: "A copy is one thing."}
"""

from hashlib import sha256
from pathlib import Path

import yaml
from linkml_runtime.utils.yamlutils import DupCheckYamlLoader
from pydantic import TypeAdapter, ValidationError
from pydantic_core import ErrorDetails

from classifier.domain.types import CANNOT_TELL, Answer, Ask, ClassContext, FatalAnswererError

SCRIPT = TypeAdapter(dict[str, dict[str, Answer]])
LEVELS = ("class", "question")
NOT_A_TEXT = "string_type"  # the type pydantic gives to a value that is no text


class ScriptError(FatalAnswererError):
    """The file of answers is wrong, or lacks an answer: the set-up must be mended."""


class ScriptedAnswerer:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._answers, self.sha256 = _read(path)

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        where = f"{self._path}: class '{context.label}': question '{ask.question_id}'"
        answer = self._answers.get(context.label, {}).get(ask.question_id)
        if answer is None:
            raise ScriptError(f"{where}: no scripted answer")
        if answer.choice not in (*ask.options, CANNOT_TELL):
            raise ScriptError(f"{where}: '{answer.choice}' is not one of {', '.join(ask.options)}")
        return answer


def _read(path: Path) -> tuple[dict[str, dict[str, Answer]], str]:
    """The answers, and the SHA-256 of the bytes they were read from."""
    try:
        content = path.read_bytes()
        answers = SCRIPT.validate_python(yaml.load(content, DupCheckYamlLoader))
        return answers, sha256(content).hexdigest()
    except ValidationError as error:  # before ValueError, which it is too
        problems = "; ".join(_problem(details) for details in error.errors())
        raise ScriptError(f"{path}: {problems}") from error
    except (OSError, ValueError, yaml.YAMLError) as error:
        raise ScriptError(f"{path}: {error}") from error


def _problem(details: ErrorDetails) -> str:
    where = details["loc"]
    named = [f"{level} '{part}'" for level, part in zip(LEVELS, where, strict=False)]
    message = details["msg"]
    if details["type"] == NOT_A_TEXT:  # YAML reads an unquoted Yes as true, and 1.1 as a number
        message += f", not {details['input']!r}: put it in quotes"
    return ": ".join([*named, *map(str, where[len(LEVELS) :]), message])
