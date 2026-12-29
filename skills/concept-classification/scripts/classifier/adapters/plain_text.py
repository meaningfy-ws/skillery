"""Text from outside, made safe to show on one line, and the notices on stderr."""

import os
import shlex
import sys
from contextlib import suppress
from unicodedata import bidirectional, category

UNPRINTABLE = ("Cc", "Cs", "Zl", "Zp")  # control characters, half characters, line breaks
# They change the order in which the text beside them is shown.
DIRECTIONS = ("LRE", "RLE", "PDF", "LRO", "RLO", "LRI", "RLI", "FSI", "PDI")
QUOTED = ("\\", "'")  # the characters with a meaning inside `$'..'`


def one_line(text: str) -> str:
    """The text with a space for each character that acts on the screen instead of showing."""
    return "".join(" " if _acts(char) else char for char in text)


def _acts(char: str) -> bool:
    return category(char) in UNPRINTABLE or bidirectional(char) in DIRECTIONS


def shell_word(text: str) -> str:
    """The text as one word of a shell command, on one line; `$'..'` is of bash, zsh and ksh."""
    if text.isprintable():
        return shlex.quote(text)
    return f"$'{''.join(map(_escaped, text))}'"


def _escaped(char: str) -> str:
    if char.isprintable() and char not in QUOTED:
        return char
    return "".join(f"\\{byte:03o}" for byte in os.fsencode(char))


def say(notice: str) -> None:
    """Print a notice on stderr; nobody may read it any more, which must not cost an answer."""
    try:
        print(f"classify: {notice}\n", end="", file=sys.stderr, flush=True)
    except OSError:
        with suppress(OSError):  # else what is left in the buffer changes the exit code at the end
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stderr.fileno())
