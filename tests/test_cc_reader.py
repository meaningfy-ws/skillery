"""The model reader of concept-classification: schema files into class contexts and a hash."""

import hashlib
import shutil
import socket
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.linkml_reader import read_model
from classifier.domain.types import ClassContext, ModelError, SlotContext

MODEL = Path(__file__).parent / "fixtures" / "concept_classification" / "model"

HEADER = "id: https://example.org/toy\nname: toy\n"
ONE_CLASS = HEADER + "classes:\n  Shelf: {}\n"

BORROWING_FROM_ABSENT_FILES = (
    HEADER
    + """
default_range: integer
imports:
  - linkml:types
  - ./absent
  - https://example.org/absent-too
slots:
  height:
    is_a: absent_slot
    description: How high the shelf is.
classes:
  Shelf:
    is_a: AbsentParent
    mixins: [AbsentMixin]
    slots: [height, slot_of_absent_file, narrowed_slot]
    attributes:
      colour:
        range: string
    slot_usage:
      narrowed_slot:
        range: date
        description: The day the shelf was built.
"""
)


def _by_label(paths: list[Path]) -> dict[str, ClassContext]:
    return {context.label: context for context in read_model(paths).classes}


def _write(folder: Path, name: str, text: str) -> Path:
    path = folder / name
    path.write_text(text, encoding="utf-8")
    return path


def test_the_folder_gives_every_class_with_its_module():
    assert [(c.module, c.label) for c in read_model([MODEL]).classes] == [
        ("loans", "BookCopy"),
        ("loans", "BookLoan"),
        ("loans", "LoanPeriod"),
        ("loans", "CopyCondition"),
        ("loans", "ReadingRoom"),
        ("people", "LibraryReader"),
        ("people", "YoungReader"),
        ("people", "CardStanding"),
    ]


def test_a_class_has_its_definition_slots_and_parent_names():
    classes = _by_label([MODEL])
    assert classes["ReadingRoom"] == ClassContext(
        label="ReadingRoom",
        definition="A room of the library building where readers sit and read.",
        slots=(SlotContext("seat_count", "integer", "The number of seats in the room."),),
        parents=(),
        module="loans",
    )
    assert classes["YoungReader"].parents == ("LibraryReader",)
    assert classes["CardStanding"].definition is None


def test_a_slot_without_a_range_has_the_default_range():
    slots = {slot.name: slot.range for slot in _by_label([MODEL])["LibraryReader"].slots}
    assert slots["reader_name"] == "string"


def test_a_schema_without_a_default_range_falls_back_to_string(tmp_path):
    text = HEADER + "classes:\n  Shelf:\n    attributes:\n      colour: {}\n"
    shelf = _by_label([_write(tmp_path, "toy.yaml", text)])["Shelf"]
    assert shelf.slots == (SlotContext("colour", "string", None),)


def test_a_usage_in_a_parent_of_the_same_file_narrows_the_slot(tmp_path):
    text = (
        HEADER
        + """
slots:
  height: {}
classes:
  Furniture:
    slot_usage:
      height: {range: integer}
  Shelf:
    is_a: Furniture
    slots: [height]
"""
    )
    shelf = _by_label([_write(tmp_path, "toy.yaml", text)])["Shelf"]
    assert shelf.slots == (SlotContext("height", "integer", None),)


def test_imports_are_not_followed(tmp_path, monkeypatch):
    def no_network(*_args, **_kwargs):
        raise AssertionError("the reader opened a connection")

    monkeypatch.setattr(socket, "socket", no_network)
    path = _write(tmp_path, "toy.yaml", BORROWING_FROM_ABSENT_FILES)
    assert read_model([path]).classes == (
        ClassContext(
            label="Shelf",
            definition=None,
            slots=(
                SlotContext("height", "integer", "How high the shelf is."),
                SlotContext("slot_of_absent_file", "integer", None),
                SlotContext("narrowed_slot", "date", "The day the shelf was built."),
                SlotContext("colour", "string", None),
            ),
            parents=("AbsentParent", "AbsentMixin"),
            module="toy",
        ),
    )


def test_a_folder_gives_only_its_own_files_that_define_a_class(tmp_path):
    kept = _write(tmp_path, "toy.yaml", ONE_CLASS)
    _write(tmp_path, "slots-only.yaml", HEADER + "slots:\n  height: {}\n")
    _write(tmp_path, "settings.yaml", "- not\n- a schema\n")
    (tmp_path / "below").mkdir()
    _write(tmp_path / "below", "deeper.yaml", ONE_CLASS)
    model = read_model([tmp_path])
    assert [c.module for c in model.classes] == ["toy"]
    assert model.sha256 == hashlib.sha256(kept.read_bytes()).hexdigest()


def test_the_hash_is_of_the_contents_in_the_order_of_sorted_paths():
    loans, people = MODEL / "loans.yaml", MODEL / "people.yaml"
    expected = hashlib.sha256(loans.read_bytes() + people.read_bytes()).hexdigest()
    assert read_model([MODEL]).sha256 == expected
    assert read_model([people, loans]).sha256 == expected


def test_a_file_named_twice_is_read_once():
    assert read_model([MODEL, MODEL / "loans.yaml"]) == read_model([MODEL])


def test_a_schema_given_by_two_paths_is_read_once_under_the_first(tmp_path):
    model, links = tmp_path / "model", tmp_path / "links"
    shutil.copytree(MODEL, model)
    links.mkdir()
    link = links / "borrowed.yaml"
    link.symlink_to(model / "loans.yaml")
    dotted = links / ".." / "model" / "people.yaml"

    assert read_model([model, link, dotted]) == read_model([model])
    linked = read_model([link, dotted, model])
    assert linked.files == (dotted, link)
    assert [c.module for c in linked.classes] == ["people"] * 3 + ["borrowed"] * 5


@pytest.mark.parametrize("name", ["loans.yaml", "people.yaml"])
def test_the_hash_changes_with_either_file(tmp_path, name):
    copy = tmp_path / "model"
    shutil.copytree(MODEL, copy)
    before = read_model([copy]).sha256
    with (copy / name).open("a", encoding="utf-8") as file:
        file.write("# changed\n")
    assert read_model([copy]).sha256 != before


@pytest.mark.parametrize(
    "text",
    [
        "",
        "one line of prose",
        "- a\n- list\n",
        "classes: {Shelf: {}}\n",
        ONE_CLASS + "no_such_key: 1\n",
        HEADER + "classes: 3\n",
        HEADER + "classes:\n  Shelf: 3\n",
        HEADER + "classes:\n  Shelf: {}\n  Shelf: {}\n",
        HEADER + "classes: {Shelf: {\n",
        HEADER + "slots:\n  height: {}\n",
    ],
    ids=[
        "empty",
        "prose",
        "list",
        "no-id",
        "unknown-key",
        "classes-a-number",
        "class-a-number",
        "class-twice",
        "broken-yaml",
        "no-class",
    ],
)
def test_a_file_that_is_no_linkml_schema_with_a_class_is_named_in_the_error(tmp_path, text):
    path = _write(tmp_path, "toy.yaml", text)
    with pytest.raises(ModelError, match="toy.yaml"):
        read_model([path])


def test_a_missing_path_is_named_in_the_error(tmp_path):
    with pytest.raises(ModelError, match="nowhere"):
        read_model([tmp_path / "nowhere"])


def test_a_folder_without_a_class_is_named_in_the_error(tmp_path):
    _write(tmp_path, "slots-only.yaml", HEADER + "slots:\n  height: {}\n")
    with pytest.raises(ModelError, match=tmp_path.name):
        read_model([tmp_path])
