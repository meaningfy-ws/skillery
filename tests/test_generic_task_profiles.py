"""Where skill text sits for the review profiles (change `generic-task-test-profiles`, design D-11).

Stage 1: the three guarded lines of the adversarial reader's brief occur in the reference
`guardrails/references/adversarial-reader.md` and in no other file under `skills/` or `agents/`
(INV-1), and the reader agent's `tools:` equals the read-only list of the tool table (INV-5).
Stage 2: the three profile homes hold a `## Review profile` section of fixed shape (D-2), and each
role name occurs only under its owner's directory (INV-2).
Stage 3: `generic-writing.md` exists, each `ROB` owner has the section, and each of the three owners
has an `exists` `VAL` and `ROB` row (D-10; that no row names D is `CLOSED_FAMILIES`', INV-4).
Stage 4: `sales-conversations`' *After* section points to `executive-communication`'s profile
(D-71), and the read step of two profile homes names the reference that holds the brief (D-70).
Each check is a pure function (text in, error strings out), so the passing and failing examples
run on synthetic input; the real-repo tests run it on the tree and name the file that fails.
"""

import re
from collections.abc import Mapping
from pathlib import Path

from tests.test_test_strategy import rows  # the matrix's own table reader, one reading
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
PROFILE_HOMES = (
    "skills/proposal-writing/SKILL.md",
    "skills/executive-communication/SKILL.md",
    "skills/meaningfy-voice/references/channels/linkedin.md",
)
PROFILE_LABELS = ("**Succeeds**", "**Fails**", "**Reader**", "**Attacks**")
PROFILE_HEADING = "## Review profile"
ROLES = (  # (pattern, owner directory)
    (r"sceptical[\s-]buyer", "skills/proposal-writing/"),
    (r"opposing[\s-]counsel", "the contract repository"),  # not a path: nothing here may name it
    (r"stranger[\s-]scrolling", "skills/meaningfy-voice/"),
    (r"busy[\s-]recipient", "skills/executive-communication/"),
)


# --- the guarded lines (INV-1) ------------------------------------------------------------------


def normalise(text: str) -> str:
    """Lower case, every run of whitespace one space."""
    return re.sub(r"\s+", " ", text).strip().lower()


def ownership_errors(
    files: Mapping[str, str | None], home: str, lines: tuple[str, ...]
) -> list[str]:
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


# --- the profile section (D-2) ------------------------------------------------------------------


def profile_section(text: str) -> str | None:
    """The text of the `## Review profile` section (to the next `## ` heading), or None."""
    match = re.search(
        rf"^{re.escape(PROFILE_HEADING)}[ \t]*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL
    )
    return match.group(1) if match else None


def profile_errors(path: str, text: str | None) -> list[str]:
    if text is None:
        return [f"{path} is missing"]
    section = profile_section(text)
    if section is None:
        return [f"{path} has no '{PROFILE_HEADING}' section"]
    section = section.replace(":**", "**:")  # `**Reader:**` is the label `**Reader**`
    errors = []
    position = 0
    for label in PROFILE_LABELS:
        found = section.find(label, position)
        if found < 0:
            where = "is out of order or missing" if label in section else "is missing"
            errors.append(f"{path}: the profile label {label} {where}")
        else:
            position = found + len(label)
    if "adversarial-reader.md" not in section:
        errors.append(f"{path}: the profile does not name adversarial-reader.md")
    return errors


# --- the role names (INV-2) ---------------------------------------------------------------------


def role_errors(files: Mapping[str, str | None], roles: tuple[tuple[str, str], ...]) -> list[str]:
    """Each role pattern occurs only in files under its owner's directory."""
    errors = []
    for pattern, owner in roles:
        errors += [
            f"{path} holds the role '{pattern}', which belongs only under {owner}"
            for path, text in sorted(files.items())
            if text is not None
            and not path.startswith(owner)
            and re.search(pattern, normalise(text))
        ]
    return errors


# --- the matrix rows (stage 3, D-10) ------------------------------------------------------------

MATRIX_FILE = "skills/test-strategy/references/generic-writing.md"
OWNER_SKILLS = (
    "proposal-writing",
    "meaningfy-voice",
    "executive-communication",
)
OWNER_CELL, STATUS_CELL = 2, 6


def _owner(cell: str) -> str | None:
    match = re.match(r"^`([^`]+)`", cell)
    return match.group(1) if match else None


def matrix_errors(path: str, text: str | None, files: Mapping[str, str | None]) -> list[str]:
    """The matrix file exists, each `ROB` owner has the profile section, each owner has an `exists` `VAL` and `ROB` row."""
    if text is None:
        return [f"{path} is missing"]
    table = rows(text)
    errors = []
    for cells in table:
        owner = _owner(cells[OWNER_CELL]) if len(cells) > STATUS_CELL else None
        if cells[0] == "ROB" and owner:
            homes = [p for p in PROFILE_HOMES if p.startswith(f"skills/{owner}/")]
            if not any(profile_section(files.get(p) or "") is not None for p in homes):
                errors.append(f"{path}: the ROB owner {owner} has no '{PROFILE_HEADING}' section")
    for owner in OWNER_SKILLS:
        for question in ("VAL", "ROB"):
            if not any(
                len(c) > STATUS_CELL
                and c[0] == question
                and _owner(c[OWNER_CELL]) == owner
                and c[STATUS_CELL] == "exists"
                for c in table
            ):
                errors.append(f"{path}: no '{question}' row with status exists names {owner}")
    return errors


# --- examples: one passing and one failing per check --------------------------------------------

BRIEF = "Do not rewrite and do not propose wording.\nEvery  finding quotes the draft.\nWill someone outside Meaningfy read it?"


def test_each_line_in_the_home_only_passes():
    files = {HOME: BRIEF, "skills/x/SKILL.md": "unrelated text"}
    assert ownership_errors(files, HOME, GUARDED_LINES) == []


def test_a_line_pasted_into_another_file_fails_naming_that_file():
    files = {HOME: BRIEF, "agents/pasted.md": "Do not\nrewrite and do not propose wording"}
    errors = ownership_errors(files, HOME, GUARDED_LINES)
    assert errors == [
        f"agents/pasted.md holds 'do not rewrite and do not propose wording', which belongs only in {HOME}"
    ]


def test_a_line_missing_from_the_home_fails_naming_the_home():
    files = {HOME: "Do not rewrite and do not propose wording."}
    errors = ownership_errors(files, HOME, GUARDED_LINES)
    assert [e for e in errors if "does not hold" in e] == [
        f"{HOME} does not hold 'every finding quotes the draft'",
        f"{HOME} does not hold 'will someone outside meaningfy read it'",
    ]


def test_a_missing_home_fails():
    errors = ownership_errors({}, HOME, GUARDED_LINES)
    assert len(errors) == len(GUARDED_LINES)
    assert all(HOME in e for e in errors)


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


PROFILE = (
    "# Skill\n\n## Review profile\n\nThe steps are in `guardrails` (`references/adversarial-reader.md`).\n\n"
    "**Succeeds** a buyer signs.\n**Fails** a buyer stalls.\n**Reader** a buyer.\n**Attacks**\n- one\n\n## Next\n"
)
HOME_PATH = PROFILE_HOMES[0]


def test_a_profile_of_fixed_shape_passes():
    assert profile_errors(HOME_PATH, PROFILE) == []


def test_a_missing_profile_section_fails_naming_the_file():
    assert profile_errors(HOME_PATH, "# Skill\n\n## Other\n") == [
        f"{HOME_PATH} has no '## Review profile' section"
    ]


def test_labels_out_of_order_fail_naming_the_file():
    text = PROFILE.replace(
        "**Fails** a buyer stalls.\n**Reader** a buyer.",
        "**Reader** a buyer.\n**Fails** a buyer stalls.",
    )
    assert profile_errors(HOME_PATH, text) == [
        f"{HOME_PATH}: the profile label **Reader** is out of order or missing"
    ]


def test_a_label_outside_the_section_does_not_count():
    text = PROFILE.replace("**Attacks**", "Attacks") + "**Attacks** later\n"
    assert profile_errors(HOME_PATH, text) == [
        f"{HOME_PATH}: the profile label **Attacks** is missing"
    ]


def test_a_profile_without_the_reference_name_fails():
    text = PROFILE.replace("adversarial-reader.md", "elsewhere.md")
    assert profile_errors(HOME_PATH, text) == [
        f"{HOME_PATH}: the profile does not name adversarial-reader.md"
    ]


def test_a_missing_profile_home_fails():
    assert profile_errors(HOME_PATH, None) == [f"{HOME_PATH} is missing"]


def test_a_role_under_its_owner_passes_in_both_forms():
    files = {
        "skills/proposal-writing/SKILL.md": "The Sceptical\nbuyer reads. The sceptical-buyer decides.",
        "skills/other/SKILL.md": "unrelated",
    }
    assert role_errors(files, ROLES) == []


def test_a_role_in_a_foreign_file_fails_naming_file_and_role_in_both_forms():
    files = {
        "skills/other/SKILL.md": "the Sceptical Buyer objects",
        "agents/x.md": "a sceptical-buyer appears",
        "skills/executive-communication/SKILL.md": "the busy  recipient",
        "skills/test-strategy/SKILL.md": "the Opposing Counsel reads",
    }
    assert role_errors(files, ROLES) == [
        r"agents/x.md holds the role 'sceptical[\s-]buyer', which belongs only under skills/proposal-writing/",
        r"skills/other/SKILL.md holds the role 'sceptical[\s-]buyer', which belongs only under skills/proposal-writing/",
        r"skills/test-strategy/SKILL.md holds the role 'opposing[\s-]counsel', which belongs only under the contract repository",
    ]


HEAD = "| Question | Check | Technique owner | Tool | Moment | Decided by | Status |\n|---|---|---|---|---|---|---|\n"
PROFILE_FILES = {p: PROFILE for p in PROFILE_HOMES}


def _matrix(*lines: str) -> str:
    return HEAD + "\n".join(lines) + "\n"


def _full_rows(owners=OWNER_SKILLS, status="exists") -> list[str]:
    return [
        f"| {q} | CHK-1 x | `{o}` | none | now | the owner | {status} |"
        for o in owners
        for q in ("VAL", "ROB")
    ]


def test_a_matrix_with_both_rows_per_owner_passes():
    assert matrix_errors(MATRIX_FILE, _matrix(*_full_rows()), PROFILE_FILES) == []


def test_a_missing_matrix_file_fails():
    assert matrix_errors(MATRIX_FILE, None, PROFILE_FILES) == [f"{MATRIX_FILE} is missing"]


def test_an_owner_without_a_rob_row_fails_naming_owner_and_question():
    lines = [r for r in _full_rows() if not (r.startswith("| ROB") and "`proposal-writing`" in r)]
    assert matrix_errors(MATRIX_FILE, _matrix(*lines), PROFILE_FILES) == [
        f"{MATRIX_FILE}: no 'ROB' row with status exists names proposal-writing"
    ]


def test_a_row_that_is_still_a_gap_does_not_count():
    errors = matrix_errors(MATRIX_FILE, _matrix(*_full_rows(status="gap → D")), PROFILE_FILES)
    assert len(errors) == 2 * len(OWNER_SKILLS)


def test_a_rob_owner_without_the_profile_section_fails():
    files = {**PROFILE_FILES, PROFILE_HOMES[0]: "# Skill\n"}
    assert matrix_errors(MATRIX_FILE, _matrix(*_full_rows()), files) == [
        f"{MATRIX_FILE}: the ROB owner proposal-writing has no '## Review profile' section"
    ]


# --- the sales pointer and the read steps (stage 4, D-70, D-71) ---------------------------------

POINTER_FILE = "skills/sales-conversations/SKILL.md"
POINTER_NAMES = ("executive-communication", "Review profile")
READ_STEPS = (  # (path, Workflow step number), D-70's F-B
    ("skills/proposal-writing/SKILL.md", 6),
    ("skills/executive-communication/SKILL.md", 1),
)
READ_STEP_NAMES = ("`guardrails`", "references/adversarial-reader.md")


def section(text: str, heading: str) -> str | None:
    """The text under the first heading that starts with `heading` (to the next heading of any level), or None."""
    match = re.search(rf"^{re.escape(heading)}.*?$(.*?)(?=^#|\Z)", text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else None


def pointer_errors(path: str, text: str | None) -> list[str]:
    if text is None:
        return [f"{path} is missing"]
    after = section(text, "### After") or ""
    return [
        f"{path}: the After section does not name '{name}'"
        for name in POINTER_NAMES
        if name not in after
    ]


def step_text(text: str, number: int) -> str:
    """The text of item `number` of the `## Workflow` list, or ''."""
    workflow = section(text, "## Workflow") or ""
    match = re.search(rf"^{number}\. (.*?)(?=^\d+\. |\Z)", workflow, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


SALES = "# Skill\n\n### After: notes\n\n2. Draft it. Then the *Review profile* of `executive-communication`.\n\n## Rules\n"


def test_an_after_section_naming_the_profile_passes():
    assert pointer_errors(POINTER_FILE, SALES) == []


def test_an_after_section_missing_a_name_fails_naming_the_file():
    assert pointer_errors(POINTER_FILE, SALES.replace("Review profile", "profile")) == [
        f"{POINTER_FILE}: the After section does not name 'Review profile'"
    ]
    moved = SALES.replace("`executive-communication`.", "it.") + "`executive-communication`\n"
    assert pointer_errors(POINTER_FILE, moved) == [
        f"{POINTER_FILE}: the After section does not name 'executive-communication'"
    ]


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


def test_real_repo_profile_homes_hold_the_fixed_section():
    errors = [e for path in PROFILE_HOMES for e in profile_errors(path, _read(REPO / path))]
    assert not errors, "\n".join(errors)


def test_real_repo_role_names_sit_under_their_owner_only():
    errors = role_errors(_scan(), ROLES)
    assert not errors, "\n".join(errors)


def test_real_repo_generic_writing_rows_name_the_four_owners():
    files = {p: _read(REPO / p) for p in PROFILE_HOMES}
    errors = matrix_errors(MATRIX_FILE, _read(REPO / MATRIX_FILE), files)
    assert not errors, "\n".join(errors)


def test_real_repo_reader_agent_has_the_table_tools():
    errors = tools_errors(READER_AGENT, _read(REPO / READER_AGENT), READER_TOOLS)
    assert not errors, "\n".join(errors)


def test_real_repo_sales_after_section_points_to_the_profile():
    errors = pointer_errors(POINTER_FILE, _read(REPO / POINTER_FILE))
    assert not errors, "\n".join(errors)


def test_real_repo_explanatory_writing_points_blog_explainers_to_the_post_profile():
    """Issue #463: an explainer for the blog gets the blog criteria and the reader."""
    path = "skills/explanatory-writing/SKILL.md"
    paragraphs = (_read(REPO / path) or "").split("\n\n")
    blog = next((p for p in paragraphs if p.startswith("**An explainer for the blog.**")), "")
    names = ("`meaningfy-voice`", "`references/channels/blog.md`", *READ_STEP_NAMES)
    missing = [name for name in names if name not in blog]
    assert not missing, f"{path}: the blog paragraph does not name {missing}"


def test_real_repo_read_steps_name_the_reference():
    errors = [
        f"{path}: Workflow step {number} does not name {name}"
        for path, number in READ_STEPS
        for name in READ_STEP_NAMES
        if name not in step_text(_read(REPO / path) or "", number)
    ]
    assert not errors, "\n".join(errors)
