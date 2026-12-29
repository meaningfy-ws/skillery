"""The file writer of concept-classification: all the files or none, and never through a link."""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.files import write_files
from classifier.entrypoints import cli

FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
UNWRITABLE = "\ud800"  # half a character: it has no UTF-8 form


def _content(folder: Path) -> dict[str, str]:
    return {path.name: path.read_text(encoding="utf-8") for path in folder.iterdir()}


def test_every_file_is_written_or_replaced(tmp_path):
    (tmp_path / "a.md").write_text("old", encoding="utf-8")
    write_files(tmp_path, {"a.md": "né", "b.md": "two"})
    assert _content(tmp_path) == {"a.md": "né", "b.md": "two"}


def test_a_file_has_the_permissions_of_any_new_file(tmp_path):
    (tmp_path / "plain").touch()
    write_files(tmp_path, {"a.md": "one"})
    assert (tmp_path / "a.md").stat().st_mode == (tmp_path / "plain").stat().st_mode


def test_a_failed_write_leaves_the_folder_as_it_was(tmp_path):
    (tmp_path / "a.md").write_text("old", encoding="utf-8")
    with pytest.raises(UnicodeEncodeError):
        write_files(tmp_path, {"a.md": "new", "b.md": UNWRITABLE})
    assert _content(tmp_path) == {"a.md": "old"}


def test_a_folder_in_the_place_of_a_file_leaves_no_new_file(tmp_path):
    (tmp_path / "b.md").mkdir()
    with pytest.raises(OSError, match=r"b\.md"):
        write_files(tmp_path, {"a.md": "one", "b.md": "two"})
    assert [path.name for path in tmp_path.iterdir()] == ["b.md"]


@pytest.mark.parametrize("target", ["file", "folder", "nothing"])
def test_a_link_is_replaced_and_not_followed(tmp_path, target):
    (tmp_path / "file").write_text("mine", encoding="utf-8")
    (tmp_path / "folder").mkdir()
    out = tmp_path / "out"
    out.mkdir()
    (out / "a.md").symlink_to(tmp_path / target)
    write_files(out, {"a.md": "one"})
    assert not (out / "a.md").is_symlink()
    assert _content(out) == {"a.md": "one"}
    assert (tmp_path / "file").read_text(encoding="utf-8") == "mine"
    assert list((tmp_path / "folder").iterdir()) == []
    assert not (tmp_path / "nothing").exists()


@pytest.mark.skipif(getattr(os, "geteuid", lambda: 0)() == 0, reason="root may write in any folder")
def test_a_run_in_a_folder_without_write_permission_is_refused_by_name(tmp_path, capsys):
    locked = tmp_path / "locked"
    locked.mkdir(mode=0o500)
    command = ["run", str(FIX / "model"), "--framework", "d3", "--mode", "walk"]
    command += ["--answers", str(FIX / "answers-d3-walk.yaml"), "--out", str(locked / "first")]
    try:
        assert cli.main(command) == 2
        assert list(locked.iterdir()) == []
    finally:
        locked.chmod(0o700)

    captured = capsys.readouterr()
    assert captured.out == ""
    [line] = captured.err.splitlines()
    assert line.startswith("classify: ")
    assert str(locked / "first") in line
