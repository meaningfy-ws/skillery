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
from classifier.adapters.run_record import RunRecord
from classifier.domain.types import AnswererError, ClassifierError
from classifier.entrypoints import cli

SKILL = Path(__file__).resolve().parents[1] / "skills" / "concept-classification"
FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"
ANSWERS = FIX / "answers-d3-walk.yaml"
TREE_ANSWERS = FIX / "answers-d3-tree.yaml"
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


def _tree_command(out: Path, *more: str, answers: Path = TREE_ANSWERS) -> list[str]:
    """A run without `--mode`."""
    command = ["run", str(MODEL), "--framework", "d3", "--answers", str(answers)]
    return [*command, "--out", str(out), *more]


def test_a_run_gives_every_class_a_best_category_and_a_band(tmp_path, capsys):
    """Scenario: Every class gets a best category. Scenario: A finished run. Scenario: After a run."""
    before = _content(FIX)
    out = tmp_path / "out"
    assert cli.main(_tree_command(out)) == 0
    assert capsys.readouterr() == (f"{out}\n", "")
    assert set(_content(tmp_path)) == {"out", *(f"out/{name}" for name in RUN_FILES)}
    assert _content(FIX) == before

    lines = RunRecord(out).read_results()
    assert {line.label: (line.best, line.band) for line in lines} == {
        "BookCopy": ("non-agentive-physical-object", "firm"),
        "BookLoan": ("accomplishment", "leaning"),
        "LoanPeriod": ("time-interval", "leaning"),
        "CopyCondition": ("spatial-location", "weak"),
        "ReadingRoom": ("feature", "weak"),
        "LibraryReader": ("agentive-physical-object", "firm"),
        "YoungReader": ("agentive-physical-object", "weak"),
        "CardStanding": ("social-object", "leaning"),  # it has no definition
    }
    assert all(line.runner_up and line.assumption for line in lines)
    assert {line.label: line.outside for line in lines if line.outside} == {
        "CopyCondition": "1.3.1: No"
    }
    assert {line.label: line.missing for line in lines if line.missing} == {
        "YoungReader": ("1.1.2.1.2.2",)
    }
    for name in ("report.md", "report-detail.md"):
        text = (out / name).read_text(encoding="utf-8").lower()
        assert [words for words in ("no category", "cannot tell") if words in text] == []

    info = RunRecord(out).read_info()
    assert info.settings.mode == "tree"
    assert info.calls == len(RunRecord(out).read_tree_answers()) == CLASS_COUNT * 5


def _settings_file(folder: Path, text: str) -> Path:
    path = folder / "settings.yaml"
    path.write_text(text, encoding="utf-8")
    return path


FIVE_VALUES = '{"yes": 0.9, probably yes: 0.7, unclear: 0.4, probably no: 0.3, "no": 0.1}'


def test_the_settings_file_sets_the_run_and_the_command_line_wins(tmp_path):
    shutil.copy(FIX / "gold.yaml", tmp_path / "gold.yaml")
    path = _settings_file(
        tmp_path,
        f"scale: five\nscale_values: {FIVE_VALUES}\nruns: 3\nseed: 7\n"
        "band_limits: [0.7, 0.5, 0.6, 0.9, 0.8]\ncalibrated_from: gold.yaml\n",
    )
    command = _tree_command(tmp_path / "out", "--class", "BookCopy", "--settings", str(path))
    assert cli.main([*command, "--runs", "2"]) == 0

    info = RunRecord(tmp_path / "out").read_info()
    settings = info.settings
    assert (settings.scale, settings.runs, settings.seed, info.calls) == ("five", 2, 7, 2)
    assert (settings.scale_values["unclear"], settings.band_limits.weak_deciding) == (0.4, 0.7)
    assert settings.calibrated_from == str(tmp_path / "gold.yaml")
    assert "not calibrated" not in (tmp_path / "out/report.md").read_text(encoding="utf-8")


def test_the_scale_and_the_seed_may_come_from_the_command_line(tmp_path):
    more = ["--class", "BookCopy", "--scale", "five", "--seed", "0"]
    path = _settings_file(tmp_path, "seed: 7\n")
    assert cli.main(_tree_command(tmp_path / "out", *more, "--settings", str(path))) == 0
    settings = RunRecord(tmp_path / "out").read_info().settings
    assert (settings.scale, settings.seed) == ("five", 0)


@pytest.mark.parametrize(
    ("text", "named"),
    [
        ("mode: walk\n", ["mode", "band_limits"]),
        ("answers: a.yaml\nrunz: 3\n", ["answers", "runz"]),
        ("- runs\n", ["a name and a value"]),
        ("runs: 1\nruns: 2\n", ["runs"]),
        ("runs: 0\n", ["runs"]),
        ("band_limits: [0.6, 0.5]\n", ["band_limits"]),
        ("scale: six\n", ["scale"]),
        ("scale_values: {yes: 0.9, no: 0.1}\n", ["scale_values", "quotes"]),
        ('scale_values: {"yes": 0.9, "no": 0.1}\n', ["scale_values", "probably yes"]),
        ("calibrated_from: nowhere.yaml\n", ["nowhere.yaml"]),
        ("calibrated_from: settings.yaml\n", ["settings.yaml", "labelled_by"]),
        ("calibrated_from: 3\n", ["calibrated_from"]),
        ("? [runs, seed]\n: 3\n", ["unhashable"]),
    ],
    ids=[
        "barred",
        "two-names",
        "a-list",
        "twice",
        "no-run",
        "two-limits",
        "unknown-scale",
        "bare-yes-and-no",
        "words-missing",
        "no-gold-file",
        "not-a-gold-file",
        "gold-is-a-number",
        "list-as-a-key",
    ],
)
def test_a_wrong_settings_file_is_named_and_nothing_is_written(tmp_path, capsys, text, named):
    path = _settings_file(tmp_path, text)
    before = _content(tmp_path)
    assert cli.main(_tree_command(tmp_path / "out", "--settings", str(path))) == 2
    refusal = _refusal(capsys)
    assert [part for part in ("settings.yaml", *named) if part not in refusal] == []
    assert _content(tmp_path) == before


@pytest.mark.parametrize(
    "more",
    [["--runs", "3"], ["--seed", "0"], ["--scale", "four"], ["--settings", "some.yaml"]],
    ids=lambda more: more[0],
)
def test_an_option_of_the_tree_is_refused_with_the_walk(tmp_path, capsys, more):
    assert cli.main(_command(tmp_path / "out", *more)) == 2
    assert f"{more[0]}:" in _refusal(capsys)
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(("mode", "answers"), [("tree", TREE_ANSWERS), ("walk", ANSWERS)])
def test_two_files_of_one_name_with_one_class_are_refused(tmp_path, model, capsys, mode, answers):
    other = tmp_path / "other"
    other.mkdir()
    shutil.copy(MODEL / "loans.yaml", other)
    more = ["--mode", mode, "--out", str(tmp_path / "out")]
    command = _placed(*more, model=model, answers=answers)
    command.insert(2, str(other))
    assert cli.main(command) == 2
    refusal = _refusal(capsys)
    assert [part for part in ("BookCopy", "loans") if part not in refusal] == []
    assert not (tmp_path / "out").exists()


def test_the_answers_of_the_walk_are_refused_in_the_mode_tree(tmp_path, capsys):
    assert cli.main(_tree_command(tmp_path / "out", answers=ANSWERS)) == 2
    assert ANSWERS.name in _refusal(capsys)
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(
    ("more", "calls", "named"),
    [(["--max-calls", "7"], 7, "--max-calls 7"), (["--runs", "2"], 2, "BookLoan")],
    ids=["the-cap", "a-class-without-answers"],
)
def test_a_tree_run_that_stops_keeps_its_answers(tmp_path, capsys, more, calls, named):
    answers = TREE_ANSWERS
    if named == "BookLoan":
        answers = tmp_path / "partial.yaml"
        text = TREE_ANSWERS.read_text(encoding="utf-8")
        answers.write_text(text[: text.index("BookLoan:")], encoding="utf-8")
    out = tmp_path / "out"
    assert cli.main(_tree_command(out, *more, answers=answers)) == 2
    refusal = _refusal(capsys)
    assert [part for part in (named, str(out)) if part not in refusal] == []
    assert {path.name for path in out.iterdir()} == {"run.yaml", "answers.jsonl"}
    info = RunRecord(out).read_info()
    assert (info.calls, len(RunRecord(out).read_tree_answers())) == (calls, calls)
    assert info.ended is not None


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
    ids=["nothing", "score", "run", "no-answers", "out-and-name"],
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
