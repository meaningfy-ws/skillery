"""The calls of concept-classification at once, under one cap, and every way a start ends early."""

import json
import os
import shlex
import signal
import subprocess
import sys
from collections.abc import Callable, Iterator, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from errno import ENOSPC
from itertools import count
from pathlib import Path
from threading import Barrier, Lock

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import claude_cli_answerer
from classifier.adapters.run_record import RunRecord
from classifier.adapters.scripted_answerer import ScriptError
from classifier.domain.results import TreeLine
from classifier.domain.types import AnswererDownError, BudgetExhaustedError
from classifier.entrypoints import cli
from classifier.services.calls import Budget, EndRequestedError, Pool

from tests.test_cc_announce import LIMIT, Completed, answered, command, scripted
from tests.test_cc_record import ANSWER, SECOND

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/concept-classification/scripts/classify.py"
LOGGED_OUT = json.dumps({"is_error": True, "api_error_status": 401})
SECONDS = 10  # the most a test waits for what is about to happen
JOBS = 6
TWO = ("--framework", "ontoclean")  # beside d3: a walk then has more than ten calls


class Claude:
    """Stands in for `start_claude`: every answer it returns has a reason of its own."""

    def __init__(self) -> None:
        self.before: Callable[[int], str | None] = lambda number: None  # may give a wrong reply
        self.starts = 0
        self.most_at_once = 0
        self.given: set[str] = set()
        self._at_once = 0
        self._lock = Lock()

    def __call__(
        self, args: list[str], stdin: str, cwd: Path, env: Mapping[str, str], timeout: float
    ) -> Completed:
        with self._lock:
            self.starts += 1
            number = self.starts
            self._at_once += 1
            self.most_at_once = max(self.most_at_once, self._at_once)
        try:
            wrong = self.before(number)
        finally:
            with self._lock:
                self._at_once -= 1
        if wrong:
            return Completed([], 0, wrong, "")
        reason = f"start {number}"
        with self._lock:
            self.given.add(reason)
        return Completed([], 0, answered(stdin).stdout.replace("It is so.", reason), "")


@pytest.fixture
def claude(monkeypatch: pytest.MonkeyPatch) -> Claude:
    starter = Claude()
    monkeypatch.setattr(cli, "start_claude", starter)
    monkeypatch.setattr(claude_cli_answerer, "PAUSE_SECONDS", 0)
    return starter


def _lines(out: Path) -> list[dict]:
    """The lines of the record, each of them whole."""
    content = (out / "answers.jsonl").read_bytes()
    assert content == b"" or content.endswith(b"\n")
    return [json.loads(line) for line in content.splitlines()]


def _recorded(out: Path) -> set[str]:
    return {line["answers"][0]["reason"] for line in _lines(out)}


def _assert_ended_early(out: Path) -> None:
    """The folder has no results, and `run.yaml` tells the end and the calls."""
    assert {path.name for path in out.iterdir()} == {"run.yaml", "answers.jsonl"}
    info = RunRecord(out).read_info()
    assert info.ended is not None
    assert info.calls == len(_lines(out))


def _advice(out: Path) -> str:
    kept = len(_lines(out))
    return (
        f"; {kept} {'answer is' if kept == 1 else 'answers are'} kept; "
        f"continue with: uv run {shlex.quote(str(SCRIPT))} run --resume {shlex.quote(str(out))}\n"
    )


# The calls at once


def test_forty_calls_at_once_give_forty_whole_lines(tmp_path, claude):
    out = tmp_path / "out"
    assert cli.main(command(out, "--jobs", str(JOBS), "--yes")) == 0

    lines = _lines(out)
    assert (claude.starts, len(lines), len({line["key"] for line in lines})) == (40, 40, 40)
    assert _recorded(out) == claude.given
    assert len(RunRecord(out).read_results()) == 8


@pytest.mark.parametrize("mode", ["tree", "walk"])
@pytest.mark.parametrize("jobs", [1, JOBS])
def test_as_many_calls_as_jobs_are_made_at_once(tmp_path, claude, mode, jobs):
    together = Barrier(jobs)

    def meet(number: int) -> None:
        if number <= jobs:
            together.wait(SECONDS)  # fails unless so many calls are in progress

    claude.before = meet
    assert cli.main(command(tmp_path / "out", "--mode", mode, "--jobs", str(jobs), "--yes")) == 0
    assert claude.most_at_once == jobs


@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_the_results_do_not_depend_on_the_order_of_the_answers(tmp_path, mode):
    out = tmp_path / "out"
    assert cli.main(scripted(out, mode=mode)) == 0
    names = ("results.jsonl", "report.md", "report-detail.md")
    before = [(out / name).read_bytes() for name in names]

    path = out / "answers.jsonl"
    path.write_bytes(b"".join(reversed(path.read_bytes().splitlines(keepends=True))))
    assert cli.main(["rescore", str(out)]) == 0
    assert [(out / name).read_bytes() for name in names] == before


def test_pieces_are_taken_only_as_they_are_needed():
    budget, taken = Budget(50), []

    def pieces() -> Iterator[Callable[[], object]]:
        for number in count():  # without an end
            taken.append(number)
            yield budget.spend

    with pytest.raises(BudgetExhaustedError):
        Pool(3, budget).run(pieces())
    assert budget.spent == 50
    assert len(taken) <= 50 + 3 + 1


# The cap


@pytest.mark.parametrize("jobs", [1, JOBS, 64])
@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_the_cap_ends_the_run_after_exactly_so_many_calls(tmp_path, capsys, claude, mode, jobs):
    out = tmp_path / "out"
    more = ["--mode", mode, *TWO, "--jobs", str(jobs), "--max-calls", "10", "--yes"]
    assert cli.main(command(out, *more)) == 0

    assert (claude.starts, len(claude.given)) == (10, 10)
    assert _recorded(out) == claude.given
    _assert_ended_early(out)
    assert capsys.readouterr() == (
        "",
        "classify: `claude` was started 10 times, 0 of them repeats\n"
        f"classify: stopped at the cap --max-calls 10{_advice(out)}",
    )


@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_the_cap_holds_for_the_answers_of_a_file(tmp_path, capsys, mode):
    out = tmp_path / "a run"
    assert cli.main(scripted(out, "--max-calls", "10", mode=mode)) == 0
    assert len(_lines(out)) == 10
    _assert_ended_early(out)
    wrong = capsys.readouterr().err
    assert wrong == f"classify: stopped at the cap --max-calls 10{_advice(out)}"
    assert f"--resume '{out}'" in wrong


@pytest.mark.parametrize("name", ["a  b", "a\nb", "a'b$(touch x)", "-rf", "a\x1b[1m\\é\u202e\nb"])
def test_a_shell_reads_the_command_to_continue_with_the_folder_as_given(tmp_path, capsys, name):
    out = tmp_path / name
    assert cli.main(scripted(out, "--max-calls", "10")) == 0
    [wrong] = capsys.readouterr().err.splitlines()
    assert wrong.isprintable()
    resume = wrong.split("continue with: ")[1]
    code = f'set -- {resume}; printf %s "${{@: -1}}"'
    read = subprocess.run(["bash", "-c", code], capture_output=True, cwd=tmp_path, check=True)
    assert read.stdout == os.fsencode(out)
    assert [path.name for path in tmp_path.iterdir()] == [name]


@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_repeats_made_at_once_count_towards_the_cap(tmp_path, claude, mode):
    together = Barrier(2)

    def fail_twice(number: int) -> str | None:
        if number <= 2:
            together.wait(SECONDS)  # so each of two calls fails once
            return LIMIT
        return None

    claude.before = fail_twice
    out = tmp_path / "out"
    more = ["--mode", mode, *TWO, "--jobs", "2", "--max-calls", "10", "--yes"]
    assert cli.main(command(out, *more)) == 0
    assert (claude.starts, len(claude.given)) == (10, 8)
    assert _recorded(out) == claude.given


def test_a_run_of_exactly_as_many_calls_as_the_cap_is_finished(tmp_path, claude):
    out = tmp_path / "out"
    assert cli.main(command(out, "--max-calls", "40", "--yes")) == 0
    assert claude.starts == 40
    assert len(RunRecord(out).read_results()) == 8


# A failure


@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_a_failing_command_keeps_the_answers_of_the_calls_in_progress(
    tmp_path, capsys, claude, mode
):
    together = Barrier(JOBS)

    def fail_the_last(number: int) -> str | None:
        if number <= JOBS:
            together.wait(SECONDS)
        return LOGGED_OUT if number == JOBS else None

    claude.before = fail_the_last
    out = tmp_path / "out"
    assert cli.main(command(out, "--mode", mode, "--jobs", str(JOBS), "--yes")) == 3

    assert len(claude.given) >= JOBS - 1
    assert _recorded(out) == claude.given
    _assert_ended_early(out)
    wrong = capsys.readouterr().err
    assert "HTTP 401" in wrong
    assert wrong.endswith(_advice(out))


def test_a_stop_cuts_the_pause_before_a_repeat_short(tmp_path, claude, monkeypatch):
    monkeypatch.setattr(claude_cli_answerer, "PAUSE_SECONDS", SECONDS * 100)
    together = Barrier(2)

    def fail(number: int) -> str | None:
        if number <= 2:
            together.wait(SECONDS)
            return LIMIT if number == 1 else LOGGED_OUT
        return None

    claude.before = fail
    assert cli.main(command(tmp_path / "out", "--jobs", "2", "--yes")) == 3
    assert claude.starts == 2


def test_an_unforeseen_error_surfaces_and_the_answers_are_kept(tmp_path, claude):
    together = Barrier(JOBS)

    def fail(number: int) -> None:
        if number <= JOBS:
            together.wait(SECONDS)
        if number == JOBS:
            raise RuntimeError("a bug")

    claude.before = fail
    out = tmp_path / "out"
    with pytest.raises(RuntimeError, match="a bug"):
        cli.main(command(out, "--yes"))
    assert len(claude.given) >= JOBS - 1
    assert _recorded(out) == claude.given
    _assert_ended_early(out)


def test_an_answer_that_cannot_be_written_ends_the_run(tmp_path, capsys, claude, monkeypatch):
    append = RunRecord.append_answer

    def full(record: RunRecord, line: TreeLine) -> None:
        if line.answers[0].reason == "start 5":
            raise OSError(ENOSPC, "No space left on device")
        append(record, line)

    monkeypatch.setattr(RunRecord, "append_answer", full)
    out = tmp_path / "out"
    assert cli.main(command(out, "--yes")) == 2
    assert _recorded(out) == claude.given - {"start 5"}
    _assert_ended_early(out)
    wrong = capsys.readouterr().err
    assert "No space left on device" in wrong
    assert wrong.endswith(_advice(out))


def _raising(error: BaseException, together: Barrier) -> Callable[[], None]:
    def piece() -> None:
        together.wait(SECONDS)
        raise error

    return piece


CAP, DOWN = BudgetExhaustedError("cap"), AnswererDownError("down")
SET_UP, BUG = ScriptError("set-up"), RuntimeError("bug")


@pytest.mark.parametrize(
    ("errors", "told"),
    [((CAP, DOWN), DOWN), ((CAP, DOWN, SET_UP), SET_UP), ((SET_UP, DOWN, BUG), BUG)],
    ids=["failure-over-cap", "set-up-over-both", "bug-over-all"],
)
@pytest.mark.parametrize("order", [1, -1])
def test_of_several_errors_the_gravest_is_told(errors, told, order):
    together = Barrier(len(errors))
    pieces = [_raising(error, together) for error in errors[::order]]
    with pytest.raises(type(told)) as raised:
        Pool(len(errors), Budget(100)).run(pieces)
    assert raised.value is told


def test_after_an_error_nothing_begins_and_what_is_in_progress_is_awaited():
    budget, done, together = Budget(100), [], Barrier(2)

    def slow() -> None:
        together.wait(SECONDS)
        budget.pause(SECONDS * 100)  # it ends with the error of the other
        done.append("slow")
        budget.spend()  # as the next question of a walk does

    pieces = [slow, _raising(DOWN, together), lambda: done.append("third")]
    with pytest.raises(AnswererDownError):
        Pool(2, budget).run(pieces)
    assert (done, budget.spent) == (["slow"], 0)


def test_no_pause_is_made_once_the_cap_is_reached():
    budget = Budget(1)
    budget.spend()
    budget.pause(SECONDS * 100)
    assert budget.spent == 1


# A request to end


def test_a_request_during_the_last_piece_leaves_the_work_complete():
    pool, done = Pool(1, Budget(1)), []

    def last() -> None:
        pool.request_end(gives_up=False)
        done.append("last")

    pool.run([last])
    assert done == ["last"]


@pytest.mark.parametrize("when", ["before", "during"])
def test_a_request_with_work_left_ends_it(when):
    pool, done = Pool(1, Budget(9)), []

    def first() -> None:
        pool.request_end(gives_up=False)
        done.append("first")

    if when == "before":
        pool.request_end(gives_up=False)
    with pytest.raises(EndRequestedError):
        pool.run([first, lambda: done.append("second")])
    assert done == ([] if when == "before" else ["first"])


# The sixth start sends the signal; every start waits until the command has taken note of it.
CHILD = """
import os, signal, sys
from threading import Event, Lock

sys.path[:0] = [{root!r}, {scripts!r}]
from classifier.entrypoints import cli
from tests.test_cc_announce import answered, command

noted, lock, numbers = Event(), Lock(), iter(range(1, 1000))

class Budget(cli.Budget):
    def close(self):
        super().close()
        noted.set()

def start(args, stdin, *rest):
    with lock:
        number = next(numbers)
    if number == 6:
        os.kill(os.getpid(), signal.{name})
    noted.wait({seconds})
    if number == 6 and {again}:
        os.kill(os.getpid(), signal.{name})
    if {hangs}:
        Event().wait()
    return answered(stdin)

cli.Budget, cli.start_claude = Budget, start
signal.signal(signal.SIGINT, signal.default_int_handler)  # a job in the background ignores it
sys.exit(cli.main(command({out!r}, "--mode", {mode!r}, "--jobs", "6", "--yes")))
"""


def _code(out: Path, name: str, mode: str, *, again: bool, hangs: bool) -> str:
    return CHILD.format(
        root=str(ROOT),
        scripts=str(SCRIPT.parent),
        seconds=SECONDS,
        out=str(out),
        name=name,
        mode=mode,
        again=again,
        hangs=hangs,
    )


def _child(out: Path, name: str, mode: str, *, again: bool, hangs: bool) -> tuple[int, str]:
    code = _code(out, name, mode, again=again, hangs=hangs)
    done = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=60, check=False
    )
    return done.returncode, done.stderr


@pytest.mark.parametrize(
    ("name", "mode", "again"),
    [("SIGINT", "tree", False), ("SIGTERM", "walk", False), ("SIGTERM", "tree", True)],
    ids=["ctrl-c", "sigterm", "sigterm-twice"],
)
def test_a_signal_lets_the_calls_in_progress_end(tmp_path, name, mode, again):
    out = tmp_path / "out"
    code, wrong = _child(out, name, mode, again=again, hangs=False)
    assert wrong == (
        "classify: ending: the calls in progress are awaited, because they are paid for; "
        "a second Ctrl-C gives up on them\n"
        "classify: `claude` was started 6 times, 0 of them repeats\n"
        f"classify: stopped on request{_advice(out)}"
    )
    assert (code, len(_lines(out))) == (130, 6)
    _assert_ended_early(out)


def test_a_second_ctrl_c_gives_up_the_calls_in_progress(tmp_path):
    out = tmp_path / "out"
    code, wrong = _child(out, "SIGINT", "tree", again=True, hangs=True)
    assert wrong.endswith(f"classify: stopped on request{_advice(out)}")
    assert (code, _lines(out)) == (130, [])
    _assert_ended_early(out)


@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_ctrl_c_loses_no_answer_when_nobody_reads_the_output_any_more(tmp_path, mode):
    """As in `2>&1 | tee log`: the same Ctrl-C ends `tee`."""
    out = tmp_path / "out"
    code = _code(out, "SIGINT", mode, again=False, hangs=False)
    reader, writer = os.pipe()
    os.close(reader)
    try:
        done = subprocess.run(
            [sys.executable, "-c", code], stdout=writer, stderr=writer, timeout=60, check=False
        )
    finally:
        os.close(writer)
    assert (done.returncode, len(_lines(out))) == (130, 6)
    _assert_ended_early(out)


def test_the_signals_have_their_old_meaning_after_a_run(tmp_path, claude):
    before = [signal.getsignal(number) for number in (signal.SIGINT, signal.SIGTERM)]
    assert cli.main(command(tmp_path / "out", "--runs", "1", "--yes")) == 0
    assert [signal.getsignal(number) for number in (signal.SIGINT, signal.SIGTERM)] == before


# The writer of the record


def test_threads_write_whole_lines_and_mend_a_cut_one_once(tmp_path):
    record = RunRecord.create(tmp_path / "run")
    record.append_answer(ANSWER)
    path = record.folder / "answers.jsonl"
    whole = path.read_bytes()
    path.write_bytes(whole + whole[:-30])

    again, together = RunRecord(record.folder), Barrier(8)

    def write(thread: int) -> None:
        together.wait(SECONDS)
        for number in range(25):
            again.append_answer(replace(SECOND, key=f"{thread}-{number}"))

    with ThreadPoolExecutor(8) as threads:
        list(threads.map(write, range(8)))
    first, *others = [line.key for line in RunRecord(record.folder).read_answers()]
    assert first == ANSWER.key
    assert sorted(others) == sorted(f"{t}-{n}" for t in range(8) for n in range(25))


def test_a_line_that_was_written_in_part_hides_no_later_one(tmp_path):
    resource = pytest.importorskip("resource")
    record = RunRecord.create(tmp_path / "run")
    record.append_answer(ANSWER)
    path = record.folder / "answers.jsonl"
    size = path.stat().st_size

    limits = resource.getrlimit(resource.RLIMIT_FSIZE)
    resource.setrlimit(resource.RLIMIT_FSIZE, (size + 20, limits[1]))  # as a disk that fills up
    try:
        with pytest.raises(OSError, match="too large"):
            record.append_answer(SECOND)
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, limits)

    assert path.stat().st_size == size + 20  # the write did stop half way
    record.append_answer(SECOND)
    assert RunRecord(record.folder).read_answers() == [ANSWER, SECOND]
