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
    except (OSError, ValueError, yaml.YAMLError) as error:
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
            named = [entry_name(index + 1, fields.get("class"), fields.get("framework"))]
            where = tuple(rest)
    message = details["msg"]
    if details["type"] == NOT_A_TEXT:  # YAML reads an unquoted 1.0 as a number
        message += f", not {details['input']!r}: put it in quotes"
    return ": ".join([*named, *map(str, where), message])
