"""Tests of the draft trace check (``product-discovery/scripts/check_draft_trace.py``).

INV-1: every element the draft added to the model, identifiers aside, quotes words the user typed.
"""

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
import yaml

pytest.importorskip("hypothesis")
from hypothesis import given, settings
from hypothesis import strategies as st

SCRIPT = (
    Path(__file__).resolve().parents[1] / "skills/product-discovery/scripts/check_draft_trace.py"
)
_spec = importlib.util.spec_from_file_location("check_draft_trace", SCRIPT)
trace = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(trace)

WORDS = "Our clerks lose track of requests.\nEach request has a   date.\n"
GOOD = "lose track of requests"


def src(quote: str = GOOD) -> dict:
    return {"annotations": {"source": quote}}


def write(root: Path, name: str, content) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    text = content if isinstance(content, str) else yaml.safe_dump(content)
    path.write_text(text, encoding="utf-8")
    return path


def check(root: Path, schema: dict, *options: str) -> int:
    write(root, "schema.yaml", schema)
    write(root, "words.md", WORDS)
    return trace.main([*options, str(root / "schema.yaml"), str(root / "words.md")])


def findings(capsys, root: Path) -> list[str]:
    return capsys.readouterr().out.replace(f"{root}/", "").splitlines()


# --- INV-1 -------------------------------------------------------------------------------------

# source of one element -> does it hold a findable quote of at least two words?
SOURCES = {
    "short form": (src(), True),
    "tag form": ({"annotations": {"source": {"tag": "source", "value": GOOD}}}, True),
    "case and space": (src("Each  REQUEST\nhas a date"), True),
    "none": ({}, False),
    "not said": (src("priority of requests"), False),
    "one word": (src("requests"), False),
}
element = st.sampled_from(sorted(SOURCES))
few = st.lists(element, max_size=3)


@st.composite
def schemas(draw):
    """One to two files (the second imported); returns them and whether every element is sourced."""
    files, sourced = [], []

    def body() -> dict:
        key = draw(element)
        sourced.append(SOURCES[key][1])
        return dict(SOURCES[key][0])

    for n in range(draw(st.integers(1, 2))):
        schema = {"classes": {}, "slots": {}, "enums": {}}
        for i in range(len(draw(few))):
            cls = body()
            cls["attributes"] = {f"a{j}": body() for j in range(len(draw(few)))}
            cls["attributes"]["id"] = {"identifier": True}
            schema["classes"][f"C{n}{i}"] = cls
        for i in range(len(draw(few))):
            name, own = f"s{n}{i}", draw(element)
            schema["slots"][name] = dict(SOURCES[own][0])
            sourced.append(SOURCES[own][1])
            if schema["classes"] and draw(st.booleans()):
                cls = schema["classes"][draw(st.sampled_from(sorted(schema["classes"])))]
                cls.setdefault("slots", []).append(name)
                usage = draw(element)
                cls.setdefault("slot_usage", {})[name] = dict(SOURCES[usage][0])
                sourced.append(SOURCES[own][1] or SOURCES[usage][1])
        for i in range(len(draw(few))):
            enum = body()
            enum["permissible_values"] = {f"v{j}": body() for j in range(len(draw(few)))}
            schema["enums"][f"E{n}{i}"] = enum
        files.append(schema)
    return files, all(sourced)


@settings(max_examples=150, deadline=None)
@given(schemas())
def test_inv1_passes_exactly_when_every_added_element_quotes_the_words(drawn):
    files, all_sourced = drawn
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        first = {"imports": ["linkml:types"], **files[0]}
        if len(files) > 1:
            first["imports"].append("./modules/more")
            write(root, "modules/more.yaml", files[1])
        assert check(root, first) == (0 if all_sourced else 1)


# --- exit codes --------------------------------------------------------------------------------


def test_clean_draft_exits_0_with_no_output(tmp_path, capsys):
    assert check(tmp_path, {"classes": {"Request": src()}}) == 0
    assert findings(capsys, tmp_path) == []


def test_findings_exit_1_one_line_each(tmp_path, capsys):
    schema = {
        "classes": {
            "Request": {
                **src(),
                "attributes": {"priority": {}, "due": src("has a due date"), "date": src("date")},
            }
        },
        "enums": {"Status": {**src(), "permissible_values": {"open": None}}},
    }
    assert check(tmp_path, schema) == 1
    assert sorted(findings(capsys, tmp_path)) == [
        "schema.yaml: attribute Request.date: quote too short",
        "schema.yaml: attribute Request.due: quote not found",
        "schema.yaml: attribute Request.priority: no source",
        "schema.yaml: value Status.open: no source",
    ]


def test_quote_must_sit_in_one_words_file(tmp_path):
    write(tmp_path, "schema.yaml", {"classes": {"Request": src("requests each request")}})
    one = write(tmp_path, "one.md", "lose track of requests")
    two = write(tmp_path, "two.md", "Each request has a date")
    assert trace.main([str(tmp_path / "schema.yaml"), str(one), str(two)]) == 1


@pytest.mark.parametrize("broken", ["schema", "words", "import", "base", "yaml", "shape"])
def test_unreadable_input_exits_2(tmp_path, capsys, broken):
    schema = write(tmp_path, "schema.yaml", {"classes": {"Request": src()}})
    words = write(tmp_path, "words.md", WORDS)
    options = []
    if broken == "schema":
        schema = tmp_path / "absent.yaml"
    elif broken == "words":
        words = tmp_path / "absent.md"
    elif broken == "import":
        write(tmp_path, "schema.yaml", {"imports": ["absent"]})
    elif broken == "base":
        options = ["--base", str(tmp_path / "absent.yaml")]
    elif broken == "yaml":
        write(tmp_path, "schema.yaml", "classes: [unclosed")
    else:
        write(tmp_path, "schema.yaml", {"classes": ["Request"]})
    assert trace.main([*options, str(schema), str(words)]) == 2
    assert capsys.readouterr().err.strip()


@pytest.mark.parametrize(
    "text",
    [
        "imports: 5",
        "imports: linkml:types",
        "imports: [5]",
        "classes: {Request: {slots: owner}}",
        "classes: {Request: {slots: [{a: 1}]}}",
        "created_on: 2020-13-40",
    ],
)
def test_unreadable_schema_shape_exits_2(tmp_path, capsys, text):
    schema = write(tmp_path, "schema.yaml", text)
    words = write(tmp_path, "words.md", WORDS)
    assert trace.main([str(schema), str(words)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert str(schema) in captured.err


def test_command_line_exit_code(tmp_path):
    schema = write(tmp_path, "schema.yaml", {"classes": {"Request": None}})
    words = write(tmp_path, "words.md", WORDS)
    run = subprocess.run(
        [sys.executable, str(SCRIPT), str(schema), str(words)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert run.returncode == 1
    assert run.stdout == f"{schema}: class Request: no source\n"


# --- exemptions --------------------------------------------------------------------------------


def test_id_identifier_is_exempt_as_attribute_slot_and_slot_use(tmp_path):
    schema = {
        "slots": {"id": {"identifier": True}},
        "classes": {
            "Request": {**src(), "slots": ["id"]},
            "Clerk": {**src(), "attributes": {"id": {"identifier": True}}},
        },
    }
    assert check(tmp_path, schema) == 0


def test_only_an_identifier_named_id_is_exempt(tmp_path, capsys):
    schema = {
        "classes": {
            "Request": {
                **src(),
                "attributes": {"id": {"identifier": True}, "number": {"identifier": True}},
            },
            "Clerk": {**src(), "attributes": {"id": {}}},
        }
    }
    assert check(tmp_path, schema) == 1
    assert sorted(findings(capsys, tmp_path)) == [
        "schema.yaml: attribute Clerk.id: no source",
        "schema.yaml: attribute Request.number: no source",
    ]


def test_base_elements_are_exempt_and_additions_are_not(tmp_path, capsys):
    old = {
        "classes": {"Request": {"attributes": {"date": {}}, "slots": ["owner"]}},
        "slots": {"owner": {}},
        "enums": {"Status": {"permissible_values": {"open": {}}}},
    }
    base = write(tmp_path, "base/schema.yaml", old)
    assert check(tmp_path, old, "--base", str(base)) == 0

    new = yaml.safe_load(yaml.safe_dump(old))
    new["classes"]["Request"]["attributes"]["due"] = {}
    new["enums"]["Status"]["permissible_values"]["closed"] = {}
    assert check(tmp_path, new, "--base", str(base)) == 1
    assert sorted(findings(capsys, tmp_path)) == [
        "schema.yaml: attribute Request.due: no source",
        "schema.yaml: value Status.closed: no source",
    ]


def test_added_use_of_a_base_slot_needs_its_own_source(tmp_path, capsys):
    old = {"slots": {"owner": src()}, "classes": {"Request": None}}
    base = write(tmp_path, "base/schema.yaml", old)
    new = {"slots": old["slots"], "classes": {"Request": {"slots": ["owner"]}}}
    assert check(tmp_path, new, "--base", str(base)) == 1
    assert findings(capsys, tmp_path) == ["schema.yaml: slot use Request.owner: no source"]

    new["classes"]["Request"]["slot_usage"] = {"owner": src()}
    assert check(tmp_path, new, "--base", str(base)) == 0


def test_use_of_a_new_sourced_slot_is_sourced(tmp_path):
    schema = {"slots": {"owner": src()}, "classes": {"Request": {**src(), "slots": ["owner"]}}}
    assert check(tmp_path, schema) == 0


def test_external_import_is_skipped(tmp_path):
    schema = {
        "imports": ["linkml:types", "https://example.org/other"],
        "classes": {"Request": src()},
    }
    assert check(tmp_path, schema) == 0
