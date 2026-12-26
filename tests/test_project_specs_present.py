"""What project_specs.py does today in the lines that compare a state word or the arguments (D-3).

`test_project_specs` starts the script as a child process, which coverage does not see, so the
same lines are run here in this process.
"""

import importlib.util

import pytest
import test_project_specs as specs_tests

_spec = importlib.util.spec_from_file_location("project_specs", specs_tests.SCRIPT)
project_specs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(project_specs)

ARCHIVED = "openspec/changes/archive/2026-01-01-add-b/specs/b/spec.md"


def call(root, monkeypatch, capsys, *mode: str) -> tuple[int, str, str]:
    """The script's main on `root`, as `make` calls it: exit code, stdout, stderr."""
    monkeypatch.chdir(root)
    code = project_specs.main(["project_specs.py", "architecture", "openspec", *mode])
    said = capsys.readouterr()
    return code, said.out, said.err


def test_projecting_leaves_a_fresh_copy_and_removes_an_orphan(tmp_path, monkeypatch, capsys):
    specs_tests.put(tmp_path, specs_tests.source("a"), specs_tests.OLD)
    specs_tests.put(tmp_path, specs_tests.copy("a"), specs_tests.marked("a", specs_tests.OLD))
    specs_tests.put(tmp_path, specs_tests.copy("b"), specs_tests.marked("b", specs_tests.OLD))
    fresh = (tmp_path / specs_tests.copy("a")).read_bytes()

    assert call(tmp_path, monkeypatch, capsys) == (0, "", "")

    assert (tmp_path / specs_tests.copy("a")).read_bytes() == fresh
    assert not (tmp_path / "openspec/specs/b").exists()


def test_projecting_reports_a_foreign_copy_and_passes(tmp_path, monkeypatch, capsys):
    specs_tests.put(tmp_path, specs_tests.copy("a"), specs_tests.HAND)

    code, out, err = call(tmp_path, monkeypatch, capsys)

    assert (code, err) == (0, "")
    assert (
        out == f"{specs_tests.copy('a')}: foreign: no use-cases.csv row names it; left as it is\n"
    )


def test_check_is_silent_on_a_fresh_copy(tmp_path, monkeypatch, capsys):
    specs_tests.name_rows(tmp_path, "a")
    specs_tests.put(tmp_path, specs_tests.source("a"), specs_tests.OLD)
    specs_tests.put(tmp_path, specs_tests.copy("a"), specs_tests.marked("a", specs_tests.OLD))

    assert call(tmp_path, monkeypatch, capsys, "--check") == (0, "", "")


def test_check_notes_a_foreign_copy_and_passes(tmp_path, monkeypatch, capsys):
    specs_tests.put(tmp_path, specs_tests.copy("a"), specs_tests.HAND)

    code, out, err = call(tmp_path, monkeypatch, capsys, "--check")

    assert (code, err) == (0, "")
    assert out.startswith(f"{specs_tests.copy('a')}: foreign: ")


def test_check_fails_on_an_orphan_and_leaves_it(tmp_path, monkeypatch, capsys):
    specs_tests.put(tmp_path, specs_tests.copy("a"), specs_tests.marked("a", specs_tests.OLD))

    code, out, err = call(tmp_path, monkeypatch, capsys, "--check")

    assert (code, err) == (1, "")
    assert out == f"{specs_tests.copy('a')}: orphan: run make specs-project\n"
    assert (tmp_path / specs_tests.copy("a")).is_file()


def test_absorb_skips_a_fresh_copy(tmp_path, monkeypatch, capsys):
    specs_tests.put(tmp_path, ARCHIVED, specs_tests.OLD)
    specs_tests.put(tmp_path, specs_tests.source("b"), specs_tests.OLD)
    specs_tests.put(tmp_path, specs_tests.copy("b"), specs_tests.marked("b", specs_tests.OLD))

    assert call(tmp_path, monkeypatch, capsys, "--absorb", "add-b") == (0, "", "")


@pytest.mark.parametrize(
    ("text", "code"),
    [(specs_tests.NEW, 1), (specs_tests.HAND, 0)],
    ids=["use-case-headers", "no-use-case-header"],
)
def test_absorb_fails_on_a_foreign_copy_of_the_change_only_with_use_case_headers(
    tmp_path, monkeypatch, capsys, text, code
):
    specs_tests.put(tmp_path, ARCHIVED, text)
    specs_tests.put(tmp_path, specs_tests.copy("b"), text)

    got, out, err = call(tmp_path, monkeypatch, capsys, "--absorb", "add-b")

    assert (got, err) == (code, "")
    assert out.startswith(f"{specs_tests.copy('b')}: foreign: ")


def test_absorb_passes_a_foreign_copy_of_another_folder(tmp_path, monkeypatch, capsys):
    specs_tests.put(tmp_path, ARCHIVED, specs_tests.OLD)
    specs_tests.put(tmp_path, specs_tests.copy("a"), specs_tests.NEW)
    specs_tests.put(tmp_path, specs_tests.source("b"), specs_tests.OLD)
    specs_tests.put(tmp_path, specs_tests.copy("b"), specs_tests.marked("b", specs_tests.OLD))

    code, out, err = call(tmp_path, monkeypatch, capsys, "--absorb", "add-b")

    assert (code, err) == (0, "")
    assert out.startswith(f"{specs_tests.copy('a')}: foreign: ")


USAGE = "usage: project_specs.py ARCHITECTURE_DIR OPENSPEC_DIR [--check | --absorb CHANGE]\n"


@pytest.mark.parametrize(
    "argv",
    [
        ["project_specs.py"],
        ["project_specs.py", "architecture"],
        ["project_specs.py", "architecture", "openspec", "--absorb"],
        ["project_specs.py", "architecture", "openspec", "--absorb", "add-b", "more"],
        ["project_specs.py", "architecture", "openspec", "--check", "add-b"],
        ["project_specs.py", "architecture", "openspec", "--other"],
    ],
    ids=["no-folder", "one-folder", "absorb-alone", "absorb-and-two", "check-and-one", "other"],
)
def test_other_arguments_print_the_usage_and_exit_2(tmp_path, monkeypatch, capsys, argv):
    monkeypatch.chdir(tmp_path)

    code = project_specs.main(argv)

    said = capsys.readouterr()
    assert (code, said.out, said.err) == (2, "", USAGE)
    assert list(tmp_path.iterdir()) == []
