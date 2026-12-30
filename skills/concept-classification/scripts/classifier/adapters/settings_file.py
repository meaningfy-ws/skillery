"""Reads the settings of the modes `tree` and `question` that a user gives in a YAML file."""

from collections.abc import Collection, Mapping
from pathlib import Path
from typing import TypeVar

import yaml
from linkml_runtime.utils.yamlutils import DupCheckYamlLoader
from pydantic import ValidationError

from classifier.adapters.gold_file import GoldFileError, read_gold
from classifier.adapters.run_record import problems
from classifier.domain.settings import TreeSettings, WalkSettings
from classifier.domain.types import ClassifierError

SCALE_VALUES = "scale_values"
CALIBRATED_FROM = "calibrated_from"
RESCORE_NAMES = (SCALE_VALUES, "band_limits", CALIBRATED_FROM)
SECOND_LOOK_NAMES = ("second_look", "second_look_model")
DESCRIBE = "describe"
RUN_NAMES = (
    *("scale", "runs", "seed", "model", "jobs", DESCRIBE),
    *SECOND_LOOK_NAMES,
    *RESCORE_NAMES,
)

Checked = TypeVar("Checked", TreeSettings, WalkSettings)


class SettingsFileError(ClassifierError):
    """The settings cannot be used; the message names the file and the setting."""


def read_settings(path: Path, names: Collection[str]) -> dict[str, object]:
    """The settings of the file, which may hold these names only.

    `calibrated_from` starts from the folder of the file and must name a gold file.
    """
    try:
        raw = yaml.load(path.read_bytes(), DupCheckYamlLoader)
    except (OSError, TypeError, ValueError, yaml.YAMLError) as error:  # TypeError: a list as a key
        raise SettingsFileError(f"{path}: {error}") from error
    if not isinstance(raw, dict):
        raise SettingsFileError(f"{path}: needs a name and a value for each setting")
    refused = [str(name) for name in raw if name not in names]
    if refused:
        raise SettingsFileError(
            f"{path}: cannot be set here: {', '.join(refused)}; the settings are: "
            f"{', '.join(names)}"
        )
    words = raw.get(SCALE_VALUES)
    if isinstance(words, dict) and any(isinstance(word, bool) for word in words):
        raise SettingsFileError(
            f'{path}: {SCALE_VALUES}: put "yes" and "no" in quotes: YAML reads them bare as '
            "true and false"
        )
    gold = raw.get(CALIBRATED_FROM)
    if gold is None:
        return raw
    if not isinstance(gold, str):
        raise SettingsFileError(f"{path}: {CALIBRATED_FROM}: needs the path of a gold file")
    place = path.absolute().parent / gold
    try:
        read_gold(place)
    except GoldFileError as error:
        raise SettingsFileError(f"{path}: {CALIBRATED_FROM}: {error}") from error
    return {**raw, CALIBRATED_FROM: str(place)}


def checked_settings(
    kind: type[Checked], path: Path | None, values: Mapping[str, object]
) -> Checked:
    """The settings of a mode from their values; `path` is the file some of them come from."""
    try:
        return kind.model_validate(values)
    except ValidationError as error:
        where = f"{path}: " if path else ""
        raise SettingsFileError(f"{where}{problems(error)}") from error
