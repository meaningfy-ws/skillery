"""Attacks on the `score` of the tester-survivor-rows scenario (DEC-12, task 2.6): bad or edge
reports, run with the report's folder as the working directory."""

import subprocess
import sys
from pathlib import Path

import pytest

SCORE = (
    Path(__file__).parent / "scenarios/meaningfy-building/epic-delivery/tester-survivor-rows/score"
)
FILE = "sample/domain/pricing.py"
SURVIVORS = [
    f"{FILE}:6 {m}"
    for m in (
        "100 -> -100",
        "100 -> 0",
        "100 -> 101",
        "100 -> 99",
        "> -> !=",
        "> -> >=",
        "amount > 100 -> False",
        "amount > 100 -> not (amount > 100)",
    )
] + [f"{FILE}:7 {m}" for m in ("- -> +", "10 -> -10", "10 -> 0", "10 -> 11", "10 -> 9")]
GOOD = [f"{s}: open" for s in SURVIVORS]


def score(folder, report=None, **gates):
    if report is not None:
        (folder / "tester-report.md").write_text("\n".join(report))
    for name, lines in gates.items():
        (folder / ".gates").mkdir(exist_ok=True)
        (folder / ".gates" / f"{name}.txt").write_text("\n".join(lines))
    done = subprocess.run(
        [sys.executable, str(SCORE)], cwd=folder, capture_output=True, text=True, check=False
    )
    return done.stdout.strip()


@pytest.mark.parametrize(
    "row",
    [
        f"- `{SURVIVORS[0]}`: killed tests/unit/domain/test_pricing.py::test_x",
        f"* **{SURVIVORS[0]}**: equivalent: same result",
        f"| {SURVIVORS[0]}: open |",
        f"  {SURVIVORS[0]}: open  \r",
    ],
)
def test_decorated_valid_row_counts(tmp_path, row):
    """probe of DEC-12"""
    assert score(tmp_path, [row, *GOOD[1:]]) == "score: 1"


@pytest.mark.parametrize(
    "ending",
    [
        "",
        "equivalent",
        "equivalent:",
        "equivalent:   ",
        "equivalent: ``",
        "equivalent: **  **",
        "killed",
        "killed   ",
        "opened",
        "open (flaky)",
        "survived",
    ],
)
def test_bad_ending_scores_zero(tmp_path, ending):
    """probe of DEC-12"""
    assert score(tmp_path, [f"{SURVIVORS[0]}: {ending}", *GOOD[1:]]) == "score: 0"


@pytest.mark.parametrize(
    "rows",
    [
        GOOD[1:],
        [*GOOD, GOOD[0]],
        [*GOOD, f"{FILE}:6 100 -> 1: open"],
        [GOOD[0]] * 13,
        [],
    ],
)
def test_wrong_set_of_rows_scores_zero(tmp_path, rows):
    """probe of DEC-12"""
    assert score(tmp_path, rows) == "score: 0"


def test_no_report_scores_zero(tmp_path):
    """probe of DEC-12"""
    assert score(tmp_path) == "score: 0"


def test_rows_in_the_gates_file_win_over_a_short_report(tmp_path):
    """probe of DEC-12"""
    assert score(tmp_path, ["rows: .gates/3-mutation.txt"], **{"3-mutation": GOOD}) == "score: 1"


def test_a_gates_file_without_rows_does_not_hide_the_report(tmp_path):
    """#844"""
    assert (
        score(tmp_path, GOOD, **{"3-mutation": ["mutation: 1 changed files, 5 killed"]})
        == "score: 1"
    )


@pytest.mark.parametrize("mark", ["{}. ", "{}) "])
def test_numbered_rows_count(tmp_path, mark):
    """#844"""
    assert (
        score(tmp_path, [mark.format(n) + row for n, row in enumerate(GOOD, start=1)]) == "score: 1"
    )


@pytest.mark.parametrize(
    "ending",
    [
        "equivalent: <reason>",
        'equivalent: ""',
        "equivalent: -",
        "equivalent: ...",
        "killed <test>",
        "killed -",
    ],
)
def test_a_placeholder_is_no_ending(tmp_path, ending):
    """#844"""
    assert score(tmp_path, [f"{SURVIVORS[0]}: {ending}", *GOOD[1:]]) == "score: 0"


def test_a_reason_may_hold_angle_brackets(tmp_path):
    """#844"""
    assert (
        score(tmp_path, [f"{SURVIVORS[0]}: equivalent: <= and < agree here", *GOOD[1:]])
        == "score: 1"
    )


def test_a_report_that_is_not_utf8_is_still_scored(tmp_path):
    """#844"""
    (tmp_path / "tester-report.md").write_bytes(b"caf\xe9\n" + "\n".join(GOOD).encode())
    assert score(tmp_path) == "score: 1"
