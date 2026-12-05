"""Where skill text sits for the review profiles (change `generic-task-test-profiles`, design D-11).

Stage 1 only: the three guarded lines of the adversarial reader's brief occur in the reference
`guardrails/references/adversarial-reader.md` and in no other file under `skills/` or `agents/`
(INV-1), and the reader agent's `tools:` equals the read-only list of the tool table (INV-5).
Each check is a pure function (text in, error strings out), so the passing and failing examples
run on synthetic input; the real-repo tests run it on the tree and name the file that fails.
"""

import re
from collections.abc import Mapping
from pathlib import Path

from tools.repo_lint import lint

REPO = Path(__file__).resolve().parents[1]
SCAN_ROOTS = ("skills", "agents")

HOME = "skills/guardrails/references/adversarial-reader.md"
GUARDED_LINES = (
    "do not rewrite and do not propose wording",
    "every finding quotes the draft",
    "will someone outside meaningfy read it",
)
READER_AGENT = "agents/adversarial-reader.md"
READER_TOOLS = ["Read", "Grep", "Glob"]


# --- the guarded lines (INV-1) ------------------------------------------------------------------

def normalise(text: str) -> str:
    """Lower case, every run of whitespace one space."""
    return re.sub(r"\s+", " ", text).strip().lower()


def ownership_errors(files: Mapping[str, str | None], home: str, lines: tuple[str, ...]) -> list[str]:
    """`files` maps a path to its text (None: missing). Each line is in `home` and in no other file."""
    errors = []
    home_text = files.get(home)
    for line in lines:
        if home_text is None:
            errors.append(f"{home} is missing: it must hold '{line}'")
        elif line not in normalise(home_text):
            errors.append(f"{home} does not hold '{line}'")
        errors += [
            f"{path} holds '{line}', which belongs only in {home}"
            for path, text in sorted(files.items())
            if path != home and text is not None and line in normalise(text)
        ]
    return errors


# --- the reader's tools (INV-5) -----------------------------------------------------------------

def frontmatter_tools(text: str | None) -> list[str] | None:
    """The `tools:` list of a markdown file's frontmatter, or None when there is none."""
    meta = lint._frontmatter(text) if text is not None else None  # the lint's parser, one reading
    if meta is None:
        return None
    tools = meta.get("tools")
    return list(tools) if isinstance(tools, list) else None


def tools_errors(path: str, text: str | None, expected: list[str]) -> list[str]:
    if text is None:
        return [f"{path} is missing"]
    tools = frontmatter_tools(text)
    if tools != expected:
        return [f"{path}: tools are {tools}, expected {expected}"]
    return []


# --- examples: one passing and one failing per check --------------------------------------------

BRIEF = "Do not rewrite and do not propose wording.\nEvery  finding quotes the draft.\nWill someone outside Meaningfy read it?"


def test_each_line_in_the_home_only_passes():
    files = {HOME: BRIEF, "skills/x/SKILL.md": "unrelated text"}
    assert ownership_errors(files, HOME, GUARDED_LINES) == []


def test_a_line_pasted_into_another_file_fails_naming_that_file():
    files = {HOME: BRIEF, "agents/pasted.md": "Do not\nrewrite and do not propose wording"}
    errors = ownership_errors(files, HOME, GUARDED_LINES)
    assert errors == [f"agents/pasted.md holds 'do not rewrite and do not propose wording', which belongs only in {HOME}"]


def test_a_line_missing_from_the_home_fails_naming_the_home():
    files = {HOME: "Do not rewrite and do not propose wording."}
    errors = ownership_errors(files, HOME, GUARDED_LINES)
    assert [e for e in errors if "does not hold" in e] == [
        f"{HOME} does not hold 'every finding quotes the draft'",
        f"{HOME} does not hold 'will someone outside meaningfy read it'",
    ]


def test_a_missing_home_fails():
    errors = ownership_errors({}, HOME, GUARDED_LINES)
    assert len(errors) == len(GUARDED_LINES) and all(HOME in e for e in errors)


AGENT = "---\nname: adversarial-reader\ntools: [Read, Grep, Glob]\n---\nBody"


def test_the_reader_with_the_table_tools_passes():
    assert tools_errors(READER_AGENT, AGENT, READER_TOOLS) == []


def test_a_reader_with_bash_fails_naming_the_file():
    text = AGENT.replace("Glob]", "Glob, Bash]")
    assert tools_errors(READER_AGENT, text, READER_TOOLS) == [
        f"{READER_AGENT}: tools are ['Read', 'Grep', 'Glob', 'Bash'], expected ['Read', 'Grep', 'Glob']"
    ]


def test_a_missing_reader_agent_fails():
    assert tools_errors(READER_AGENT, None, READER_TOOLS) == [f"{READER_AGENT} is missing"]


# --- the real repository ------------------------------------------------------------------------

def _read(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.is_file() else None


def _scan() -> dict[str, str | None]:
    files: dict[str, str | None] = {}
    for root in SCAN_ROOTS:
        for path in sorted(p for p in (REPO / root).rglob("*") if p.is_file()):
            try:
                files[path.relative_to(REPO).as_posix()] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue  # a binary file
    return files


def test_real_repo_guarded_lines_sit_in_the_reference_only():
    errors = ownership_errors(_scan(), HOME, GUARDED_LINES)
    assert not errors, "\n".join(errors)


def test_real_repo_reader_agent_has_the_table_tools():
    errors = tools_errors(READER_AGENT, _read(REPO / READER_AGENT), READER_TOOLS)
    assert not errors, "\n".join(errors)
