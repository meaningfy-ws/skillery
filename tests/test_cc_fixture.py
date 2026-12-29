"""The invented fixture model of the concept-classification tests: a lending library."""

from pathlib import Path

import pytest
from linkml_runtime.utils.schemaview import SchemaView

MODEL = Path(__file__).parent / "fixtures" / "concept_classification" / "model"
FILES = ("loans.yaml", "people.yaml")
CLASS_COUNT = 8


def _view(name: str) -> SchemaView:
    return SchemaView(str(MODEL / name))


def _classes() -> list:
    return [cls for name in FILES for cls in _view(name).all_classes().values()]


def test_the_model_folder_holds_only_the_two_schemas():
    assert sorted(path.name for path in MODEL.iterdir()) == sorted(FILES)


@pytest.mark.parametrize("name", FILES)
def test_each_schema_stands_alone_and_says_it_is_invented(name):
    schema = _view(name).schema
    assert "invented" in schema.description
    assert [str(imported) for imported in schema.imports] == ["linkml:types"]


def test_the_two_schemas_hold_eight_distinct_classes():
    names = [cls.name for cls in _classes()]
    assert len(names) == CLASS_COUNT
    assert len(set(names)) == CLASS_COUNT


def test_one_class_has_an_empty_definition():
    assert len([cls for cls in _classes() if not (cls.description or "").strip()]) == 1


def test_one_class_has_a_parent_in_its_own_file():
    children = [
        (cls, view) for view in map(_view, FILES) for cls in view.all_classes().values() if cls.is_a
    ]
    assert len(children) == 1
    child, view = children[0]
    assert child.is_a in view.all_classes()


@pytest.mark.parametrize("name", FILES)
def test_each_slot_has_a_definition_and_a_known_range(name):
    view = _view(name)
    ranges = set(view.all_classes()) | set(view.all_types())
    slots = view.all_slots().values()
    assert slots
    assert [slot.name for slot in slots if not slot.description] == []
    default = view.schema.default_range
    assert [slot.name for slot in slots if (slot.range or default) not in ranges] == []
