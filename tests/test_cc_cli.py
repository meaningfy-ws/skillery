"""The command line of concept-classification, on the invented fixture and scripted answers."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import framework_files
from classifier.adapters.linkml_reader import read_model
from classifier.domain.types import Answer, AnswererError, Ask, ClassContext, ClassifierError
from classifier.entrypoints import cli

SKILL = Path(__file__).resolve().parents[1] / "skills" / "concept-classification"
FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"
ANSWERS = FIX / "answers-d3-walk.yaml"
CLASS_COUNT = 8
HELP_SECONDS = 60


def _command(out: Path, *more: str, model: Path = MODEL, answers: Path = ANSWERS) -> list[str]:
    return [
        *("run", str(model), "--framework", "d3", "--mode", "walk"),
        *("--answerer", "scripted", "--answers", str(answers), "--out", str(out), *more),
    ]


def _content(folder: Path) -> dict[str, bytes | None]:
    """Every path below the folder with its bytes, None for a folder."""
    return {
        str(path.relative_to(folder)): path.read_bytes() if path.is_file() else None
        for path in folder.rglob("*")
    }


def _rows(out: Path) -> list[str]:
    lines = (out / "report.md").read_text(encoding="utf-8").splitlines()
    return lines[lines.index("|---|---|") + 1 :]


def _refusal(capsys: pytest.CaptureFixture[str]) -> str:
    """The one line a refused command prints."""
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("classify: ")
    assert captured.err.count("\n") == 1
    return captured.err


def test_run_writes_the_two_reports_and_changes_nothing_else(tmp_path):
    """Scenario: The baseline walk gives a readable report."""
    before, model_hash = _content(FIX), read_model([MODEL]).sha256
    assert cli.main(_command(tmp_path / "out")) == 0
    assert set(_content(tmp_path)) == {"out", "out/report.md", "out/report-detail.md"}
    assert len(_rows(tmp_path / "out")) == CLASS_COUNT
    assert _content(FIX) == before
    assert read_model([MODEL]).sha256 == model_hash


def test_a_folder_that_exists_keeps_its_other_files(tmp_path):
    (tmp_path / "notes.md").write_text("mine", encoding="utf-8")
    assert cli.main(_command(tmp_path)) == 0
    assert set(_content(tmp_path)) == {"notes.md", "report.md", "report-detail.md"}
    assert (tmp_path / "notes.md").read_text(encoding="utf-8") == "mine"


def test_class_limits_the_report_to_the_named_class(tmp_path):
    assert cli.main(_command(tmp_path, "--class", "BookLoan")) == 0
    assert [row.split(" | ")[0] for row in _rows(tmp_path)] == ["| BookLoan"]


def test_the_model_may_be_several_files_and_a_framework_named_twice_runs_once(tmp_path):
    command = _command(tmp_path, "--framework", "d3", model=MODEL / "loans.yaml")
    command.insert(2, str(MODEL / "people.yaml"))
    assert cli.main(command) == 0
    assert len(_rows(tmp_path)) == CLASS_COUNT


def test_the_output_may_be_a_folder_inside_the_models_folder(tmp_path):
    model = tmp_path / "model"
    shutil.copytree(MODEL, model)
    assert cli.main(_command(model / "classification", model=model)) == 0
    assert set(_content(model)) == {
        "loans.yaml",
        "people.yaml",
        "classification",
        "classification/report.md",
        "classification/report-detail.md",
    }


@pytest.fixture
def broken(tmp_path) -> Path:
    """A folder of wrong inputs."""
    folder = tmp_path / "broken"
    folder.mkdir()
    (folder / "prose.yaml").write_text("classes: {\nno: [schema", encoding="utf-8")
    (folder / "no-answer.yaml").write_text("BookCopy: {}\n", encoding="utf-8")
    return folder


@pytest.mark.parametrize(
    ("change", "named"),
    [
        (["--class", "Bookshop"], ["Bookshop"]),
        (["--framework", "astrology"], ["astrology", "d3"]),
        (["--framework", "../frameworks/d3"], ["../frameworks/d3"]),
        (["--answers", "{broken}/nowhere.yaml"], ["nowhere.yaml"]),
        (["--answers", "{broken}/prose.yaml"], ["prose.yaml"]),
        (["--answers", "{broken}/no-answer.yaml"], ["BookCopy", "'1'"]),
        (["--max-calls", "3"], ["--max-calls", "3"]),
        (["--out", "{broken}/prose.yaml"], ["--out", "prose.yaml"]),
        (["--out", "{broken}/prose.yaml/below"], ["--out", "below"]),
    ],
    ids=[
        "unknown-class",
        "unknown-framework",
        "framework-by-path",
        "absent-answers",
        "broken-answers",
        "missing-answer",
        "call-cap",
        "out-is-a-file",
        "out-below-a-file",
    ],
)
def test_a_refused_run_names_the_cause_and_writes_nothing(tmp_path, broken, capsys, change, named):
    before = _content(tmp_path)
    more = [part.format(broken=broken) for part in change]
    assert cli.main(_command(tmp_path / "out", *more)) == 2
    refusal = _refusal(capsys)
    assert [name for name in named if name not in refusal] == []
    assert _content(tmp_path) == before


@pytest.mark.parametrize("name", ["nowhere", "prose.yaml"])
def test_a_wrong_model_is_named(tmp_path, broken, capsys, name):
    assert cli.main(_command(tmp_path / "out", model=broken / name)) == 2
    assert name in _refusal(capsys)
    assert not (tmp_path / "out").exists()


def test_a_broken_framework_file_is_named(tmp_path, broken, capsys, monkeypatch):
    (broken / "d3.yaml").write_text("id: d3\n", encoding="utf-8")
    monkeypatch.setattr(framework_files, "FRAMEWORKS", broken)
    assert cli.main(_command(tmp_path / "out")) == 2
    assert "d3.yaml" in _refusal(capsys)
    assert not (tmp_path / "out").exists()


def test_a_folder_without_write_permission_is_refused(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(os, "access", lambda *_args: False)
    assert cli.main(_command(tmp_path / "out")) == 2
    assert "not writable" in _refusal(capsys)
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(
    ("model", "out"),
    [("model", "model"), ("model", "."), ("model/loans.yaml", "model"), ("model", "link")],
    ids=["the-folder", "its-parent", "the-folder-of-a-file", "through-a-link"],
)
def test_an_output_folder_that_holds_the_model_is_refused(tmp_path, capsys, model, out):
    shutil.copytree(MODEL, tmp_path / "model")
    (tmp_path / "link").symlink_to(tmp_path / "model")
    before = _content(tmp_path)
    assert cli.main(_command(tmp_path / out, model=tmp_path / model)) == 2
    assert "--out" in _refusal(capsys)
    assert _content(tmp_path) == before


@pytest.mark.parametrize("model", ["links", "links/loans.yaml"], ids=["a-folder", "a-file"])
@pytest.mark.parametrize("out", ["schema", "links"])
def test_an_output_folder_that_holds_a_linked_schema_or_its_link_is_refused(
    tmp_path, capsys, model, out
):
    shutil.copytree(MODEL, tmp_path / "schema")
    (tmp_path / "links").mkdir()
    for name in ("loans.yaml", "people.yaml"):
        (tmp_path / "links" / name).symlink_to(tmp_path / "schema" / name)
    before = _content(tmp_path)
    assert cli.main(_command(tmp_path / out, model=tmp_path / model)) == 2
    assert "holds the model" in _refusal(capsys)
    assert _content(tmp_path) == before


def test_the_folder_of_a_second_path_to_a_schema_is_refused_too(tmp_path, capsys):
    shutil.copytree(MODEL, tmp_path / "schema")
    (tmp_path / "links").mkdir()
    link = tmp_path / "links" / "loans.yaml"
    link.symlink_to(tmp_path / "schema" / "loans.yaml")
    command = _command(tmp_path / "links", model=tmp_path / "schema")
    command.insert(2, str(link))
    assert cli.main(command) == 2
    assert "holds the model" in _refusal(capsys)
    assert set(_content(tmp_path / "links")) == {"loans.yaml"}


def test_a_failed_ask_is_no_error_of_the_command():
    assert not issubclass(AnswererError, ClassifierError)


def test_an_answerer_that_is_down_ends_the_run_without_a_report(tmp_path, capsys, monkeypatch):
    class Down:
        def __init__(self, _path: Path):
            pass

        def answer(self, ask: Ask, context: ClassContext) -> Answer:
            raise AnswererError("no reply")

    monkeypatch.setattr(cli, "ScriptedAnswerer", Down)
    assert cli.main(_command(tmp_path / "out")) == 2
    assert "in a row" in _refusal(capsys)
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(
    "arguments", [[], ["score"], ["run"], ["run", "model", "--framework", "d3"]]
)
def test_an_incomplete_command_prints_the_usage(capsys, arguments):
    with pytest.raises(SystemExit) as stop:
        cli.main(arguments)
    assert stop.value.code == 2
    assert "usage: classify" in capsys.readouterr().err


def _script(skill: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(skill / "scripts" / "classify.py"), *arguments],
        capture_output=True,
        text=True,
        timeout=HELP_SECONDS,
        check=False,
    )


def test_the_script_prints_the_command_in_its_help():
    done = _script(SKILL, "--help")
    assert (done.returncode, done.stderr) == (0, "")
    assert "run" in done.stdout


def test_the_script_runs_through_a_linked_skill_folder(tmp_path):
    (tmp_path / "linked").symlink_to(SKILL)
    done = _script(tmp_path / "linked", *_command(tmp_path / "out"))
    assert (done.returncode, done.stderr) == (0, "")
    assert len(_rows(tmp_path / "out")) == CLASS_COUNT
