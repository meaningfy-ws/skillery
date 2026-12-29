"""Answerers that read their answers from a YAML file: for tests and demos, they call no model.

The file maps a class name to its answers by question id or tag id. For the mode `walk`:

    BookCopy:
      "1.1": {choice: "No", confidence: high, reason: "A copy is one thing."}

For the mode `tree`, an answer holds one word for a question of Yes and No, else one word for each
option by its position. It counts for every run, or stands in a list with one answer per run:

    BookCopy:
      "1.1": {word: "no", reason: "A copy is one thing."}
      "1.2": {words: {1: "probably yes", 2: "no"}, reason: "It lasts."}
      "1.3": [{word: "yes", reason: "It is lent."}, {word: "no", reason: "It is shelved."}]
"""

from hashlib import sha256
from pathlib import Path
from typing import Annotated, TypeVar

import yaml
from linkml_runtime.utils.yamlutils import DupCheckYamlLoader
from pydantic import BeforeValidator, Discriminator, Tag, TypeAdapter, ValidationError
from pydantic_core import ErrorDetails

from classifier.domain.framework import Node
from classifier.domain.types import (
    CANNOT_TELL,
    Answer,
    Ask,
    ClassContext,
    FatalAnswererError,
    TreeAnswer,
    TreeAsk,
    TreeCall,
    read_words,
    takes_one_word,
)

LEVELS = ("class", "question")
NOT_A_TEXT = "string_type"  # the type pydantic gives to a value that is no text
ONE = "answer"
PER_RUN = "answers by run"

Script = TypeVar("Script")


class ScriptError(FatalAnswererError):
    """The file of answers is wrong, or lacks an answer: the set-up must be mended."""


def _no_boolean(given: object) -> object:
    if isinstance(given, bool):  # YAML reads an unquoted yes as true
        raise ValueError(f"a word is expected, not {given!r}: put it in quotes")
    return given


def _position(given: object) -> object:
    is_number = isinstance(given, int) and not isinstance(given, bool)
    return str(given) if is_number else given


Word = Annotated[object, BeforeValidator(_no_boolean)]  # whatever a model may reply
Position = Annotated[str, BeforeValidator(_position)]


class TreeReply(Node):
    """One scripted answer; it has `word` or `words`, as its question needs."""

    word: Word = None
    words: dict[Position, Word] | None = None
    reason: str


TreeReplies = Annotated[
    Annotated[TreeReply, Tag(ONE)] | Annotated[list[TreeReply], Tag(PER_RUN)],
    Discriminator(lambda given: PER_RUN if isinstance(given, list) else ONE),
]

SCRIPT = TypeAdapter(dict[str, dict[str, Answer]])
TREE_SCRIPT = TypeAdapter(dict[str, dict[str, TreeReplies]])


class ScriptedAnswerer:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._answers, self.sha256 = _read(path, SCRIPT)

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        where = _where(self._path, context, ask.question_id)
        answer = self._answers.get(context.label, {}).get(ask.question_id)
        if answer is None:
            raise ScriptError(f"{where}: no scripted answer")
        if answer.choice not in (*ask.options, CANNOT_TELL):
            raise ScriptError(f"{where}: '{answer.choice}' is not one of {', '.join(ask.options)}")
        return answer


class ScriptedTreeAnswerer:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._answers, self.sha256 = _read(path, TREE_SCRIPT)

    def answer_tree(self, call: TreeCall, context: ClassContext) -> tuple[TreeAnswer, ...]:
        return tuple(self._answer(ask, call, context) for ask in call.asks)

    def _answer(self, ask: TreeAsk, call: TreeCall, context: ClassContext) -> TreeAnswer:
        where = _where(self._path, context, ask.question_id)
        reply = self._answers.get(context.label, {}).get(ask.question_id)
        if isinstance(reply, list):
            where = f"{where}: run {call.run}"
            reply = reply[call.run] if call.run < len(reply) else None
        if reply is None:
            raise ScriptError(f"{where}: no scripted answer")
        one = takes_one_word(ask.options)
        if reply.model_fields_set != {"word" if one else "words", "reason"}:
            needed = "`word`" if one else "`words`, one for each option"
            raise ScriptError(f"{where}: the question needs {needed}")
        given = reply.word if one else reply.words
        return TreeAnswer(ask.question_id, read_words(given, ask.options, call.scale), reply.reason)


def _where(path: Path, context: ClassContext, question_id: str) -> str:
    return f"{path}: class '{context.label}': question '{question_id}'"


def _read(path: Path, script: TypeAdapter[Script]) -> tuple[Script, str]:
    """The answers, and the SHA-256 of the bytes they were read from."""
    try:
        content = path.read_bytes()
        answers = script.validate_python(yaml.load(content, DupCheckYamlLoader))
        return answers, sha256(content).hexdigest()
    except ValidationError as error:  # before ValueError, which it is too
        problems = "; ".join(_problem(details) for details in error.errors())
        raise ScriptError(f"{path}: {problems}") from error
    except (OSError, TypeError, ValueError, yaml.YAMLError) as error:  # TypeError: a list as a key
        raise ScriptError(f"{path}: {error}") from error


def _problem(details: ErrorDetails) -> str:
    where = details["loc"]
    named = [f"{level} '{part}'" for level, part in zip(LEVELS, where, strict=False)]
    message = details["msg"]
    if details["type"] == NOT_A_TEXT:  # YAML reads an unquoted Yes as true, and 1.1 as a number
        message += f", not {details['input']!r}: put it in quotes"
    return ": ".join([*named, *map(str, where[len(LEVELS) :]), message])
