"""Reads the gold file of a project."""

from pathlib import Path

import yaml
from linkml_runtime.utils.yamlutils import DupCheckYamlLoader
from pydantic import ValidationError
from pydantic_core import ErrorDetails

from classifier.domain.types import ClassifierError
from classifier.services.gold import GoldSet, entry_name

ENTRIES = "entries"
NOT_A_TEXT = "string_type"  # the type pydantic gives to a value that is no text


class GoldFileError(ClassifierError):
    """The gold file cannot be read; the message names the file and the entry."""


def read_gold(path: Path) -> GoldSet:
    try:
        raw = yaml.load(path.read_bytes(), DupCheckYamlLoader)
    except (OSError, TypeError, ValueError, yaml.YAMLError) as error:  # TypeError: a list as a key
        raise GoldFileError(f"{path}: {error}") from error
    try:
        return GoldSet.model_validate(raw)
    except ValidationError as error:
        problems = "; ".join(_problem(raw, details) for details in error.errors())
        raise GoldFileError(f"{path}: {problems}") from error


def _problem(raw: object, details: ErrorDetails) -> str:
    where, named = details["loc"], []
    match where:
        case (section, int(index), *rest) if section == ENTRIES and isinstance(raw, dict):
            entry = raw[ENTRIES][index]
            fields = entry if isinstance(entry, dict) else {}
            label, framework = (_short(fields.get(name)) for name in ("class", "framework"))
            named = [entry_name(index + 1, label, framework)]
            where = tuple(rest)
    message, given = details["msg"], details["input"]
    if details["type"] == NOT_A_TEXT:
        if isinstance(given, (dict, list)):
            message += f", not {_short(given)}"
        else:  # YAML reads an unquoted 1.0 as a number
            message += f", not {given!r}: put it in quotes"
    return ": ".join([*named, *map(str, where), message])


def _short(given: object) -> object:
    """A list or a mapping by its kind only: with nested aliases its text may be endless."""
    if isinstance(given, list):
        return "a list"
    return "a mapping" if isinstance(given, dict) else given
