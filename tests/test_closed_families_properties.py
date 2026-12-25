"""Property of INV-1 of change `activity-test-profiles` (design D-11, D-50).

INV-1: a `CLOSED_FAMILIES` file has only `exists` or `accepted` rows, each `accepted` with a reason.
The property runs `closed_family_errors` over generated files in the 7-column form of
`skills/test-strategy/references/shaping.md`. CI has no Hypothesis and skips this file; TC-1..8 in
`tests/test_test_strategy.py` stay as the CI proof.
"""

import pytest

pytest.importorskip("hypothesis")

from hypothesis import example, given, settings, strategies as st  # noqa: E402

from tests.test_test_strategy import HEADER, closed_family_errors  # noqa: E402

NAME = "fam.md"
QUESTIONS = ["VAL", "VER", "ADQ", "ROB", "CLR", "RSK"]
PADDING = st.text(alphabet=" \t", max_size=3)
# Letters, digits, punctuation and symbols (non-ASCII included); no pipe, no separator, no line break.
WORDS = st.text(
    alphabet=st.characters(categories=("L", "N", "P", "S"), exclude_characters="|"),
    min_size=1,
    max_size=12,
)
VALID_STATUS = st.sampled_from(["exists", "accepted"])
INVALID_STATUS = st.one_of(
    st.sampled_from(
        [
            "Exists",
            "EXISTS",
            "Accepted",
            "ACCEPTED",
            "exist",
            "acceptd",
            "existss",
            "gap",
            "gap → C",
            "gap → X",
            "**exists**",
            "`accepted`",
            "exists.",
            "exists ✓",
            "éxists",
            "ехists",
            "",
            "-",
            "n/a",
        ]
    ),
    WORDS,
)
REASON = st.one_of(WORDS, st.just(""), st.text(alphabet=" \t", max_size=4))


@st.composite
def data_rows(draw):
    """One data row: its text and whether INV-1 holds for it (judged on the trimmed cells)."""
    status = draw(st.one_of(VALID_STATUS, INVALID_STATUS))
    reason = draw(REASON)
    delta = draw(
        st.sampled_from([0, 0, 0, 0, -3, -1, 1, 2])
    )  # cells beyond or short of the 7 columns
    cells = [
        draw(st.sampled_from(QUESTIONS)),
        "CHK-1 x",
        "`alpha`",
        "tool",
        "moment",
        "the developer",
        status,
    ]
    cells[1] = reason if status.strip() == "accepted" else cells[1]
    if delta < 0:
        del cells[2 : 2 - delta]
    elif delta > 0:
        cells[2:2] = ["extra"] * delta
    line = "|" + "|".join(draw(PADDING) + cell + draw(PADDING) for cell in cells) + "|"
    line = draw(PADDING) + line
    kept = delta == 0 and status.strip() in ("exists", "accepted")
    kept = kept and (status.strip() == "exists" or reason.strip() != "")
    return line, kept


@st.composite
def files(draw):
    """A file of zero to three tables (header and separator each, maybe no rows), prose between them."""
    eol = draw(st.sampled_from(["\n", "\r\n"]))
    parts, kept = [], []
    for _ in range(draw(st.integers(0, 3))):
        body = draw(st.lists(data_rows(), max_size=4))
        parts.append(HEADER.replace("\n", eol) + eol.join(line for line, _ in body))
        kept += [ok for _, ok in body]
    return (eol + eol).join(parts), kept


@settings(max_examples=300, deadline=None)
@given(files())
@example(("", []))  # an empty file
@example((HEADER, []))  # a header-only file
def test_inv_1_an_error_for_each_row_that_breaks_it_and_none_for_a_file_that_keeps_it(generated):
    """INV-1 over generated files: one error per breaking row, each naming file and row; none otherwise."""
    text, kept = generated
    errors = closed_family_errors(NAME, text)
    assert len(errors) == kept.count(False), (text, errors)
    assert all(e.startswith(f"{NAME}: row ") for e in errors)


@settings(max_examples=50, deadline=None)
@given(
    INVALID_STATUS.filter(lambda s: s.strip() not in ("exists", "accepted")),
    st.sampled_from(["---", ":--", "--:"]),
)
def test_inv_1_a_separator_line_after_a_breaking_row_does_not_hide_it(status, dashes):
    """Found defect: `rows` drops any row followed by a separator line, so it hides a breaking row from INV-1."""
    row = f"| VAL | CHK-1 x | `alpha` | tool | moment | the developer | {status} |"
    separator = "|" + f"{dashes}|" * 7
    text = HEADER + "\n".join([row, separator])
    assert closed_family_errors(NAME, text), text
