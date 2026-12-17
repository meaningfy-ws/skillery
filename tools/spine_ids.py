"""The id grammar of a change (`DEC-`, `D-`, `RISK-`, `INV-`) and the forms that define an id.

One owner for `plan_lint` and `migration_facts` (lean-shaping-planning D-3, D-14). A form defines an id
when it is a heading whose text starts with the id, a bold run that starts with the id (an `<a id=..></a>`
anchor before it is only text), a table first cell, or the id field of a log line.
"""
from __future__ import annotations

import re

ID = r"(?:DEC|D|RISK|INV)-\d+"
_DEFS = (
    re.compile(rf"\*\*\s*({ID})(?![\w-])"),
    re.compile(rf"^#{{1,6}}\s+({ID})(?![\w-])", re.M),
    re.compile(rf"^\|\s*({ID})\s*\|", re.M),
)
_ANY = re.compile(rf"(?<![\w-])({ID})(?![\w-])")


def defined_in(text: str) -> set[str]:
    """Ids a text defines by heading, bold run or table first cell."""
    return {i for rx in _DEFS for i in rx.findall(text)}


def logged_in(text: str) -> set[str]:
    """Ids in the id field (the second, `·`-separated) of each line of a decisions log."""
    found: set[str] = set()
    for line in text.splitlines():
        fields = line.split("·")
        if len(fields) > 1:
            found.update(_ANY.findall(fields[1]))
    return found
