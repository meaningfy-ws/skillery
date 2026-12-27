"""Property tests of the quality templates (D-18). Stage 3: check_contracts.py (D-11)."""

import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("hypothesis")
from hypothesis import given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_contracts.py"
_spec = importlib.util.spec_from_file_location("check_contracts_props", SCRIPT)
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)

HEAD = "[importlinter]\nroot_package = mypkg\n\n"
LAYERS = (
    "[importlinter:contract:layers]\nname = Layers\ntype = layers\ncontainers = mypkg\n"
    "exhaustive = true\nlayers =\n    (services)\n    (models)\n"
)
NAME = st.from_regex(r"[a-z]{1,8}", fullmatch=True)
ENTRY = st.builds(lambda a, b: f"mypkg.{a} -> mypkg.{b}", NAME, NAME)


def run(text, tmp_path, name="il"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return cc.main([str(path)])


# R2: the single-line form `key = value` is an entry too, checked against the line above the key.
@settings(max_examples=30, deadline=None)
@given(ENTRY, st.booleans())
def test_r2_value_on_the_key_line(entry, commented):
    above = "; D-9 reason\n" if commented else ""
    text = HEAD + LAYERS + f"{above}ignore_imports = {entry}\n"
    assert (cc.problems("f", text.splitlines()) == []) is commented


# R1: the root must be among the containers of an exhaustive layers contract; near misses all fail.
@pytest.mark.parametrize(
    "mutation",
    [
        ("exhaustive = true", "exhaustive = false"),
        ("exhaustive = true", ""),
        ("type = layers", "type = forbidden"),
        ("containers = mypkg", "containers = mypkg2"),
        ("containers = mypkg", "containers = other.mypkg"),
        ("containers = mypkg", "containers ="),
        ("[importlinter:contract:layers]", "[contract:layers]"),
    ],
    ids=["false", "absent", "wrong-type", "prefix-name", "dotted-name", "empty", "wrong-section"],
)
def test_r1_near_misses_fail(mutation):
    old, new = mutation
    out = cc.problems("f", (HEAD + LAYERS.replace(old, new)).splitlines())
    assert len(out) == 1
    assert "no layers contract is exhaustive" in out[0]


@settings(max_examples=40, deadline=None)
@given(
    st.sampled_from(["true", "True", "TRUE", "tRuE"]), st.lists(NAME, max_size=3), st.integers(0, 3)
)
def test_r1_any_container_position_and_true_case_passes(flag, others, pos):
    parts = others[:pos] + ["mypkg"] + others[pos:]
    text = HEAD + LAYERS.replace("containers = mypkg", "containers = " + " ".join(parts)).replace(
        "exhaustive = true", f"exhaustive = {flag}"
    )
    assert cc.problems("f", text.splitlines()) == []


def test_r1_root_package_missing_does_not_crash_and_fails():
    out = cc.problems("f", LAYERS.splitlines())
    assert len(out) == 1
    assert "no layers contract" in out[0]


def test_r1_only_one_of_several_contracts_needs_to_qualify():
    other = LAYERS.replace(":layers]", ":other]").replace("exhaustive = true\n", "")
    assert cc.problems("f", (HEAD + other + "\n" + LAYERS).splitlines()) == []
    assert len(cc.problems("f", (HEAD + other).splitlines())) == 1


# R3: unreadable input exits 2 with a message, never a traceback; empty input is a failure (1), not a crash.
@pytest.mark.parametrize("kind", ["missing", "directory", "binary"])
def test_r3_unreadable_exits_2_with_message(tmp_path, capsys, kind):
    target = tmp_path / ".importlinter"
    if kind == "directory":
        target.mkdir()
    elif kind == "binary":
        target.write_bytes(b"\xff\xfe\x00\x80\x81")
    assert cc.main([str(target)]) == 2
    assert ".importlinter" in capsys.readouterr().err


@settings(max_examples=30, deadline=None)
@given(text=st.text(max_size=200))
def test_r3_arbitrary_text_never_raises(text, tmp_path_factory):
    # the parser must return 0 or 1 for any decodable text; a traceback would be a defect
    tmp_path = tmp_path_factory.mktemp("fuzz")
    assert run(text, tmp_path) in (0, 1)
