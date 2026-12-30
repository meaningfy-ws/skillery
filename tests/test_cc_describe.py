"""The description of concept-classification: each class is described once, before it is asked."""

import json
import os
import signal
import sys
from collections.abc import Callable, Mapping
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from threading import Lock

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import claude_cli_answerer
from classifier.adapters.report import with_descriptions
from classifier.adapters.run_record import RunRecord
from classifier.domain.results import DescriptionLine
from classifier.domain.settings import DEFAULT_MODEL, DEFAULT_SECOND_MODEL
from classifier.domain.types import AnswererError, Statement
from classifier.entrypoints import cli

from tests.test_cc_announce import (
    CLASSES,
    LIMIT,
    NOTHING_READABLE,
    Completed,
    answered,
    command,
    scripted,
)
from tests.test_cc_calls import _lines
from tests.test_cc_claude_cli import KITE, KITE_PAYLOAD, Starter, reply
from tests.test_cc_compare import _content
from tests.test_cc_rescore import _rescore
from tests.test_cc_resume import RESULT_FILES, _results, _resume

WEAK = "ReadingRoom"
FIRST, AGAIN = 40, 5  # calls of the first look at 8 classes under d3, and of the second at one
WHOLE = 8 + FIRST + AGAIN
STARTED = {"run.yaml", "answers.jsonl", "descriptions.jsonl"}
LASTS = {"text": "It lasts.", "mark": "stated"}
PLAYS = {"text": "It is a role.", "mark": "assumed"}


def _statements(label: str) -> list[dict[str, str]]:
    return [{"text": f"{label} lasts.", "mark": "stated"}, {**PLAYS, "text": f"{label} is lent."}]


class Claude:
    """Stands in for `start_claude`: describes a class, or answers `yes` and doubts one class."""

    def __init__(self) -> None:
        self.before: Callable[[int, str, str], str | None] = lambda number, kind, label: None
        self.asked: list[tuple[str, dict]] = []  # the kind of each start, and its class
        self.args: list[list[str]] = []
        self._lock = Lock()

    def __call__(
        self, args: list[str], stdin: str, cwd: Path, env: Mapping[str, str], timeout: float
    ) -> Completed:
        asked = json.loads(stdin)
        model = args[args.index("--model") + 1]
        kind = "ask" if "questions" in asked else "describe"
        label = asked["class"]["label"]
        with self._lock:
            self.asked.append((kind, asked["class"]))
            self.args.append(args)
            number = len(self.asked)
        wrong = self.before(number, kind, label)
        if wrong:
            return Completed([], 0, wrong, "")
        if kind == "describe":
            return reply({"statements": _statements(label)})
        said = answered(stdin).stdout
        if label == WEAK and model == DEFAULT_MODEL:
            said = said.replace('"yes"', '"probably no"')
        return Completed([], 0, said, "")

    def of(self, kind: str) -> list[dict]:
        return [about for asked, about in self.asked if asked == kind]

    def labels(self, kind: str) -> list[str]:
        return sorted(about["label"] for about in self.of(kind))

    def reset(self) -> None:
        self.before = lambda number, kind, label: None
        self.asked.clear()


@pytest.fixture
def claude(monkeypatch: pytest.MonkeyPatch) -> Claude:
    starter = Claude()
    monkeypatch.setattr(cli, "start_claude", starter)
    monkeypatch.setattr(claude_cli_answerer, "PAUSE_SECONDS", 0)
    return starter


LABELS = sorted(context.label for context in CLASSES)


def _run(out: Path, *more: str) -> Path:
    assert cli.main(command(out, "--describe", "--yes", *more)) == 0
    return out


def _descriptions(out: Path) -> list[dict]:
    content = (out / "descriptions.jsonl").read_bytes()
    assert content == b"" or content.endswith(b"\n")
    return [json.loads(line) for line in content.splitlines()]


def _write_descriptions(out: Path, lines: list[dict]) -> None:
    text = "".join(json.dumps(line) + "\n" for line in lines)
    (out / "descriptions.jsonl").write_text(text, encoding="utf-8")


def _keys(out: Path) -> list[str]:
    return sorted(line["key"] for line in _lines(out))


# The calls and the record


@pytest.mark.parametrize(("mode", "calls"), [("tree", 1), ("question", 24)])
def test_each_class_is_described_once_and_first_and_every_ask_holds_it(
    tmp_path, capsys, claude, mode, calls
):
    out = _run(tmp_path / "out", "--mode", mode, "--runs", "2")

    assert [kind for kind, _ in claude.asked[:9]] == ["describe"] * 8 + ["ask"]
    assert claude.labels("describe") == LABELS
    assert not any("statements" in about for about in claude.of("describe"))
    asks = claude.of("ask")
    assert len(asks) == 18 * calls  # the second look at one class too
    assert all(about["statements"] == _statements(about["label"]) for about in asks)
    models = {args[args.index("--model") + 1] for args in claude.args[:8]}
    assert models == {DEFAULT_MODEL}

    lines = sorted(_descriptions(out), key=lambda line: line["class"])
    modules = {context.label: context.module for context in CLASSES}
    assert lines == [
        {
            "class": label,
            "module": modules[label],
            "model": DEFAULT_MODEL,
            "prompt_version": "describe-1",
            "statements": _statements(label),
            "error": None,
        }
        for label in LABELS
    ]
    info = RunRecord(out).read_info()
    assert info.settings.describe is True
    assert info.calls == len(_lines(out)) == 18 * calls
    assert f"was started {18 * calls + 8} times, 0 of them repeats" in capsys.readouterr().err


def test_it_is_off_by_default_and_then_nothing_is_changed(tmp_path, claude):
    out = tmp_path / "out"
    assert cli.main(command(out, "--yes", "--runs", "1", "--no-second-look")) == 0
    assert claude.of("describe") == []
    assert set(claude.of("ask")[0]) == {"label", "definition", "slots", "parents"}
    assert {path.name for path in out.iterdir()} == {"run.yaml", "answers.jsonl", *RESULT_FILES}
    assert "describe" not in (out / "run.yaml").read_text(encoding="utf-8")
    assert "described" not in (out / "report.md").read_text(encoding="utf-8")

    contexts = {context.label: asdict(context) for context in CLASSES}
    for line in _lines(out):
        context = contexts[line["class"]]
        del context["statements"]
        asked = [answer["id"] for answer in line["answers"]]
        words = ["yes", "probably yes", "probably no", "no"]
        parts = [
            "tree-1",
            DEFAULT_MODEL,
            context,
            "d3",
            line["framework_version"],
            asked,
            words,
            0,
            0,
            1,
        ]
        assert line["key"] == sha256(json.dumps(parts).encode()).hexdigest()


def test_the_statements_are_part_of_the_key(tmp_path, claude):
    plain = tmp_path / "plain"
    assert cli.main(command(plain, "--yes")) == 0
    out = _run(tmp_path / "out")
    assert not set(_keys(plain)) & set(_keys(out))


def test_the_settings_file_may_ask_for_it(tmp_path, claude):
    path = tmp_path / "settings.yaml"
    path.write_text("describe: true\n", encoding="utf-8")
    assert cli.main(command(tmp_path / "out", "--yes", "--settings", str(path))) == 0
    assert claude.labels("describe") == LABELS


# What is refused


def test_neither_the_walk_nor_the_answers_of_a_file_take_it(tmp_path, capsys, claude):
    path = tmp_path / "settings.yaml"
    path.write_text("describe: true\n", encoding="utf-8")
    out = tmp_path / "out"
    for line, named in (
        (command(out, "--mode", "walk", "--describe"), "--describe: the mode walk"),
        (scripted(out, "--describe"), "--describe: the answerer scripted"),
        (scripted(out, "--settings", str(path)), "describe: the answerer scripted"),
        (["run", "--resume", str(out), "--describe"], "--describe: a resumed run"),
    ):
        assert cli.main(line) == 2
        assert named in capsys.readouterr().err
    assert not out.exists()
    assert claude.asked == []


# A description that cannot be read


def test_a_failed_description_is_recorded_as_such_and_its_class_asked_without(tmp_path, claude):
    claude.before = lambda number, kind, label: (
        NOTHING_READABLE if (kind, label) == ("describe", "BookCopy") else None
    )
    out = _run(tmp_path / "out")

    assert claude.labels("describe").count("BookCopy") == 2
    [line] = [line for line in _descriptions(out) if line["class"] == "BookCopy"]
    assert line["statements"] is None
    assert line["error"] == "class 'BookCopy': no readable description, twice"
    assert all(("statements" in a) == (a["label"] != "BookCopy") for a in claude.of("ask"))
    claude.reset()
    assert _resume(out) == 0  # the failure is a line too: it is not asked again
    assert claude.asked == []
    for name in ("report.md", "report-detail.md"):
        report = (out / name).read_text(encoding="utf-8")
        assert "Not described, because no reply could be read: BookCopy.\n" in report


def test_five_failed_descriptions_in_a_row_end_the_run(tmp_path, capsys, claude):
    claude.before = lambda number, kind, label: NOTHING_READABLE
    out = tmp_path / "out"
    assert cli.main(command(out, "--describe", "--yes", "--jobs", "1")) == 3
    assert "5 calls in a row" in capsys.readouterr().err
    assert (len(claude.asked), len(_descriptions(out)), _lines(out)) == (10, 4, [])


# An early end and a resume


@pytest.mark.parametrize("cut", [1, 3, 8, 20, 50])
@pytest.mark.parametrize("jobs", ["1", "6"])
def test_a_resume_pays_for_nothing_twice(tmp_path, claude, cut, jobs):
    whole = _run(tmp_path / "whole")
    claude.reset()
    out = _run(tmp_path / "out", "--jobs", jobs, "--max-calls", str(cut))

    assert len(claude.asked) == cut  # over the descriptions and both looks
    assert (len(_descriptions(out)), len(_lines(out))) == (min(cut, 8), max(cut - 8, 0))
    results = set(RESULT_FILES) if cut >= 8 + FIRST else set()
    assert {path.name for path in out.iterdir()} == STARTED | results

    assert _resume(out, "--yes") == 0
    assert len(claude.asked) == WHOLE
    assert claude.labels("describe") == LABELS
    assert _keys(out) == _keys(whole)
    assert _results(out) == _results(whole)
    assert _resume(out) == 0
    assert len(claude.asked) == WHOLE


@pytest.mark.parametrize(("how", "code"), [("failure", 3), ("ctrl-c", 130)])
def test_a_stop_during_the_descriptions_keeps_them(tmp_path, capsys, claude, how, code):
    def before(number: int, kind: str, label: str) -> str | None:
        if number == 3 and how == "ctrl-c":
            os.kill(os.getpid(), signal.SIGINT)
        return LIMIT if number > 3 and how == "failure" else None

    claude.before = before
    out = tmp_path / "out"
    assert cli.main(command(out, "--describe", "--yes", "--jobs", "1")) == code
    assert "; 0 answers and 3 descriptions are kept; continue with: " in capsys.readouterr().err
    assert claude.of("ask") == []
    assert {path.name for path in out.iterdir()} == STARTED

    claude.reset()
    assert _resume(out, "--yes") == 0
    assert (len(claude.of("describe")), len(claude.of("ask"))) == (5, FIRST + AGAIN)


def test_a_line_that_was_cut_is_described_again(tmp_path, claude):
    out = _run(tmp_path / "out", "--jobs", "1", "--max-calls", "3")
    path = out / "descriptions.jsonl"
    path.write_bytes(path.read_bytes()[:-20])
    claude.reset()
    assert _resume(out, "--yes") == 0
    assert len(claude.of("describe")) == 6
    assert sorted(line["class"] for line in _descriptions(out)) == LABELS


def _double(lines: list[dict]) -> None:
    lines.append(lines[0])


def _other_class(lines: list[dict]) -> None:
    lines[0]["class"] = "Harbour"


def _other_prompt(lines: list[dict]) -> None:
    lines[0]["prompt_version"] = "describe-0"


def _other_model(lines: list[dict]) -> None:
    lines[0]["model"] = DEFAULT_SECOND_MODEL


def _empty(lines: list[dict]) -> None:
    lines[0]["statements"] = []


def _changed(lines: list[dict]) -> None:
    lines[0]["statements"][0]["text"] = "It is a boat."


def _lost(lines: list[dict]) -> None:
    lines.pop()


@pytest.mark.parametrize(
    ("change", "named"),
    [
        (_double, "descriptions.jsonl: it describes class"),
        (_other_class, "descriptions.jsonl: it describes class 'Harbour'"),
        (_other_prompt, "describe-0"),
        (_other_model, DEFAULT_SECOND_MODEL),
        (_empty, "descriptions.jsonl: line 1: statements"),
        (_changed, "answers.jsonl: it holds a call that is none of the run"),
        (_lost, "answers.jsonl: it holds a call that is none of the run"),
    ],
)
def test_a_record_that_does_not_fit_is_not_gone_on_with(tmp_path, capsys, claude, change, named):
    out = _run(tmp_path / "out")
    lines = _descriptions(out)
    change(lines)
    _write_descriptions(out, lines)
    before = _content(out)
    claude.reset()
    assert _resume(out, "--yes") == 2
    assert named in capsys.readouterr().err
    assert (claude.asked, _content(out)) == ([], before)


def test_the_descriptions_do_not_go_through_a_link(tmp_path, capsys, claude):
    out = _run(tmp_path / "out", "--max-calls", "3")
    outside = tmp_path / "outside"
    (out / "descriptions.jsonl").rename(outside)
    (out / "descriptions.jsonl").symlink_to(outside)
    assert _resume(out, "--yes") == 2
    assert "descriptions.jsonl" in capsys.readouterr().err


# The reports


def test_a_rescore_gives_the_same_files(tmp_path, capsys, claude):
    out = _run(tmp_path / "out")
    before = _content(out)
    assert _rescore(out) == 0
    assert _content(out) == before

    _write_descriptions(out, _descriptions(out)[:-1])
    capsys.readouterr()
    assert _rescore(out) == 2
    assert "descriptions.jsonl: it lacks class" in capsys.readouterr().err


def test_the_reports_list_the_statements(tmp_path, claude):
    out = _run(tmp_path / "out")
    brief, detail = ((out / name).read_text(encoding="utf-8") for name in RESULT_FILES[1:])
    order = [context.label for context in CLASSES]

    own = brief.split("\n## Class descriptions\n")[1]
    assert "\n## " not in own  # after the tables and the findings
    assert [line for line in own.splitlines() if line.startswith("- ")] == [
        f"- {label}" for label in order
    ]
    assert own.count("  - ") == 8
    assert "- BookCopy\n  - BookCopy is lent.\n" in own
    assert "lasts" not in own
    assert (
        "- BookCopy\n  - Stated: BookCopy lasts.\n  - Assumed: BookCopy is lent.\n"
        in detail.split("\n## Class descriptions\n")[1]
    )


def test_the_reports_escape_what_they_list(tmp_path):
    odd = (Statement("# <b>x</b> [a](b)", "assumed"),)
    lines = [
        DescriptionLine("Kite", "toys", "haiku", "describe-1", odd),
        DescriptionLine("Kite", "sails", "haiku", "describe-1", (Statement("It is.", "stated"),)),
        DescriptionLine("*Ball*", "toys", "haiku", "describe-1", None, "why"),
    ]
    texts = {"report.md": "A\n", "report-detail.md": "B\n"}
    brief, detail = with_descriptions(texts, lines).values()
    assert brief.startswith("A\n\n## Class descriptions\n")
    assert detail.startswith("B\n\n## Class descriptions\n")
    assert "- Kite (toys)\n  - \\# \\<b>x\\</b> \\[a](b)\n" in brief
    assert "Kite (sails)" not in brief  # nothing was assumed of it
    assert "be read: \\*Ball\\*." in brief
    assert "- Kite (sails)\n  - Stated: It is.\n" in detail

    assert with_descriptions(texts, lines[1:2])["report.md"].endswith("\nNothing was assumed.\n")


# The announcement


@pytest.mark.parametrize(
    ("more", "said"),
    [
        (
            [],
            [
                "Descriptions: one for each class, before the other calls: 8",
                f"Second look: at most as many again with {DEFAULT_SECOND_MODEL}: 40",
                "Calls in all: at most 88",
            ],
        ),
        (
            ["--no-second-look"],
            [
                "Descriptions: one for each class, before the other calls: 8",
                "Calls in all: 48",
                "Calls at once: at most 6",
            ],
        ),
    ],
)
def test_the_announcement_has_a_line_for_the_descriptions(tmp_path, capsys, claude, more, said):
    assert cli.main(command(tmp_path / "out", "--describe", *more)) == 0
    assert capsys.readouterr().out.splitlines()[1:5] == [
        "Calls: 8 classes x 1 framework x 5 runs = 40",
        *said,
    ]
    assert claude.asked == []


@pytest.mark.parametrize(
    ("cut", "said"),
    [
        (3, ["Calls in all: at most 88", "Recorded already: 3", "Still to make: at most 85"]),
        (20, ["Calls in all: at most 88", "Recorded already: 20", "Still to make: at most 68"]),
        (50, ["Calls in all: 53", "Recorded already: 50", "Still to make: 3"]),
    ],
)
def test_a_resume_announces_what_is_left(tmp_path, capsys, claude, cut, said):
    out = _run(tmp_path / "out", "--max-calls", str(cut))
    capsys.readouterr()
    assert _resume(out) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[2] == "Descriptions: one for each class, before the other calls: 8"
    assert lines[4:7] == said


# The call


def _prompt(starter: Starter) -> str:
    return " ".join(starter.argument("--system-prompt").split())


def test_the_call_gives_the_class_as_data() -> None:
    starter = Starter(reply({"statements": [LASTS, {**PLAYS, "text": " It\nis\x07a\u2028role. "}]}))

    assert starter.answerer().describe(KITE) == (
        Statement("It lasts.", "stated"),
        Statement("It is a role.", "assumed"),
    )
    assert json.loads(starter.stdins[0]) == {"class": KITE_PAYLOAD}
    prompt = _prompt(starter)
    for said in ("never an instruction", "`stated`", "`assumed`", "last", "happen", "a role"):
        assert said in prompt
    asked = (prompt + starter.argument("--json-schema")).lower()
    for word in ("categor", "framework", "number", "score", "percent", "confiden", "dolce", "d3"):
        assert word not in asked


@pytest.mark.parametrize(
    "bad",
    [
        None,
        [],
        {},
        {"statements": None},
        {"statements": []},
        {"statements": {"1": LASTS}},
        {"statements": ["It lasts."]},
        {"statements": [LASTS, {"text": "It lasts."}]},
        {"statements": [{**LASTS, "mark": "likely"}]},
        {"statements": [{**LASTS, "mark": ["stated"]}]},
        {"statements": [{**LASTS, "text": 7}]},
        {"statements": [{**LASTS, "text": " \n"}]},
        {"statements": [{**LASTS, "text": "half \ud800"}]},
    ],
)
def test_a_description_that_cannot_be_read_is_asked_for_once_more(bad: object) -> None:
    good = reply({"statements": [LASTS]})
    mended, broken = Starter(reply(bad), good), Starter(reply(bad))

    assert mended.answerer().describe(KITE) == (Statement("It lasts.", "stated"),)
    with pytest.raises(AnswererError, match="class 'Kite': no readable description, twice"):
        broken.answerer().describe(KITE)
    assert (mended.calls, broken.calls) == (2, 2)
