"""A run of concept-classification that asks `claude`: announced first, then capped by starts."""

import json
import subprocess
import sys
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import claude_cli_answerer
from classifier.adapters.framework_files import load_frameworks
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.run_record import RunRecord
from classifier.domain.settings import (
    DEFAULT_MODEL,
    DEFAULT_SECOND_MODEL,
    TreeSettings,
    WalkSettings,
)
from classifier.domain.types import BudgetExhaustedError
from classifier.entrypoints import cli
from classifier.services.calls import Budget
from classifier.services.count import count_run

FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"
CLASSES = read_model([MODEL]).classes
SCRIPTED = {
    "tree": FIX / "answers-d3-tree.yaml",
    "question": FIX / "answers-d3-tree.yaml",
    "walk": FIX / "answers-d3-walk.yaml",
}

Completed = subprocess.CompletedProcess[str]
NOTHING_READABLE = json.dumps({"structured_output": {}, "modelUsage": {"claude-haiku-9": {}}})
LIMIT = json.dumps({"is_error": True, "result": "Usage limit reached"})


def answered(stdin: str) -> Completed:
    """A good reply to any call: `yes` throughout, or the first option of a walk."""
    asked = json.loads(stdin)
    if "question" in asked:
        given = {"choice": asked["options"][0], "confidence": "high", "reason": "It is so."}
    else:
        given = {
            "answers": [
                {"question": ask["id"], "reason": "It is so.", "word": "yes"}
                if ask["answer_with"] == "word"
                else {
                    "question": ask["id"],
                    "reason": "It is so.",
                    "options": dict.fromkeys(ask["options"], "yes"),
                }
                for ask in asked["questions"]
            ]
        }
    reply = {"structured_output": given, "modelUsage": {"claude-haiku-9": {}}}
    return Completed([], 0, json.dumps(reply), "")


class Claude:
    """Stands in for `start_claude`: `replies` are the starts, by number, that go wrong."""

    def __init__(self) -> None:
        self.replies: Callable[[int], str | None] = lambda number: None
        self.args: list[list[str]] = []
        self.envs: list[Mapping[str, str]] = []

    def __call__(
        self, args: list[str], stdin: str, cwd: Path, env: Mapping[str, str], timeout: float
    ) -> Completed:
        self.args.append(args)
        self.envs.append(env)
        wrong = self.replies(len(self.args))
        return Completed([], 0, wrong, "") if wrong else answered(stdin)

    @property
    def starts(self) -> int:
        return len(self.args)


@pytest.fixture
def claude(monkeypatch: pytest.MonkeyPatch) -> Claude:
    starter = Claude()
    monkeypatch.setattr(cli, "start_claude", starter)
    monkeypatch.setattr(claude_cli_answerer, "PAUSE_SECONDS", 0)
    return starter


def command(out: Path, *more: str) -> list[str]:
    return [
        *("run", str(MODEL), "--framework", "d3", "--answerer", "claude"),
        *("--out", str(out), *more),
    ]


def scripted(out: Path, *more: str, mode: str = "tree") -> list[str]:
    return [
        *("run", str(MODEL), "--framework", "d3", "--mode", mode),
        *("--answers", str(SCRIPTED[mode]), "--out", str(out), *more),
    ]


@pytest.mark.parametrize(
    ("more", "count"),
    [
        ([], "8 classes x 1 framework x 5 runs = 40"),
        # d3 and the four tags of ontoclean are one call each
        (["--framework", "ontoclean"], "8 classes x 2 frameworks x 5 runs = 80"),
        # CardStanding has no definition, and is asked in the mode tree
        (["--class", "CardStanding", "--runs", "1"], "1 class x 1 framework x 1 run = 1"),
        (["--mode", "question"], "8 classes x 24 questions or tags x 5 runs = 960"),
        (
            ["--mode", "question", "--framework", "ontoclean", "--class", "CardStanding"],
            "1 class x 28 questions or tags x 5 runs = 140",
        ),
        # the longest path of d3 is 1, 1#1, 1#2, 1#3, 1.4, 1.4#1, 1.4#2, 1.4.3, 1.4.3#1, 1.4.3.2,
        # and CardStanding is not asked in the walk
        (["--mode", "walk"], "at most 7 classes with a definition x 10 questions or tags = 70"),
        # and 4 tags more
        (["--mode", "walk", "--framework", "ontoclean"], "x 14 questions or tags = 98"),
        (["--mode", "walk", "--class", "CardStanding"], "at most 0 classes with a definition"),
    ],
    ids=[
        *("tree", "two", "one-class", "question", "question-with-tags"),
        *("walk", "walk-with-tags", "walk-of-nothing"),
    ],
)
def test_a_run_is_announced_and_not_started(tmp_path, capsys, claude, more, count):
    """Scenario: A real run is announced before it starts."""
    assert cli.main(command(tmp_path / "out", *more)) == 0

    said, wrong = capsys.readouterr()
    assert count in said.splitlines()[1]
    assert wrong == ""
    assert claude.starts == 0
    assert list(tmp_path.iterdir()) == []


def test_the_announcement_says_what_the_run_will_do(tmp_path, capsys, claude):
    more = ["--model", "sonnet", "--jobs", "3", "--max-calls", "12"]
    assert cli.main(command(tmp_path / "out", *more)) == 0

    assert capsys.readouterr().out.splitlines() == [
        "This run asks the model sonnet through the `claude` command.",
        "Calls: 8 classes x 1 framework x 5 runs = 40",
        f"Second look: at most as many again with {DEFAULT_SECOND_MODEL}: 40",
        "Calls in all: at most 80",
        "Calls at once: at most 3",
        "A call whose reply cannot be read is made once more, one that fails at most twice more.",
        "These repeats come on top. They count towards --max-calls 12, which this start never "
        "passes.",
        "If the calls are more than that, the run stops there and can be resumed.",
        "The login that `claude` has now pays for them: a subscription, or, with a login to the "
        "Anthropic Console, an account billed for each use. This tool cannot see which.",
        "Nothing was asked. Add --yes to start.",
    ]


def test_the_defaults_are_announced(tmp_path, capsys, claude):
    assert cli.main(command(tmp_path / "out")) == 0

    said = capsys.readouterr().out
    assert f"the model {DEFAULT_MODEL}" in said
    assert "at once: at most 6" in said
    assert "--max-calls 2000" in said


@pytest.mark.parametrize("more", [[], ["--yes"]], ids=["announced", "started"])
@pytest.mark.parametrize(
    "refused",
    [
        (["--answers", "a.yaml"], "--answers: "),
        (["--model=-p"], "model: "),
        (["--model", "haiku\n"], "model: "),
        (["--model", "a b"], "model: "),
        (["--model", ""], "model: "),
        (["--class", "Bookshop"], "Bookshop"),
        (["--framework", "astrology"], "astrology"),
        (["--out", "{taken}"], "exists"),
        (["--out", "{taken}/file/below"], "file"),
        (["--mode", "walk", "--runs", "2"], "--runs: "),
        (["--mode", "walk", "--model", "a b"], "model: "),
    ],
)
def test_a_refusal_comes_before_any_announcement(tmp_path, capsys, claude, more, refused):
    change, named = refused
    (tmp_path / "file").write_text("", encoding="utf-8")
    line = command(tmp_path / "out", *more, *(part.format(taken=tmp_path) for part in change))
    assert cli.main(line) == 2

    said, wrong = capsys.readouterr()
    assert said == ""
    assert named in wrong
    assert claude.starts == 0
    assert [path.name for path in tmp_path.iterdir()] == ["file"]


def test_a_refusal_shows_no_control_character_of_a_name(tmp_path, capsys):
    name = "Gone\x1b]0;x\x07\u202e\u2066\x00"
    assert cli.main(scripted(tmp_path / "out", "--class", name)) == 2
    [wrong] = capsys.readouterr().err.splitlines()
    assert "Gone" in wrong
    assert wrong.isprintable()


@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_a_model_is_refused_with_the_answers_of_a_file(tmp_path, capsys, mode):
    assert cli.main(scripted(tmp_path / "out", "--model", "haiku", mode=mode)) == 2
    assert "--model: the answerer scripted" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


def test_a_model_in_the_settings_file_is_refused_with_the_answers_of_a_file(tmp_path, capsys):
    path = tmp_path / "settings.yaml"
    path.write_text("model: haiku\n", encoding="utf-8")
    assert cli.main(scripted(tmp_path / "out", "--settings", str(path))) == 2
    refusal = capsys.readouterr().err
    assert "settings.yaml" in refusal
    assert "model: the answerer scripted" in refusal


def test_the_settings_file_may_name_the_model_and_the_jobs(tmp_path, capsys, claude):
    path = tmp_path / "settings.yaml"
    path.write_text("model: opus\njobs: 2\n", encoding="utf-8")
    line = command(tmp_path / "out", "--settings", str(path))

    assert cli.main(line) == 0
    assert cli.main([*line, "--model", "sonnet", "--jobs", "4"]) == 0

    said = capsys.readouterr().out.splitlines()
    announced = [text for text in said if "the model" in text or "at once" in text]
    assert announced == [
        "This run asks the model opus through the `claude` command.",
        "Calls at once: at most 2",
        "This run asks the model sonnet through the `claude` command.",
        "Calls at once: at most 4",
    ]


def test_with_consent_the_calls_announced_are_made(tmp_path, capsys, claude, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "a-key")
    out = tmp_path / "out"
    assert cli.main(command(out, "--yes")) == 0

    assert claude.starts == 40
    assert capsys.readouterr() == (
        f"{out}\n",
        "classify: `claude` was started 40 times, 0 of them repeats\n",
    )
    assert [env for env in claude.envs if "ANTHROPIC_API_KEY" in env] == []
    assert {args[args.index("--model") + 1] for args in claude.args} == {DEFAULT_MODEL}
    assert len(RunRecord(out).read_results()) == 8

    raw = yaml.safe_load((out / "run.yaml").read_text(encoding="utf-8"))
    assert (raw["answered_by"], raw["models_reported"]) == (DEFAULT_MODEL, ["claude-haiku-9"])
    assert (raw["settings"]["model"], raw["settings"]["jobs"]) == (DEFAULT_MODEL, 6)
    assert raw["calls"] == 40
    assert [name for name in raw["settings"] if name.startswith("answers")] == []


def test_a_walk_makes_no_more_calls_than_announced(tmp_path, claude):
    out = tmp_path / "out"
    assert cli.main(command(out, "--mode", "walk", "--yes")) == 0

    assert 7 <= claude.starts <= 70
    assert len(RunRecord(out).read_answers()) == claude.starts
    settings = RunRecord(out).read_info().settings
    assert (settings.answerer, settings.model, settings.jobs) == ("claude", DEFAULT_MODEL, 6)


@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_consent_changes_nothing_for_the_answers_of_a_file(tmp_path, capsys, mode):
    out = tmp_path / "out"
    assert cli.main(scripted(out, "--yes", "--jobs", "2", mode=mode)) == 0

    assert capsys.readouterr() == (f"{out}\n", "")
    raw = yaml.safe_load((out / "run.yaml").read_text(encoding="utf-8"))
    assert raw["answered_by"] == "scripted"
    assert raw["settings"]["jobs"] == 2
    assert {"model", "models_reported"} & {*raw, *raw["settings"]} == {"model"}  # the LinkML model
    assert "model" not in raw["settings"]


@pytest.mark.parametrize("mode", ["tree", "walk"])
@pytest.mark.parametrize(
    "replies",
    [
        lambda number: None,
        lambda number: NOTHING_READABLE if number % 2 else None,  # each call is made twice
        lambda number: LIMIT if number % 3 else None,  # each call is made three times
    ],
    ids=["good", "unreadable", "failing"],
)
def test_the_starts_never_pass_the_cap(tmp_path, capsys, claude, mode, replies):
    claude.replies = replies
    out = tmp_path / "out"
    more = ["--mode", mode, "--jobs", "1", "--max-calls", "7", "--yes"]
    assert cli.main(command(out, *more)) == 0

    assert claude.starts == 7
    recorded = RunRecord(out).count_answers()
    counted, stopped = capsys.readouterr().err.splitlines()
    # the last starts may belong to a call that got no answer before the cap
    open_starts = 0 if recorded == 7 else 1
    repeats = 7 - recorded - open_starts
    assert counted == f"classify: `claude` was started 7 times, {repeats} of them repeats"
    assert "stopped at the cap --max-calls 7" in stopped


def test_a_command_that_keeps_failing_exits_3_and_keeps_the_answers(tmp_path, capsys, claude):
    claude.replies = lambda number: LIMIT if number > 4 else None
    out = tmp_path / "out"
    assert cli.main(command(out, "--jobs", "1", "--yes")) == 3

    counted, stopped = capsys.readouterr().err.splitlines()
    assert counted == "classify: `claude` was started 7 times, 2 of them repeats"
    assert "Usage limit reached" in stopped
    assert "4 answers are kept" in stopped
    assert {path.name for path in out.iterdir()} == {"run.yaml", "answers.jsonl"}
    info = RunRecord(out).read_info()
    assert (info.calls, info.models_reported) == (4, ("claude-haiku-9",))


def test_a_run_of_claude_is_rescored_without_a_call(tmp_path, claude):
    out = tmp_path / "out"
    assert cli.main(command(out, "--runs", "1", "--yes")) == 0
    results = (out / "results.jsonl").read_bytes()
    path = tmp_path / "settings.yaml"
    path.write_text("band_limits: [0.6, 0.5, 0.6, 0.9, 0.8]\n", encoding="utf-8")

    assert cli.main(["rescore", str(out), "--settings", str(path)]) == 0
    assert (out / "results.jsonl").read_bytes() == results
    assert RunRecord(out).read_info().models_reported == ("claude-haiku-9",)
    assert claude.starts == 8


def test_a_run_of_an_earlier_stage_gets_no_jobs_when_rescored(tmp_path):
    out = tmp_path / "out"
    assert cli.main(scripted(out)) == 0
    raw = yaml.safe_load((out / "run.yaml").read_text(encoding="utf-8"))
    del raw["settings"]["jobs"]
    (out / "run.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    path = tmp_path / "settings.yaml"
    path.write_text("band_limits: [0.7, 0.5, 0.6, 0.9, 0.8]\n", encoding="utf-8")

    assert cli.main(["rescore", str(out), "--settings", str(path)]) == 0
    again = yaml.safe_load((out / "run.yaml").read_text(encoding="utf-8"))
    raw["settings"]["band_limits"][0] = 0.7
    assert again == raw


def test_the_count_adds_the_longest_paths_of_the_frameworks():
    # 10 of d3, 4 of ufo-ontouml, 2 of rea, 2 of gist, and the 4 tags of ontoclean
    frameworks = load_frameworks(["d3", "ufo-ontouml", "rea", "gist", "ontoclean"])

    given = {"answerer": "scripted", "answers": "/x.yaml", "answers_sha256": "0"}
    walk = WalkSettings(mode="walk", **given)
    tree = TreeSettings(mode="tree", **given)
    assert count_run(walk, CLASSES, frameworks).total == 7 * 22
    assert count_run(tree, CLASSES, frameworks).total == 8 * 5 * 5


def test_threads_share_one_budget():
    budget = Budget(500)

    def spend(_: int) -> bool:
        try:
            budget.spend()
        except BudgetExhaustedError:
            return False
        return True

    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(spend, range(1000))) == budget.spent == 500
