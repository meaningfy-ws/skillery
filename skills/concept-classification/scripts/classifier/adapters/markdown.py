"""Turn any text into one line of Markdown that shows it as written.

Names, definitions and reasons come from a user's file or a model: nothing in them may act as markup.
Only the characters that can start markup are escaped, so that prose stays readable in the raw file.
"""

import re

from classifier.adapters.plain_text import one_line

# `_` between two letters or digits is no emphasis; `&` counts only at the start of an entity;
# a renderer makes a link of a bare `https://` or `www.` too.
MARKUP = re.compile(
    r"[\\`*~<\[]"
    r"|(?<![^\W_])_|_(?![^\W_])"
    r"|&(?=#?\w+;)"
    r"|:(?=//)"
    r"|(?<=\bwww)\.",
    re.IGNORECASE,
)
# What makes a heading, a quote, a list, a rule or an underline at the start of a line.
BLOCK_START = re.compile(r"^(\d+(?=[.)](?:\s|$))|(?=[-+=>#]))(.)")


def inline(text: str) -> str:
    """The text on one line, to stand after other text of that line."""
    return MARKUP.sub(r"\\\g<0>", " ".join(one_line(text).split()))


def line_start(text: str) -> str:
    """The text on one line, to start a line or a list item with."""
    return BLOCK_START.sub(r"\1\\\2", inline(text))


def cell(text: str) -> str:
    """The text on one line, to stand in a table cell."""
    return inline(text).replace("|", r"\|")
