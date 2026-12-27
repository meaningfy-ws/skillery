"""Adversarial tests of the two hooks after their cleaning (`own-code-shipped-scripts` stage 9).

INV-1: `stop-gate.py` and `stage-feed.py` decide and print as before, also on input built to arm or
disarm them: transcript lines that quote a merge call, a marker folder already there or spoiled, a
`--repo` value that is a pattern or an option, a number too long to read, a note that tries to push
the problem lines out. INV-2: both import the standard library only. The scripts run as their own
tests run them, as `python -I` child processes with the fake `gh`, or are loaded for one function.
"""

import importlib.util
import json
import os
import stat
import sys

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from test_stage_feed import SCRIPT as FEED
from test_stage_feed import event, run, scenario
from test_stop_gate import MERGE, Gate, load_gate, stage
from test_stop_gate import SCRIPT as GATE

from tests.test_closeout_stage9_adversarial import imported

posix = pytest.mark.skipif(os.name == "nt", reason="POSIX modes and links")
long_numbers = pytest.mark.skipif(
    sys.version_info < (3, 11), reason="Python 3.10 reads a number of any length"
)
BROKEN = {"last_commit_files": ["a.py"]}  # a hand-over that blocks once the gate is armed
CALL = f"{MERGE} ci 540"
NO_MARKER = "stage gate: could not decide, no safe marker; hand-over of PR #540:"
gate_script = load_gate()


def load_feed():
    spec = importlib.util.spec_from_file_location("stage_feed_script", FEED)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


feed_script = load_feed()

# --- `stop-gate.py`: the marker folder already there, and its mode ---------------------------------


@posix
@pytest.mark.parametrize("mode", [0o700, 0o755, 0o777])
def test_a_marker_folder_already_there_keeps_its_mode_and_holds_once(tmp_path, mode):
    """The folder is made only when missing: one that exists is used as it is, never changed."""
    gate = Gate(tmp_path, stage(**BROKEN))
    gate.marker_dir.mkdir(parents=True)
    other = gate.marker("another-session")
    other.write_text("theirs")
    gate.marker_dir.chmod(mode)
    before = os.umask(0)
    try:
        first = gate.stop()
    finally:
        os.umask(before)
    second = gate.stop()
    assert first["decision"] == "block"
    assert second["systemMessage"].startswith("stage gate: the hand-over of PR #540 still has")
    assert stat.S_IMODE(gate.marker_dir.stat().st_mode) == mode
    assert stat.S_IMODE(gate.marker().stat().st_mode) == 0o600
    assert gate.marker().read_bytes() == b""
    assert other.read_text() == "theirs"
    assert sorted(p.name for p in gate.marker_dir.iterdir()) == ["another-session", "sess-1"]


def _a_file_in_its_place(gate: Gate) -> None:
    gate.state.mkdir(parents=True)
    gate.marker_dir.write_text("not a folder")


def _a_link_to_nowhere(gate: Gate) -> None:
    gate.state.mkdir(parents=True)
    gate.marker_dir.symlink_to(gate.root / "nowhere")


def _a_file_above_it(gate: Gate) -> None:
    gate.state.parent.mkdir(parents=True)
    gate.state.write_text("a file where a folder is expected")


def _a_folder_closed_to_writing(gate: Gate) -> None:
    gate.marker_dir.mkdir(parents=True)
    gate.marker_dir.chmod(0o500)


def tree(top) -> list[tuple[str, int]]:
    return sorted((str(p.relative_to(top)), p.lstat().st_mode) for p in top.rglob("*"))


@posix
@pytest.mark.parametrize(
    "spoil",
    [_a_file_in_its_place, _a_link_to_nowhere, _a_file_above_it, _a_folder_closed_to_writing],
)
def test_a_marker_folder_that_cannot_be_used_is_told_and_never_blocks(tmp_path, spoil):
    """INV-4 and INV-5: without a marker that can be written, no Stop is held, and nothing is made."""
    if os.geteuid() == 0:
        pytest.skip("root writes into a folder closed to writing")
    gate = Gate(tmp_path, stage(**BROKEN))
    spoil(gate)
    before = tree(gate.home)
    for _ in range(2):
        out = gate.stop()
        assert "decision" not in out
        assert out["systemMessage"].startswith(NO_MARKER)
    assert tree(gate.home) == before
    assert not (gate.root / "nowhere").exists()


# --- `stop-gate.py`: transcript lines built to arm or to disarm ------------------------------------


def _line(line_type="assistant", **over) -> str:
    item = {"type": "tool_use", "name": "Bash", "input": {"command": CALL}, **over}
    return json.dumps({"type": line_type, "message": {"content": [item]}})


def _text(line_type: str, content) -> str:
    return json.dumps({"type": line_type, "message": {"content": content}})


QUOTES = {
    "the result of a tool": _line(type="tool_result"),
    "a tool named in lower case": _line(name="bash"),
    "a tool with no name": _line(name=None),
    "text of the user": _text("user", [{"type": "text", "text": f"run {CALL}"}]),
    "text of the assistant": _text("assistant", [{"type": "text", "text": CALL}]),
    "content that is one string": _text("assistant", CALL),
    "an input that is one string": _line(input=CALL),
    "a list that is no message": json.dumps([_line(), CALL]),
}


@pytest.mark.parametrize("line", QUOTES.values(), ids=QUOTES.keys())
def test_a_line_that_quotes_a_merge_call_does_not_arm_the_gate(tmp_path, line):
    """Only the command of a `Bash` tool call counts: text that holds the same words reads no PR."""
    gate = Gate(tmp_path, stage(**BROKEN), commands=(), junk=[line])
    assert gate.stop() == {}
    assert not gate.marker_dir.exists()
    assert gate.fake.calls() == []


ARMING = [
    "{m} ci {n}",
    "{m} local-gates {n} make validate",
    "bash {m} ci {n}",
    '"{m}" ci "{n}"',
    "cd x && {m} ci {n}",
    "(cd x; {m} ci {n})",
    "X=$(echo a) {m} ci {n}",
]
NAMING = [  # the script is named, not run: the pull request read so far stays
    "echo {m} ci {n}",
    "grep -n '{m} ci {n}' log",
    "git commit -m '{m} ci {n}'",
    "gh pr comment 1 -b '{m} ci {n}'",
    "printf '%s' {m} ci {n}",
    "ls {n}",
]
NUMBERLESS = [  # the script is run with no readable number: no pull request is read any more
    "{m} ci",
    "{m} ci x{n}",
    "{m} ci ٥",
    "{m} local-gates",
]
JUNK = [*QUOTES.values(), "{not json", "", '{"message": 3}']
steps = st.one_of(
    st.tuples(st.just("arming"), st.sampled_from(ARMING), st.integers(1, 9999)),
    st.tuples(st.just("naming"), st.sampled_from(NAMING), st.integers(1, 9999)),
    st.tuples(st.just("numberless"), st.sampled_from(NUMBERLESS), st.integers(1, 9999)),
    st.tuples(st.just("junk"), st.sampled_from(JUNK), st.just(0)),
)


@settings(
    max_examples=300, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(st.lists(steps, max_size=8))
def test_the_last_call_that_runs_the_merge_check_names_the_pull_request(tmp_path, found):
    """INV-1 of the stage: the gate is armed by the last call that runs the script, whatever
    lines quote it or name it before, between and after."""
    lines, want = [], None
    for kind, form, n in found:
        if kind == "junk":
            lines.append(form)
            continue
        command = form.format(m=MERGE, n=n)
        item = {"type": "tool_use", "name": "Bash", "input": {"command": command}}
        lines.append(json.dumps({"type": "assistant", "message": {"content": [item]}}))
        want = {"arming": n, "naming": want, "numberless": None}[kind]
    path = tmp_path / "transcript.jsonl"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert gate_script.merged_pr(str(path)) == want


@long_numbers
def test_a_number_too_long_to_read_is_told_and_never_blocks(tmp_path):
    """INV-5: a call with 5,000 digits after the real one ends in a message, with no marker."""
    gate = Gate(tmp_path, stage(**BROKEN), commands=(CALL, f"{MERGE} ci {'9' * 5000}"))
    out = gate.stop()
    assert "decision" not in out
    assert out["systemMessage"].startswith("stage gate: could not decide (")
    assert not gate.marker_dir.exists()
    assert gate.fake.calls() == []


# --- `stage-feed.py`: a command line and a prompt built to make it read ----------------------------


@pytest.mark.parametrize(
    "repo",
    [
        ".*",
        "meaningfy-ws/skiller.",
        "meaningfy-ws/skillery|x",
        "(meaningfy-ws/skillery)",
        "meaningfy-ws/skillery/pull/540#",
        "--repo",
        "-R",
        "--help",
    ],
)
def test_a_repo_value_is_compared_as_text_never_as_a_pattern_or_an_option(tmp_path, repo):
    """The merge event is of another repository than the one named: nothing is read or printed."""
    done, fake = run(tmp_path, scenario(), args=["--repo", repo])
    assert (done.stdout, done.stderr) == ("", "")
    assert fake.calls() == []


@long_numbers
def test_a_pull_request_number_too_long_to_read_is_one_stderr_line(tmp_path):
    done, fake = run(tmp_path, scenario(), prompt=event("9" * 5000))
    assert done.stdout == ""
    assert done.stderr.startswith("stage-feed: ")
    assert done.stderr.count("\n") == 1
    assert fake.calls() == []


def _full_body(sections: dict) -> list[str]:
    body: list[str] = []
    for name in ("Prompt", "Next", "Open", "Held until"):
        text = sections[name].strip()
        if text or name != "Held until":
            body += [f"## {name}", *text.splitlines()]
    return body


section_text = st.one_of(
    st.text(max_size=200),
    st.lists(st.text(max_size=20), max_size=90).map("\n".join),
    st.builds(lambda piece, times: piece * times, st.sampled_from("a \n"), st.integers(0, 9000)),
    st.sampled_from(["No stage may start until the hand-over is fixed.", "Problem: none"]),
)
problem_text = st.text(st.characters(exclude_characters="\n"), max_size=700)


@settings(max_examples=200, deadline=None)
@given(
    sections=st.fixed_dictionaries(
        {name: section_text for name in ("Prompt", "Next", "Open", "Held until")}
    ),
    problems=st.lists(problem_text, max_size=30),
)
def test_no_note_pushes_a_problem_line_out_of_what_is_told(sections, problems):
    """Whatever the note holds, each problem keeps its line at the end, a cut is said, and the
    text stays within its bounds."""
    text = feed_script.render("demo", 540, "the note", problems, lambda _note, name: sections[name])
    told = text.split("\n")
    width = min(500, 6000 // max(len(problems), 1))
    tail = [f"Problem: {p}"[:width] for p in problems]
    tail += ["No stage may start until the hand-over is fixed."] if problems else []
    body = told[1 : len(told) - len(tail)]
    assert told[0] == "Stage hand-over of openspec/changes/demo from PR #540:"
    assert told[len(told) - len(tail) :] == tail
    assert body == _full_body(sections) or body[-1] == "(cut: read the note for the rest)"
    assert len(body) <= max(60 - 1 - len(tail), 1)
    assert len(text) <= 8000 + 1


# --- INV-2: the imports ------------------------------------------------------------------------------


@pytest.mark.parametrize("script", [FEED, GATE], ids=["stage-feed.py", "stop-gate.py"])
def test_a_hook_imports_the_standard_library_only(script):
    assert imported(script) - set(sys.stdlib_module_names) == set()
