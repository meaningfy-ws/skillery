"""The framework files: valid against their metamodel, loadable, and refused when broken."""

import sys
from collections.abc import Callable
from pathlib import Path

import pytest
import yaml
from linkml.validator import Validator
from linkml.validator.plugins import JsonschemaValidationPlugin

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "skills/concept-classification/scripts")
)

from classifier.adapters.framework_files import load_framework, load_frameworks, shipped_ids
from classifier.domain.framework import Framework, FrameworkError, parse_framework

SKILL = Path(__file__).resolve().parent.parent / "skills" / "concept-classification"
METAMODEL = SKILL / "assets" / "framework-metamodel.yaml"
FRAMEWORKS = SKILL / "assets" / "frameworks"

# id: (questions, leaves, ways out, number of values of each tag)
SHAPES = {
    "d3": (24, 19, 6, []),
    "ufo-ontouml": (9, 14, 0, []),
    "gist": (9, 32, 0, []),
    "rea": (2, 4, 0, []),
    "ontoclean": (0, 0, 0, [3, 2, 3, 2]),
}
ATTRIBUTION_FIELDS = {"source", "licence", "retrieved", "checked_on", "status", "changes"}

Data = dict
Break = Callable[[Data], object]


def framework_files() -> list[Path]:
    return sorted(FRAMEWORKS.glob("*.yaml"))


def toy() -> Data:
    """An invented framework with a tree, a tag set and one constraint of each kind."""
    origin = {"source": "invented for this test", "status": "derived"}
    return {
        "id": "toy",
        "name": "Toy framework",
        "version": "1",
        "attribution": {
            "source": "https://example.org/toy",
            "licence": "Apache-2.0",
            "retrieved": "2026-12-29",
            "checked_on": "2026-12-29",
            "status": "derived",
            "changes": "none",
        },
        "questions": [
            {
                "id": "q1",
                "text": "Does [] happen?",
                "concept": "Anything",
                "options": [
                    {"label": "Yes", "next": "q2"},
                    {"label": "No", "next": "q3"},
                ],
                **origin,
            },
            {
                "id": "q2",
                "text": "Is [] over at once?",
                "concept": "Happening",
                "options": [
                    {"label": "Yes", "category": "flash"},
                    {"label": "No", "exit": True},
                ],
                **origin,
            },
            {
                "id": "q3",
                "text": "Can you hold []?",
                "concept": "Thing",
                "options": [
                    {"label": "Yes", "category": "pebble"},
                    {"label": "No", "exit": True},
                ],
                **origin,
            },
        ],
        "categories": [
            {"id": "flash", "label": "Flash", "group": "Happening", **origin},
            {"id": "pebble", "label": "Pebble", "group": "Thing", **origin},
        ],
        "tagSets": [
            {
                "id": "looks",
                "tags": [
                    {"id": "colour", "text": "Has [] a colour?", "values": ["yes", "no"], **origin}
                ],
            }
        ],
        "constraints": [
            {"kind": "branch_conflict", "message": "other branch", "mistakeType": "too_high"},
            {
                "kind": "forbidden_pair",
                "message": "no pebble under a flash",
                "parentCategories": ["flash"],
                "childCategories": ["pebble"],
            },
            {
                "kind": "forbidden_pair",
                "message": "no colour lost",
                "tag": "colour",
                "parentValues": ["yes"],
                "childValues": ["no"],
            },
            {
                "kind": "inherited",
                "message": "colour is kept",
                "tag": "colour",
                "parentValues": ["yes"],
            },
        ],
    }


def write(folder: Path, data: Data) -> Path:
    path = folder / "toy.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def shape(framework: Framework) -> tuple[int, int, int, list[int]]:
    exits = [o for q in framework.questions for o in q.options if o.exit]
    tags = [t for tag_set in framework.tag_sets for t in tag_set.tags]
    return (
        len(framework.questions),
        len(framework.categories),
        len(exits),
        [len(t.values) for t in tags],
    )


@pytest.fixture(scope="module")
def metamodel() -> Validator:
    return Validator(str(METAMODEL), validation_plugins=[JsonschemaValidationPlugin(closed=True)])


def violations(metamodel: Validator, data: Data) -> list[str]:
    return [result.message for result in metamodel.validate(data, "Framework").results]


@pytest.mark.parametrize("path", framework_files(), ids=lambda path: path.stem)
class TestFrameworkFiles:
    def test_is_valid_against_the_metamodel(self, path: Path, metamodel: Validator) -> None:
        """Scenario: The shipped files

        Scenario: A framework file states where it comes from
        """
        assert violations(metamodel, yaml.safe_load(path.read_text(encoding="utf-8"))) == []

    def test_loads_with_its_expected_shape(self, path: Path) -> None:
        framework = load_framework(path)

        assert framework.id == path.stem
        assert shape(framework) == SHAPES[path.stem]


def test_d3_is_shipped() -> None:
    assert "d3.yaml" in {path.name for path in framework_files()}


def test_bfo_is_not_shipped() -> None:
    """Scenario: The shipped files

    Scenario: A framework file states where it comes from
    """
    assert "bfo.yaml" not in {path.name for path in framework_files()}


class TestMetamodel:
    def test_accepts_the_toy(self, metamodel: Validator) -> None:
        assert violations(metamodel, toy()) == []

    @pytest.mark.parametrize("field", sorted(ATTRIBUTION_FIELDS))
    def test_requires_each_attribution_field(self, metamodel: Validator, field: str) -> None:
        data = toy()
        del data["attribution"][field]

        assert any(field in message for message in violations(metamodel, data))

    def test_requires_an_attribution(self, metamodel: Validator) -> None:
        data = toy()
        del data["attribution"]

        assert any("attribution" in message for message in violations(metamodel, data))


def test_loads_the_toy(tmp_path: Path) -> None:
    framework = load_framework(write(tmp_path, toy()))

    assert shape(framework) == (3, 2, 2, [2])
    assert set(framework.attribution.model_dump()) == ATTRIBUTION_FIELDS
    assert framework.constraints[0].mistake_type == "too_high"


BROKEN: dict[str, tuple[Break, str]] = {
    "question without source": (
        lambda d: d["questions"][1].pop("source"),
        "question 'q2': no provenance: missing source",
    ),
    "question with an empty source": (
        lambda d: d["questions"][1].update(source=""),
        "question 'q2': no provenance: missing source",
    ),
    "category without status": (
        lambda d: d["categories"][0].pop("status"),
        "category 'flash': no provenance: missing status",
    ),
    "tag without source": (
        lambda d: d["tagSets"][0]["tags"][0].pop("source"),
        "tag 'colour': no provenance: missing source",
    ),
    "tag without values": (
        lambda d: d["tagSets"][0]["tags"][0].update(values=[]),
        "tag 'colour': has no values, needs at least one",
    ),
    "tag with an empty value": (
        lambda d: d["tagSets"][0]["tags"][0]["values"].append(""),
        "tag 'colour': values.2: ",
    ),
    "question without id": (lambda d: d["questions"][1].pop("id"), "question '#1': id: "),
    "question that is a text": (
        lambda d: d["questions"].append("q4"),
        "question '#3': ",
    ),
    "unknown field": (
        lambda d: d["questions"][0]["options"][0].update(colour="red"),
        "question 'q1': options.0.colour: ",
    ),
    "option without target": (
        lambda d: d["questions"][1]["options"][1].pop("exit"),
        "question 'q2': option 'No' has 0 targets, needs exactly one",
    ),
    "option with two targets": (
        lambda d: d["questions"][1]["options"][0].update(exit=True),
        "question 'q2': option 'Yes' has 2 targets, needs exactly one",
    ),
    "unknown question": (
        lambda d: d["questions"][0]["options"][0].update(next="q9"),
        "question 'q1': option 'Yes' points to unknown question 'q9'",
    ),
    "unknown category": (
        lambda d: d["questions"][1]["options"][0].update(category="cloud"),
        "question 'q2': option 'Yes' points to unknown category 'cloud'",
    ),
    "cycle": (
        lambda d: d["questions"][2]["options"].append({"label": "Maybe", "next": "q1"}),
        "question 'q1': on a cycle",
    ),
    "question reached twice": (
        lambda d: d["questions"][1]["options"].append({"label": "Maybe", "next": "q3"}),
        "question 'q3': reached twice, from question 'q1' and question 'q2'",
    ),
    "question id given twice": (
        lambda d: d["questions"][2].update(id="q2"),
        "question 'q2': repeats the id of a question",
    ),
    "tag with the id of a question": (
        lambda d: d["tagSets"][0]["tags"][0].update(id="q2"),
        "tag 'q2': repeats the id of a question",
    ),
    "tag id given twice in two tag sets": (
        lambda d: d["tagSets"].append({**d["tagSets"][0], "id": "looks again"}),
        "tag 'colour': repeats the id of a tag",
    ),
    "tag set id given twice": (
        lambda d: d["tagSets"].append({"id": "looks", "tags": []}),
        "tag set 'looks': repeats the id of a tag set",
    ),
    "category id given twice": (
        lambda d: d["categories"].append(d["categories"][0]),
        "category 'flash': repeats the id of a category",
    ),
    "option label given twice": (
        lambda d: d["questions"][1]["options"][1].update(label="Yes"),
        "question 'q2': repeats the option 'Yes'",
    ),
    "value given twice": (
        lambda d: d["tagSets"][0]["tags"][0]["values"].append("yes"),
        "tag 'colour': repeats the value 'yes'",
    ),
    "question with no options": (
        lambda d: d["questions"][1].update(options=[]),
        "question 'q2': has no options, needs at least one",
    ),
    "question no option leads to": (
        lambda d: d["questions"][0]["options"][1].update(next=None, exit=True),
        "question 'q3': no option leads to it",
    ),
    "category reached twice": (
        lambda d: d["questions"][2]["options"][0].update(category="flash"),
        "category 'flash': reached twice, from question 'q2' and question 'q3'",
    ),
    "category no option leads to": (
        lambda d: d["questions"][2]["options"][0].update(category=None, exit=True),
        "category 'pebble': no option leads to it",
    ),
    "questions with no category": (
        lambda d: [
            d.update(categories=[]),
            d["questions"][1]["options"][0].update(category=None, exit=True),
            d["questions"][2]["options"][0].update(category=None, exit=True),
        ],
        "question 'q1': starts a tree with no category",
    ),
    "inherited without tag": (
        lambda d: d["constraints"][3].pop("tag"),
        "constraint '3': an inherited needs tag",
    ),
    "constraint on an unknown tag": (
        lambda d: d["constraints"][2].update(tag="size"),
        "constraint '2': names unknown tag 'size'",
    ),
    "tag constraint without child values": (
        lambda d: d["constraints"][2].pop("childValues"),
        "constraint '2': a forbidden_pair needs childValues",
    ),
    "tag constraint on an unknown value": (
        lambda d: d["constraints"][3].update(parentValues=["maybe"]),
        "constraint '3': parentValues names unknown value 'maybe'",
    ),
    "pair without parent categories": (
        lambda d: d["constraints"][1].pop("parentCategories"),
        "constraint '1': a forbidden_pair needs parentCategories",
    ),
    "pair on an unknown category": (
        lambda d: d["constraints"][1].update(childCategories=["cloud"]),
        "constraint '1': childCategories names unknown category 'cloud'",
    ),
    "no attribution": (lambda d: d.pop("attribution"), "attribution: "),
    "attribution without licence": (
        lambda d: d["attribution"].pop("licence"),
        "attribution.licence: ",
    ),
}


@pytest.mark.parametrize(("break_it", "message"), BROKEN.values(), ids=BROKEN.keys())
def test_a_broken_file_is_refused_naming_the_node(
    tmp_path: Path, break_it: Break, message: str
) -> None:
    data = toy()
    break_it(data)
    path = write(tmp_path, data)

    with pytest.raises(FrameworkError) as error:
        load_framework(path)

    assert str(error.value).startswith(f"{path}: {message}")


def test_parsed_data_is_checked_without_a_file() -> None:
    assert shape(parse_framework(toy())) == (3, 2, 2, [2])
    broken = toy()
    del broken["questions"][1]["source"]

    with pytest.raises(FrameworkError, match="^question 'q2': no provenance"):
        parse_framework(broken)


def test_the_shipped_frameworks_load_by_id_each_once() -> None:
    ids = shipped_ids()

    assert ids == [path.stem for path in framework_files()]
    assert [framework.id for framework in load_frameworks([*ids, *ids])] == ids


def test_an_unknown_id_is_refused_with_the_known_ones() -> None:
    with pytest.raises(FrameworkError, match="unknown framework: astrology; .*d3"):
        load_frameworks(["d3", "astrology"])


@pytest.mark.parametrize(
    "content",
    [b"id: [unclosed", b"", b"- a list", b"id: \xff", b"id: 2026-13-45"],
    ids=["malformed", "empty", "not a mapping", "not utf-8", "impossible date"],
)
def test_an_unreadable_file_is_a_framework_error(tmp_path: Path, content: bytes) -> None:
    path = tmp_path / "toy.yaml"
    path.write_bytes(content)

    with pytest.raises(FrameworkError, match="toy.yaml"):
        load_framework(path)


def test_a_missing_file_is_a_framework_error(tmp_path: Path) -> None:
    with pytest.raises(FrameworkError, match="absent.yaml"):
        load_framework(tmp_path / "absent.yaml")
