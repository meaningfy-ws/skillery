"""The command line of concept-classification, on the invented fixture and scripted answers."""

import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import framework_files
from classifier.adapters.linkml_reader import read_model
from classifier.domain.types import AnswererError, ClassifierError
from classifier.entrypoints import cli

SKILL = Path(__file__).resolve().parents[1] / "skills" / "concept-classification"
FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"
ANSWERS = FIX / "answers-d3-walk.yaml"
RUN_FILES = {"run.yaml", "answers.jsonl", "results.jsonl", "report.md", "report-detail.md"}
CLASS_COUNT = 8
HELP_SECONDS = 60


def _placed(*more: str, model: Path = MODEL, answers: Path = ANSWERS) -> list[str]:
    """A run, in the default folder unless `more` says otherwise."""
    return [
        *("run", str(model), "--framework", "d3", "--mode", "walk"),
        *("--answerer", "scripted", "--answers", str(answers), *more),
    ]


def _command(out: Path, *more: str, model: Path = MODEL) -> list[str]:
    return _placed("--out", str(out), *more, model=model)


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


@pytest.fixture
def model(tmp_path) -> Path:
    """A copy of the model, in a folder that a run may write beside."""
    folder = tmp_path / "model"
    shutil.copytree(MODEL, folder)
    return folder


def test_run_writes_its_folder_and_changes_nothing_else(tmp_path, capsys):
    """Scenario: The baseline walk gives a readable report."""
    before, model_hash = _content(FIX), read_model([MODEL]).sha256
    assert cli.main(_command(tmp_path / "out")) == 0
    assert set(_content(tmp_path)) == {"out", *(f"out/{name}" for name in RUN_FILES)}
    assert capsys.readouterr() == (f"{tmp_path / 'out'}\n", "")
    assert len(_rows(tmp_path / "out")) == CLASS_COUNT
    assert _content(FIX) == before
    assert read_model([MODEL]).sha256 == model_hash


@pytest.mark.parametrize(
    ("given", "more", "name"),
    [(".", [], "run"), ("loans.yaml", ["--name", "first try"], "first try")],
    ids=["a-folder", "a-file-and-a-name"],
)
def test_the_default_folder_is_dated_and_beside_the_model(model, capsys, given, more, name):
    before = read_model([model]).sha256
    days = {datetime.now().astimezone().date()}
    assert cli.main(_placed("--class", "BookLoan", *more, model=model / given)) == 0
    days.add(datetime.now().astimezone().date())  # the run may cross midnight
    folder = Path(capsys.readouterr().out.removesuffix("\n"))
    assert folder in {model / "classification" / "runs" / f"{day}-{name}" for day in days}
    assert {path.name for path in folder.iterdir()} == RUN_FILES
    assert read_model([model]).sha256 == before


def test_class_limits_the_report_to_the_named_class(tmp_path):
    assert cli.main(_command(tmp_path / "out", "--class", "BookLoan")) == 0
    assert [row.split(" | ")[0] for row in _rows(tmp_path / "out")] == ["| BookLoan"]


def test_the_model_may_be_several_files_and_a_framework_named_twice_runs_once(tmp_path):
    command = _command(tmp_path / "out", "--framework", "d3", model=MODEL / "loans.yaml")
    command.insert(2, str(MODEL / "people.yaml"))
    assert cli.main(command) == 0
    assert len(_rows(tmp_path / "out")) == CLASS_COUNT


@pytest.fixture
def broken(tmp_path) -> Path:
    """A folder of wrong inputs."""
    folder = tmp_path / "broken"
    folder.mkdir()
    (folder / "prose.yaml").write_text("classes: {\nno: [schema", encoding="utf-8")
    return folder


@pytest.mark.parametrize(
    ("change", "named"),
    [
        (["--class", "Bookshop"], ["Bookshop"]),
        (["--framework", "astrology"], ["astrology", "d3"]),
        (["--framework", "../frameworks/d3"], ["../frameworks/d3"]),
        (["--answers", "{broken}/nowhere.yaml"], ["nowhere.yaml"]),
        (["--answers", "{broken}/prose.yaml"], ["prose.yaml"]),
        (["--out", "{broken}/prose.yaml/below"], ["prose.yaml"]),
    ],
    ids=[
        "unknown-class",
        "unknown-framework",
        "framework-by-path",
        "absent-answers",
        "broken-answers",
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


@pytest.mark.parametrize("name", ["", "../elsewhere"])
def test_a_name_that_is_no_folder_name_is_refused(model, capsys, name):
    before = _content(model)
    assert cli.main(_placed("--name", name, model=model)) == 2
    assert "--name" in _refusal(capsys)
    assert _content(model) == before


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


@pytest.mark.parametrize("out", ["model", ".", "model/loans.yaml", "link", "dangling", "new/.."])
def test_a_place_that_is_taken_is_refused_and_unchanged(tmp_path, model, capsys, out):
    (tmp_path / "link").symlink_to(model)
    (tmp_path / "dangling").symlink_to(tmp_path / "nowhere")
    before = _content(tmp_path)
    command = _command(tmp_path / "out", model=model)
    command[command.index("--out") + 1] = f"{tmp_path}/{out}"  # a Path would drop the "."
    assert cli.main(command) == 2
    assert "exists" in _refusal(capsys)
    assert _content(tmp_path) == before


def test_a_finished_run_is_never_written_over(tmp_path, capsys):
    """Scenario: An existing run folder is never overwritten."""
    assert cli.main(_command(tmp_path / "out")) == 0
    capsys.readouterr()
    before = _content(tmp_path)
    assert cli.main(_command(tmp_path / "out")) == 2
    assert "choose another name" in _refusal(capsys)
    assert _content(tmp_path) == before


def test_a_failed_ask_is_no_error_of_the_command():
    assert not issubclass(AnswererError, ClassifierError)


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["score"],
        ["run"],
        ["run", "model", "--framework", "d3"],
        _placed("--out", "out", "--name", "run"),
    ],
    ids=["nothing", "score", "run", "no-mode", "out-and-name"],
)
def test_a_wrong_command_line_prints_the_usage(capsys, arguments):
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
