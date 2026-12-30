#!/usr/bin/env python3
"""Before an archive: does the change bring back an older wording of a requirement?

    python3 check-stale-wording.py CHANGE        (from the folder that holds openspec/)

OpenSpec replaces a whole requirement with the block under `## MODIFIED Requirements`. Where the
living requirement changed after that block was written, the archive undoes the change in silence.
For each modified requirement this compares, word by word, the living wording with each wording it
had since the change was written, and with the delta. It stops when the delta lacks a word that was
added since, or still has a passage that was removed.

"Since the change was written" is read from the Git history: the living text in each commit that
touched the delta, and on the first-parent line from the day `created` in the change's
`.openspec.yaml`. A squash or a rebase hides the first, so the second is read too. Without `created`
the first commit gives the day; where that commit may be a squash, every earlier wording counts.
It errs on stopping: a change that rewrites the newer words on purpose is named too, and so is one
whose own text shares a passage with the text that was removed, or whose requirement is newer than
the day of the change while another one was removed since.
Not seen: a dated change, squashed or rebased, that was written on a branch behind the main line on
that day; a removed line that the living requirement, or the delta, also has in another place; and a
short removed rule of which the delta rewrote more than a quarter.

Exit codes: 0 in order, 1 a requirement is named, 2 it cannot be checked. Standard library only.
"""

from __future__ import annotations

import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

USAGE_ARGUMENTS = 2  # the script's name and the change
# removed text is back with this many of its words in a row (`It SHALL` is in any rule), or this share
PASSAGE, MOST = 4, 0.75
SHALLOW = "true\n"  # what git answers
# section titles
LIVING, MODIFIED, RENAMED = "requirements", "modified requirements", "renamed requirements"
SECTION = re.compile(r"^##\s+(.+?)(?:[ \t]+#+)?\s*$")
REQUIREMENT = re.compile(r"^###\s*Requirement:\s*(.+?)(?:[ \t]+#+)?\s*$", re.IGNORECASE)
RENAME = re.compile(r"^\s*[-*+]?\s*(?:FROM|TO):\s*`?###\s*Requirement:\s*(.+?)`?\s*$")
FENCE = re.compile(r"^\s*(`{3,}(?!.*`)|~{3,})")  # as OpenSpec reads it
CREATED = re.compile(r"^created:\s*[\"']?(\d{4}-\d{2}-\d{2})", re.MULTILINE)
LINK_DEPTH = re.compile(r"(?:\.\./)+")  # the archive and fix-spec-links change it, not the wording

ADVICE = """\
Not archived: the archive would undo the newer wording. For each requirement named, read what changed
(git log -p -- {specs}) and update the delta to the living wording plus this change's own edit.
Where the delta is still named after that, or replaces the newer wording on purpose, a person who saw
both wordings confirms it, then archive."""


class SetupError(Exception):
    """The message is the one line printed."""


def git(*args: str) -> str | None:
    """The output of a git command; None when it fails."""
    done = subprocess.run(["git", *args], capture_output=True, check=False)
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None


def sections(text: str) -> list[tuple[str, list[tuple[str, bool]]]]:
    """Each `## ` section as (title in lower case, its lines, each with whether it is in a fence)."""
    found = [("", [])]
    fence = ""
    for line in text.removeprefix("\ufeff").splitlines():
        mark = FENCE.match(line)
        fenced = bool(fence or mark)
        if fence:
            if mark and mark[1].startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
        elif mark:
            fence = mark[1]
        title = None if fenced else SECTION.match(line)
        if title:
            found.append((title[1].lower(), []))
        else:
            found[-1][1].append((line, fenced))
    return found


def requirements(text: str, section: str) -> dict[str, list[str]]:
    """The words of each requirement in the sections of that title."""
    found = {}
    for title, lines in sections(text):
        words = None
        for line, fenced in lines if title == section else []:
            header = None if fenced else REQUIREMENT.match(line)
            if header:
                words = found[header[1]] = []
            elif words is not None:
                words += LINK_DEPTH.sub("", line).split()
    return found


def wordings(commit: str, file: str, name: str, titles: tuple[str, ...]) -> list[list[str]]:
    """The words of one requirement in a file at that commit, for each of the sections it is in."""
    text = git("show", f"{commit}:./{file}") or ""
    found = [requirements(text, title).get(name) for title in titles]
    return [words for words in found if words is not None]


def renames(text: str) -> dict[str, str]:
    """The living name of each requirement the delta renames, by its new name."""
    entries = [
        RENAME.match(line)
        for title, lines in sections(text)
        for line, fenced in lines
        if title == RENAMED and not fenced
    ]
    names = [entry[1] for entry in entries if entry]  # FROM and TO in turn; OpenSpec refuses others
    return {names[i + 1]: names[i] for i in range(0, len(names) - 1, 2)}


def kept(words: list[str], other: list[str]) -> list[set[int]]:
    """The runs of positions of `words` that `other` has too, in order."""
    blocks = SequenceMatcher(None, words, other, autojunk=False).get_matching_blocks()
    return [set(range(block.a, block.a + block.size)) for block in blocks]


def removals(earlier: list[str], now: list[str]) -> list[set[int]]:
    """The runs of positions of `earlier` that `now` has no more."""
    codes = SequenceMatcher(None, earlier, now, autojunk=False).get_opcodes()
    return [set(range(i, j)) for tag, i, j, _, _ in codes if tag in ("delete", "replace")]


def undoes(earlier: list[str], now: list[str], delta: list[str]) -> bool:
    """The delta lacks a word added between `earlier` and `now`, or has text removed between them."""
    added = set(range(len(now))).difference(*kept(now, earlier), *kept(now, delta))
    for gone in removals(earlier, now):
        back = [len(run & gone) for run in kept(earlier, delta)]
        if max(back) >= PASSAGE or sum(back) >= MOST * len(gone):
            return True
    return bool(added)


def commits(*args: str) -> list[str]:
    return (git("log", "--format=%H", *args) or "").split()


def created(change: Path) -> str | None:
    """The day in .openspec.yaml, else that of its first commit; None when a squash may hide it."""
    file = change / ".openspec.yaml"
    match = CREATED.search(file.read_text(encoding="utf-8")) if file.is_file() else None
    if match:
        return match[1]
    folder = ("--", change.as_posix())
    arrivals = (git("log", "--first-parent", "--format=%P", *folder) or "").splitlines()
    if not arrivals or len(arrivals[-1].split()) == 1:
        return None  # not committed, or not by a merge: no commit shows when it was written
    return min((git("log", "--full-history", "--format=%as", *folder) or "").split())


def elsewhere(commit: str, change: Path, name: str) -> list[list[str]]:
    """Its words in another living file or open change then: it moved, or was not living yet."""
    paths = ("openspec/specs", "openspec/changes", ":!openspec/changes/archive", f":!{change}")
    # -z: git quotes no name; --no-full-name: from here, whatever the person's settings are
    grep = ("grep", "-zlF", "--no-full-name", f"Requirement: {name}", commit, "--", *paths)
    titles = (LIVING, "added requirements", MODIFIED)
    return [
        words
        for file in (git(*grep) or "").split("\0")[:-1]
        for words in wordings(commit, file.split(":", 1)[1], name, titles)
    ]


def stale(change: Path) -> list[str]:
    """`capability: requirement` for each modified requirement whose newer wording would be lost."""
    found = []
    day = created(change)
    # +1400: the first moment that date began anywhere, because the file names no time zone
    start = commits("--first-parent", "-1", f"--until={day}T00:00:00+1400") if day else []
    since = f"{start[0]}..HEAD" if start else "HEAD"
    for file in sorted((change / "specs").rglob("spec.md")):
        capability = file.parent.relative_to(change / "specs").as_posix()
        spec = f"openspec/specs/{capability}/spec.md"
        if not Path(spec).is_file():
            continue  # OpenSpec refuses to modify what is not there
        text = file.read_text(encoding="utf-8")
        rules = requirements(Path(spec).read_text(encoding="utf-8"), LIVING)
        written = commits("--full-history", "--", file.as_posix()) + start
        later = commits("--first-parent", since, "--", spec)
        names = renames(text)
        for name, delta in requirements(text, MODIFIED).items():
            living_name = names.get(name, name)
            now = rules.get(living_name)
            if now is None:
                continue  # as above
            earlier = []
            for commit in later:
                earlier += wordings(commit, spec, living_name, (LIVING,))
            for commit in written:
                there = wordings(commit, spec, living_name, (LIVING,))
                earlier += there or elsewhere(commit, change, living_name)
                if (
                    not there
                ):  # it may have had another name: one that was living then and is not now
                    then = requirements(git("show", f"{commit}:./{spec}") or "", LIVING)
                    earlier += [words for old, words in then.items() if old not in rules]
            if any(undoes(old, now, delta) for old in earlier):
                found.append(f"{capability}: {name}")
    return found


def main(argv: list[str]) -> int:
    if len(argv) != USAGE_ARGUMENTS:
        print("usage: check-stale-wording.py CHANGE", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(
        errors="backslashreplace"
    )  # a name the terminal cannot print is no crash
    change = Path("openspec/changes") / argv[1]
    try:
        if not argv[1] or not change.is_dir():
            raise SetupError(f"{change} is not an open change here")
        if git("rev-parse", "--verify", "HEAD") is None:
            raise SetupError("no Git history here")
        if git("rev-parse", "--is-shallow-repository") == SHALLOW:
            raise SetupError("the Git history is cut short; run git fetch --unshallow")
        found = stale(change)
    except (SetupError, OSError, UnicodeDecodeError) as error:
        print(f"check-stale-wording: {error}", file=sys.stderr)
        return 2
    for line in found:
        print(f"{line}: the living requirement changed after this change was written")
    if found:
        print(ADVICE.format(specs="openspec/specs"))
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
