"""Checks of what a change says about other changes: PF-3 (an archived change named as open) and PF-4
(archived since shaping and never named). D-4."""

import re

from portfolio.models import Flag, Skip

_ARCHIVED_LINE = re.compile(r"archive/|archived", re.IGNORECASE)


def _naming(name):
    return re.compile(rf"(?<![\w-]){re.escape(name)}(?![\w-])")


def _siblings(spine, shaped):
    """(id, date) archived strictly after `shaped`, newest first, minus skill, agent and mod names."""
    catalogue = set(spine.skill_names()) | set(spine.agent_names()) | set(spine.mod_names())
    found = [
        (name, date) for name, date in spine.archived() if date > shaped and name not in catalogue
    ]
    return sorted(found, key=lambda item: (-int(item[1].replace("-", "")), item[0]))


def _scan(check, spine, history):
    """Per change with a shaped date: (change, [(sibling, date, naming lines)]); a Skip for one without."""
    for change in spine.changes():
        shaped = history.shaped(change)
        if shaped is None:
            yield Skip(check, f"{change}: no shaped date")
            continue
        text = spine.scope_text(change)
        yield (
            change,
            [
                (name, date, [line for line in text if _naming(name).search(line.text)])
                for name, date in _siblings(spine, shaped)
            ],
        )


def pf3(spine, history, roadmap):
    """A sibling is named on a line that does not say it is archived."""
    out = []
    for item in _scan("PF-3", spine, history):
        if isinstance(item, Skip):
            out.append(item)
            continue
        change, siblings = item
        out += [
            Flag("PF-3", change, line.where, f"names {name} (archived {date}) as if open")
            for name, date, named in siblings
            for line in named
            if not _ARCHIVED_LINE.search(line.text)
        ]
    return out


_CITED = (
    re.compile(r"agents/([\w-]+)\.md"),
    re.compile(r"tests/features/agents/([\w-]+)\.feature"),
    re.compile(r"skills/([\w-]+)/"),
)
_NEW = re.compile(r"\b(new|creates?|created|adds?)\b", re.IGNORECASE)


def pf7(spine, history, roadmap):
    """A cited agent or skill that exists nowhere and is announced as new on no scope line of the change (D-7, RISK-9)."""
    known = set(spine.skill_names()) | set(spine.agent_names())
    flags = []
    for change in spine.changes():
        seen = set()
        scope = spine.scope_text(change)
        announced = {
            name
            for line in scope
            if _NEW.search(line.text)
            for pattern in _CITED
            for name in pattern.findall(line.text)
        }
        for line in scope:
            for pattern in _CITED:
                for name in pattern.findall(line.text):
                    if (
                        name not in known
                        and name not in announced
                        and name != change
                        and (name, line.where) not in seen
                    ):
                        seen.add((name, line.where))
                        flags.append(
                            Flag(
                                "PF-7",
                                change,
                                line.where,
                                f"{name} is cited but no such agent or skill exists",
                            )
                        )
    return flags


def pf4(spine, history, roadmap):
    """A sibling is named nowhere in the change's scope."""
    out = []
    for item in _scan("PF-4", spine, history):
        if isinstance(item, Skip):
            out.append(item)
            continue
        change, siblings = item
        out += [
            Flag(
                "PF-4",
                change,
                f"openspec/changes/archive/{date}-{name}",
                f"{name} archived {date}, never named",
            )
            for name, date, named in siblings
            if not named
        ]
    return out
