"""The present behaviour of `tools.bundle_gen` on the lines no other test runs.

Written before the lines are cleaned (own-code-repository-tools D-4): each test asserts what the
code does today.
"""

from tests.test_bundle_gen import _repo
from tools.bundle_gen import gen
from tools.bundle_gen.__main__ import main


def test_an_orphan_folder_is_reported_once_without_its_content(tmp_path):
    repo = _repo(tmp_path)
    gen.write(repo)
    (repo / "bundles/b-one/stray/deeper").mkdir(parents=True)
    (repo / "bundles/b-one/stray/deeper/file.txt").write_text("x", encoding="utf-8")
    assert gen.gate_errors(repo) == ["orphan: bundles/b-one/stray"]


def test_unreleased_command_prints_the_paths_in_no_bundle(tmp_path, capsys):
    repo = _repo(tmp_path)
    (repo / "skills/s3").mkdir()
    (repo / "skills/s3/SKILL.md").write_text(
        "---\nname: s3\ndescription: x\n---\n", encoding="utf-8"
    )
    assert main(["unreleased", str(repo)]) == 0
    assert capsys.readouterr().out == "skills/s3\n"


def test_check_command_passes_on_renderings_in_sync(tmp_path, capsys):
    repo = _repo(tmp_path)
    gen.write(repo)
    assert main(["check", str(repo)]) == 0
    assert capsys.readouterr().out == "OK — bundle renderings in sync.\n"


def test_check_command_lists_each_gate_problem_and_fails(tmp_path, capsys):
    repo = _repo(tmp_path)
    gen.write(repo)
    (repo / "bundles/b-one/stray.txt").write_text("x", encoding="utf-8")
    assert main(["check", str(repo)]) == 1
    assert capsys.readouterr().out == (
        "FAIL — 1 bundle gate problem(s):\n  - orphan: bundles/b-one/stray.txt\n"
    )
