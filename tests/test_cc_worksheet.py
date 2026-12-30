"""The worksheet of concept-classification: a random draw of classes for a person to label."""

import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.framework_files import load_frameworks
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.worksheet_file import worksheet_text
from classifier.domain.framework import Category, Framework, Tag, TagSet
from classifier.domain.types import ClassContext, SlotContext
from classifier.entrypoints import cli
from classifier.services.worksheet import draw

MODEL = Path(__file__).parent / "fixtures" / "concept_classification" / "model"
CLASSES = read_model([MODEL]).classes
D3 = load_frameworks(["d3"])[0]
SEEDS = range(60)


def _classes(**modules: int) -> list[ClassContext]:
    """So many classes in each module, named alike in all of them."""
    return [
        ClassContext(f"Class{number}", None, (), (), module)
        for module, count in modules.items()
        for number in range(count)
    ]


def _command(out: Path, *more: str, model: Path = MODEL) -> list[str]:
    return ["worksheet", str(model), "--framework", "d3", "--out", str(out), *more]


def _content(folder: Path) -> dict[str, bytes | None]:
    return {
        str(path.relative_to(folder)): path.read_bytes() if path.is_file() else None
        for path in folder.rglob("*")
    }


@pytest.mark.parametrize("seed", range(5))
def test_the_draw_takes_every_module_and_follows_the_seed(seed):
    drawn = draw(CLASSES, 4, seed)
    assert len(set(drawn)) == 4
    assert {context.module for context in drawn} == {"loans", "people"}
    assert draw(CLASSES, 4, seed) == drawn


def test_a_size_above_the_model_draws_each_class_once():
    drawn = draw(CLASSES, 20, 0)
    assert len(drawn) == len(CLASSES)
    assert set(drawn) == set(CLASSES)


def test_with_more_modules_than_the_size_the_modules_are_drawn_too():
    draws = [draw(_classes(a=1, b=1, c=9), 2, seed) for seed in SEEDS]
    pairs = {frozenset(context.module for context in drawn) for drawn in draws}
    assert pairs == {frozenset("ab"), frozenset("ac"), frozenset("bc")}


def test_the_forced_pick_of_a_module_stands_anywhere_on_the_sheet():
    draws = [draw(_classes(a=9, b=1), 4, seed) for seed in SEEDS]
    places = {[context.module for context in drawn].index("b") for drawn in draws}
    assert places == {0, 1, 2, 3}


def test_the_sheet_shows_each_class_as_written_and_a_place_for_the_label():
    classes = [
        ClassContext(
            "Copy",
            "One *bound*\nobject.",
            (
                SlotContext("shelf", "Room", "Where | it stands."),
                SlotContext("code", "string", None),
            ),
            ("Item", "Labelled"),
            "loans",
        ),
        ClassContext("Standing", None, (), (), "people"),
    ]
    categories = [
        Category(
            id="object",
            label="Object",
            definition=definition,
            group="g",
            source="s",
            status="derived",
        )
        for definition in ("A <thing>.", None)
    ]
    framework = D3.model_copy(
        update={"id": "toy", "name": "Toy", "version": "1", "categories": categories}
    )

    assert (
        worksheet_text(classes, framework)
        == r"""# Worksheet: Toy (toy, version 1)

For each class, write one or two category ids from the list at the end, or "none fits".
Do this before you look at any result of the tool.

## 1. Copy (loans)

- Definition: One \*bound\* object.
- Parents: Item, Labelled
- Your label:

| Slot | Range | Description |
|---|---|---|
| shelf | Room | Where \| it stands. |
| code | string |  |

## 2. Standing (people)

- Definition: no definition
- Parents: none
- Your label:

## Categories

| Id | Label | Definition |
|---|---|---|
| object | Object | A \<thing>. |
| object | Object |  |
"""
    )


PROVENANCE = {"source": "s", "status": "derived"}
SIZE = Tag(id="size", text="How big\nis []?", values=["small", "a|b"], **PROVENANCE)
WEAR = Tag(id="wear", text="Does [] wear out?", values=["fades", "lasts"], **PROVENANCE)
TAG_TABLE = r"""
## Tags

In a question, "[]" stands for the class.

| Tag | Question | Values |
|---|---|---|
| size | How big is \[]? | small, a\|b |
| wear | Does \[] wear out? | fades, lasts |
"""


def _tagged(categories: list[Category]) -> Framework:
    tag_sets = [TagSet(id="first", tags=[SIZE]), TagSet(id="second", tags=[WEAR])]
    names = {"id": "toy", "name": "Toy", "version": "1"}
    return D3.model_copy(update={**names, "categories": categories, "tag_sets": tag_sets})


def test_the_sheet_of_tags_only_has_a_place_for_each_tag_and_no_categories():
    """Scenario: OntoClean tags"""
    sheet = worksheet_text([ClassContext("Copy", None, (), (), "loans")], _tagged([]))
    assert sheet == (
        """# Worksheet: Toy (toy, version 1)

For each class and each tag, write one or two values from the list at the end, or "none fits".
A value called "none" is an answer like the others; "none fits" says that no value listed is right.
Do this before you look at any result of the tool.

## 1. Copy (loans)

- Definition: no definition
- Parents: none
- Your value for the tag size:
- Your value for the tag wear:
"""
        + TAG_TABLE
    )


def test_the_sheet_of_a_tree_with_tags_lists_the_tags_after_the_categories():
    category = Category(id="object", label="Object", group="g", **PROVENANCE)
    sheet = worksheet_text([ClassContext("Copy", None, (), (), "loans")], _tagged([category]))
    assert sheet == (
        """# Worksheet: Toy (toy, version 1)

For each class, write one or two category ids from the list at the end, or "none fits".
For each class and each tag, write one or two values from the list at the end, or "none fits".
A value called "none" is an answer like the others; "none fits" says that no value listed is right.
Do this before you look at any result of the tool.

## 1. Copy (loans)

- Definition: no definition
- Parents: none
- Your label:
- Your value for the tag size:
- Your value for the tag wear:

## Categories

| Id | Label | Definition |
|---|---|---|
| object | Object |  |
"""
        + TAG_TABLE
    )


def test_the_command_writes_the_sheet_of_ontoclean(tmp_path):
    out = tmp_path / "sheet.md"
    command = ["worksheet", str(MODEL), "--framework", "ontoclean", "--size", "3"]
    assert cli.main([*command, "--out", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert text.count("- Your value for the tag rigidity:\n") == 3
    assert "- Your label:" not in text
    assert "| rigid, non-rigid, anti-rigid |\n" in text


def test_a_run_folder_beside_the_model_changes_nothing_on_the_sheet(tmp_path):
    """Scenario: The worksheet is blind to the tool."""
    model = tmp_path / "model"
    shutil.copytree(MODEL, model)
    assert cli.main(_command(tmp_path / "before.md", "--size", "4", model=model)) == 0
    answers = MODEL.parent / "answers-d3-walk.yaml"
    record = model / "classification" / "runs" / "first"
    assert (
        cli.main(
            [
                *("run", str(model), "--framework", "d3", "--mode", "walk"),
                *("--answers", str(answers), "--out", str(record)),
            ]
        )
        == 0
    )
    before = _content(tmp_path)

    assert cli.main(_command(tmp_path / "after.md", "--size", "4", model=model)) == 0

    sheet = (tmp_path / "after.md").read_bytes()
    assert _content(tmp_path) == {**before, "after.md": sheet}
    assert sheet == before["before.md"]
    lines = sheet.decode("utf-8").splitlines()
    assert lines.count("- Your label:") == 4
    assert [c.id for c in D3.categories if not any(f"| {c.id} |" in line for line in lines)] == []


@pytest.mark.parametrize(
    ("out", "reason"),
    [
        ("sheet.md", "exists"),
        ("folder", "exists"),
        ("link.md", "exists"),
        ("dangling.md", "exists"),
        ("nowhere/sheet.md", "no such folder"),
    ],
)
def test_an_output_that_exists_or_has_no_folder_is_refused(tmp_path, capsys, out, reason):
    (tmp_path / "sheet.md").write_text("filled in", encoding="utf-8")
    (tmp_path / "folder").mkdir()
    (tmp_path / "link.md").symlink_to(tmp_path / "sheet.md")
    (tmp_path / "dangling.md").symlink_to(tmp_path / "absent.md")
    before = _content(tmp_path)

    assert cli.main(_command(tmp_path / out)) == 2

    error = capsys.readouterr().err
    assert f"--out {tmp_path / out}" in error
    assert reason in error
    assert _content(tmp_path) == before


def test_a_size_below_one_is_refused(tmp_path, capsys):
    with pytest.raises(SystemExit) as stop:
        cli.main(_command(tmp_path / "sheet.md", "--size", "0"))
    assert stop.value.code == 2
    assert "--size" in capsys.readouterr().err
