"""Adversarial properties of check_contracts.py (stage 3, task 3.2): rows R1, R2, R3 of D-11.

R4 (lint-imports on an unlisted top-level module) is the import-linter tool's own message, not
this script's: no test here, it belongs to the scaffold run of task 3.3.
"""
import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("hypothesis")
from hypothesis import given, settings, strategies as st  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_contracts.py"
_spec = importlib.util.spec_from_file_location("check_contracts_under_test", SCRIPT)
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)

HEAD = "[importlinter]\nroot_package = mypkg\n\n"
LAYERS = ("[importlinter:contract:layers]\nname = Layers\ntype = layers\ncontainers = mypkg\n"
          "exhaustive = true\nlayers =\n    (services)\n    (models)\n")
DECISION_IDS = st.builds(lambda p, n: f"{p}-{n}", st.sampled_from(["DEC", "D", "ADR"]),
                         st.integers(0, 9999))
NO_ID_TEXT = st.sampled_from(["legacy bridge", "see ticket 12", "D- 3", "AD-3", "ADR3", "DEC-",
                              "ID-3x", "", "todo"])
KEYS = st.sampled_from(["ignore_imports", "exhaustive_ignores"])
SETTINGS = settings(max_examples=60, deadline=None)


def run(tmp_path, text):
    path = tmp_path / ".importlinter"
    path.write_text(text, encoding="utf-8")
    return cc.problems(str(path), text.splitlines())


# R2: a comment holding a decision id directly above each entry always passes; any other
# comment fails, and the reported line number is the entry's own line.
@SETTINGS
@given(key=KEYS, ids=st.lists(DECISION_IDS, min_size=1, max_size=5), data=st.data())
def test_r2_every_commented_entry_passes_whatever_the_comment_marker_and_indent(tmp_path_factory, key, ids, data):
    body = f"{key} =\n"
    for index, decision in enumerate(ids):
        marker = data.draw(st.sampled_from([";", "#"]))
        indent = data.draw(st.sampled_from(["    ", "\t", "  "]))
        body += f"{indent}{marker} {decision} reason\n{indent}mypkg.a{index} -> mypkg.b{index}\n"
    assert run(tmp_path_factory.mktemp("p"), HEAD + LAYERS + body) == []


@SETTINGS
@given(key=KEYS, flags=st.lists(st.booleans(), min_size=1, max_size=6), bad=NO_ID_TEXT)
def test_r2_each_uncommented_entry_fails_once_with_its_own_line_number(tmp_path_factory, key, flags, bad):
    prefix = HEAD + LAYERS
    lines, expected = [f"{key} ="], []
    base = len(prefix.splitlines())
    for index, good in enumerate(flags):
        lines.append(f"    ; {'DEC-1' if good else bad}")
        lines.append(f"    entry{index}")
        if not good:
            expected.append(f"{base + len(lines)}: entry{index}")
    found = run(tmp_path_factory.mktemp("p"), prefix + "\n".join(lines) + "\n")
    got = [f.split(":", 1)[1].rsplit(": no decision", 1)[0] for f in found if "no decision" in f]
    assert got == expected


@pytest.mark.parametrize("comment", ["; AD-3 x", "; ID-3 x", "; ADR- x", "; D-x", "; DEC3 x", "; d-3 x",
                                     "; ADRS-3 x"])
def test_r2_near_miss_decision_ids_do_not_count(tmp_path, comment):
    text = HEAD + LAYERS + f"ignore_imports =\n    {comment}\n    a -> b\n"
    assert len(run(tmp_path, text)) == 1


def test_r2_a_comment_above_the_key_line_does_not_cover_the_first_entry_below_it(tmp_path):
    text = HEAD + LAYERS + "; D-1 bridge\nignore_imports =\n    a -> b\n"
    assert len(run(tmp_path, text)) == 1


def test_r2_an_entry_on_the_key_line_is_covered_by_a_comment_above_the_key(tmp_path):
    text = HEAD + LAYERS + "; D-1 bridge\nignore_imports = a -> b\n"
    assert run(tmp_path, text) == []


def test_r2_a_trailing_comment_on_the_line_above_an_entry_does_not_count(tmp_path):
    text = HEAD + LAYERS + "ignore_imports =\n    a -> b ; D-1\n    c -> d\n"
    assert len(run(tmp_path, text)) == 2


def test_r2_crlf_files_are_checked_like_lf_files(tmp_path):
    text = (HEAD + LAYERS + "ignore_imports =\n    ; D-1 x\n    a -> b\n    c -> d\n").replace("\n", "\r\n")
    path = tmp_path / ".importlinter"
    path.write_bytes(text.encode())
    assert cc.main([str(path)]) == 1


def test_r2_entries_outside_a_contract_section_are_still_guarded(tmp_path):
    text = HEAD + LAYERS + "[importlinter:contract:forbid]\ntype = forbidden\nignore_imports =\n    a -> b\n"
    assert len(run(tmp_path, text)) == 1


def test_r2_output_is_file_line_entry_reason(tmp_path, capsys):
    path = tmp_path / "il"
    path.write_text(HEAD + LAYERS + "exhaustive_ignores =\n    config\n", encoding="utf-8")
    assert cc.main([str(path)]) == 1
    assert capsys.readouterr().out.strip() == f"{path}:13: config: no decision comment on the line above"


# R1: exhaustive layers contract over the root.
@SETTINGS
@given(value=st.sampled_from(["true", "True", "TRUE"]), other=st.lists(st.sampled_from(["a", "b", "c"]), max_size=3),
       pos=st.integers(0, 3), colon=st.booleans())
def test_r1_root_among_several_containers_and_any_true_spelling_passes(tmp_path_factory, value, other, pos, colon):
    containers = list(other)
    containers.insert(min(pos, len(containers)), "mypkg")
    sep = ":" if colon else " ="
    text = (HEAD + "[importlinter:contract:l]\nname = L\ntype = layers\n"
            f"containers{sep} {containers[0]}\n" + "".join(f"    {c}\n" for c in containers[1:])
            + f"exhaustive{sep} {value}\nlayers =\n    (x)\n")
    assert run(tmp_path_factory.mktemp("p"), text) == []


@pytest.mark.parametrize("flag", ["false", "yes", "1", "", "tru", "true false"])
def test_r1_exhaustive_values_other_than_true_fail(tmp_path, flag):
    text = HEAD + LAYERS.replace("exhaustive = true", f"exhaustive = {flag}")
    assert len(run(tmp_path, text)) == 1


@pytest.mark.parametrize("ctype", ["forbidden", "independence", "Layers", ""])
def test_r1_a_non_layers_contract_with_exhaustive_does_not_satisfy(tmp_path, ctype):
    text = HEAD + LAYERS.replace("type = layers", f"type = {ctype}")
    assert len(run(tmp_path, text)) == 1


def test_r1_a_subpackage_container_is_not_the_root(tmp_path):
    text = HEAD + LAYERS.replace("containers = mypkg", "containers = mypkg.sub\n    mypkg_extra")
    assert len(run(tmp_path, text)) == 1


def test_r1_exhaustive_set_in_a_different_contract_than_the_root_container_fails(tmp_path):
    text = (HEAD + "[importlinter:contract:a]\ntype = layers\ncontainers = mypkg\nlayers =\n    (x)\n"
            "[importlinter:contract:b]\ntype = layers\ncontainers = other\nexhaustive = true\nlayers =\n    (y)\n")
    assert len(run(tmp_path, text)) == 1


def test_r1_a_second_exhaustive_contract_rescues_a_non_exhaustive_first(tmp_path):
    text = (HEAD + "[importlinter:contract:a]\ntype = layers\ncontainers = mypkg\nlayers =\n    (x)\n" + LAYERS)
    assert run(tmp_path, text) == []


@pytest.mark.parametrize("text", ["", "\n\n", "[importlinter]\n", "garbage without sections\n",
                                  "[importlinter]\nroot_package =\n"])
def test_r1_degenerate_files_fail_with_exit_1_not_a_crash(tmp_path, text, capsys):
    path = tmp_path / ".importlinter"
    path.write_text(text, encoding="utf-8")
    assert cc.main([str(path)]) == 1
    assert capsys.readouterr().out.strip()


def test_r1_a_utf8_bom_does_not_turn_a_good_file_into_a_failure(tmp_path):
    """found F-bom: read_text(encoding="utf-8") keeps the BOM, so `[importlinter]` is not seen."""
    path = tmp_path / ".importlinter"
    path.write_bytes(b"\xef\xbb\xbf" + (HEAD + LAYERS).encode())
    assert cc.main([str(path)]) == 0


# R3: unreadable input exits 2 with a message, never a traceback.
def test_r3_missing_file_exits_2_naming_the_path(tmp_path, capsys):
    path = tmp_path / "nope"
    assert cc.main([str(path)]) == 2
    assert str(path) in capsys.readouterr().err


def test_r3_a_directory_exits_2(tmp_path, capsys):
    assert cc.main([str(tmp_path)]) == 2
    assert capsys.readouterr().err


def test_r3_non_utf8_bytes_exit_2(tmp_path, capsys):
    path = tmp_path / ".importlinter"
    path.write_bytes(b"[importlinter]\nroot_package = \xff\xfe\n")
    assert cc.main([str(path)]) == 2
    assert capsys.readouterr().err


def test_r3_a_nul_byte_in_the_path_exits_2(capsys):
    assert cc.main(["a\0b"]) == 2
