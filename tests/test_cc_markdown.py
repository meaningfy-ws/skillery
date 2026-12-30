"""The Markdown helpers of concept-classification: any text shows as written, on one line."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.markdown import cell, inline, line_start

PROSE = (
    "A copy, on a shelf: one well-bound object (or two); isn't it 1.5 kg? Yes! #3 of R&D, a -> b.",
    "The slot reader_name_2 = 5 > 4 + 1.",
    "5-fold, or 1.5 kg.",
)
HOSTILE = {
    "html": ("<script>x</script>", r"\<script>x\</script>"),
    "comment": ("<!-- gone -->", r"\<!-- gone -->"),
    "entity": ("&lt; &#60; &#x3C;", r"\&lt; \&#60; \&#x3C;"),
    "link": ("[a](https://example.org)", r"\[a](https\://example.org)"),
    "image": ("![a](x.png)", r"!\[a](x.png)"),
    "autolink": ("<https://example.org>", r"\<https\://example.org>"),
    "bare address": ("www.example.org", r"www\.example.org"),
    "stars": ("**a** *b*", r"\*\*a\*\* \*b\*"),
    "underscores": ("_a_ __b__ c_d", r"\_a\_ \_\_b\_\_ c_d"),
    "strike": ("~~a~~", r"\~\~a\~\~"),
    "code": ("`a` ```b", r"\`a\` \`\`\`b"),
    "backslash": (r"a\b \*c\*", r"a\\b \\\*c\\\*"),
    "terminal": ("a\x1b]0;b\x07 c\x00\x9bd\x7f", "a ]0;b c d"),
    "direction": ("a\u202ab\u202ec\u2066d\u2069", "a b c d"),
    "lines": (" a\n\n# b\r\n\t- c\u2028d ", "a # b - c d"),
}


@pytest.mark.parametrize("text", PROSE)
def test_prose_stays_as_it_is(text):
    assert [inline(text), cell(text), line_start(text)] == [text] * 3


@pytest.mark.parametrize(("text", "expected"), HOSTILE.values(), ids=HOSTILE.keys())
def test_markup_in_a_text_is_escaped_everywhere(text, expected):
    assert [inline(text), cell(text), line_start(text)] == [expected] * 3


@pytest.mark.parametrize(
    ("text", "expected"),
    [("a | b", r"a \| b"), (r"a\|b", r"a\\\|b"), ("|---|", r"\|---\|")],
    ids=["bar", "escaped-bar", "row"],
)
def test_a_bar_does_not_end_a_cell(text, expected):
    assert cell(text) == expected
    assert inline("a | b") == "a | b"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("# a", r"\# a"),
        ("> a", r"\> a"),
        ("- a", r"\- a"),
        ("+ a", r"\+ a"),
        ("---", r"\---"),
        ("===", r"\==="),
        ("12. a", r"12\. a"),
        ("1) a", r"1\) a"),
        ("1.", r"1\."),
        ("\n  - a", r"\- a"),
    ],
)
def test_a_text_that_starts_a_line_starts_no_block(text, expected):
    assert line_start(text) == expected
    assert inline(text) == " ".join(text.split())
