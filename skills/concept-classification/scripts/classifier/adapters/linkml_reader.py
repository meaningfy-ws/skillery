"""Read the classes of a model, one or more LinkML schema files, into class contexts. Read-only."""

import hashlib
from collections.abc import Iterable
from dataclasses import dataclass
from operator import itemgetter
from pathlib import Path

import yaml
from linkml_runtime.linkml_model.meta import ClassDefinition, SchemaDefinition, SlotDefinition
from linkml_runtime.utils.schemaview import SchemaView
from linkml_runtime.utils.yamlutils import DupCheckYamlLoader

from classifier.domain.types import ClassContext, ModelError, SlotContext

LINKML_DEFAULT_RANGE = "string"


@dataclass(frozen=True)
class Model:
    classes: tuple[ClassContext, ...]
    files: tuple[Path, ...]  # the schema files read, sorted, each as first given: no link resolved
    sha256: str  # of the files' contents, in that order


@dataclass(frozen=True)
class _Module:
    content: bytes
    schema: SchemaDefinition


def read_model(paths: Iterable[Path]) -> Model:
    """Read schema files, and folders of which each `*.yaml` that defines a class is taken.

    A schema given by two paths counts once, under the first.
    """
    modules: dict[Path, tuple[Path, _Module]] = {}  # by the real place of the file
    for path in paths:
        for file, module in _modules_at(path).items():
            modules.setdefault(file.resolve(), (file, module))
    ordered = sorted(modules.values(), key=itemgetter(0))
    return Model(
        classes=tuple(c for path, module in ordered for c in _contexts(module.schema, path.stem)),
        files=tuple(path for path, _ in ordered),
        sha256=hashlib.sha256(b"".join(module.content for _, module in ordered)).hexdigest(),
    )


def _modules_at(path: Path) -> dict[Path, _Module]:
    if not path.exists():
        raise ModelError(f"{path}: no such file or folder")
    files = sorted(path.glob("*.yaml")) if path.is_dir() else [path]
    modules = {file.absolute(): module for file in files if (module := _read_module(file))}
    if not modules:
        raise ModelError(f"{path}: no LinkML class is defined here")
    return modules


def _read_module(file: Path) -> _Module | None:
    """The schema in the file; None when the file defines no class."""
    content = file.read_bytes()
    try:
        data = yaml.load(content, DupCheckYamlLoader)
        if not isinstance(data, dict) or not data.get("classes"):
            return None
        return _Module(content, SchemaDefinition(**data))
    except (yaml.YAMLError, AttributeError, KeyError, TypeError, ValueError) as error:
        raise ModelError(f"{file}: not a LinkML schema: {error}") from error


def _contexts(schema: SchemaDefinition, module: str) -> list[ClassContext]:
    own_classes = list(schema.classes.values())
    view = _view_without_imports(schema)
    return [
        ClassContext(
            label=str(cls.name),
            definition=(cls.description or "").strip() or None,
            slots=tuple(
                _slot_context(view.induced_slot(name, cls.name))
                for name in [*cls.slots, *cls.attributes]
            ),
            parents=tuple(map(str, _parents(cls))),
            module=module,
        )
        for cls in own_classes
    ]


def _slot_context(slot: SlotDefinition) -> SlotContext:
    return SlotContext(str(slot.name), str(slot.range or LINKML_DEFAULT_RANGE), slot.description)


def _view_without_imports(schema: SchemaDefinition) -> SchemaView:
    """A view that opens no other file: each name defined elsewhere gets an empty definition."""
    schema.imports = []
    for cls in list(schema.classes.values()):
        for name in _parents(cls):
            schema.classes.setdefault(name, ClassDefinition(name))
        for name in cls.slots:
            schema.slots.setdefault(name, SlotDefinition(name))
    for slot in list(schema.slots.values()):
        for name in _parents(slot):
            schema.slots.setdefault(name, SlotDefinition(name))
    return SchemaView(schema)


def _parents(element: ClassDefinition | SlotDefinition) -> list[str]:
    return [*([element.is_a] if element.is_a else []), *element.mixins]
