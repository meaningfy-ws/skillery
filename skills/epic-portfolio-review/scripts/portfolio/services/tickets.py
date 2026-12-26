"""Checks of the roadmap's tickets against the history: PF-5 (a ticket a later commit fixed). D-6."""

import re

from portfolio.models import Flag

_SEPARATOR = "/"  # a token that holds one is a path


def _paths(title):
    """Backticked tokens that look like a path: a slash or a file extension."""
    return [
        p for p in re.findall(r"`([^`\s]+)`", title) if _SEPARATOR in p or re.search(r"\.\w+$", p)
    ]


def _trigrams(text):
    words = re.findall(r"\w+", text.lower())
    return {tuple(words[i : i + 3]) for i in range(len(words) - 2)}


def pf5(spine, history, roadmap):
    """A later commit deleted a line of a path the ticket names, a line that shares a word trigram with its title."""
    flags = []
    for issue in roadmap.issues():
        title = _trigrams(issue.title)
        for path in _paths(issue.title):
            flags += [
                Flag(
                    "PF-5",
                    issue.id,
                    f"{d.hash} {path}",
                    f"deleted a line the ticket describes: “{d.line[:100]}”",
                )
                for d in history.deleted_lines(path, issue.id)
                if title & _trigrams(d.line)
            ]
    return flags
