"""The form of a use case file and its rows: the checkers and their text tests (never skipped).

Design D-1, D-2, D-8; invariants INV-1 (scenario ids) and INV-2 (rows).
"""
import csv
import re
from pathlib import Path

TABLE = "architecture/modules/architecture/examples/use-cases.csv"
# D-2: the first word of a scenario name; group 1 is the use case id
SCENARIO_ID = re.compile(r"^(UC-(?:W\d+|B\d+\.\d+))\.(?:MS|A\d+|E\d+[a-z])$")
REQUIREMENT = "### Requirement: "
SCENARIO = "#### Scenario: "


def requirements(text: str) -> list[tuple[str, list[str], list[str]]]:
    """Each requirement as (name, body lines before its first scenario, scenario names)."""
    found = []
    for line in text.splitlines():
        if line.startswith(REQUIREMENT):
            found.append((line.removeprefix(REQUIREMENT), [], []))
        elif found and line.startswith(SCENARIO):
            found[-1][2].append(line.removeprefix(SCENARIO))
        elif found and not found[-1][2]:
            found[-1][1].append(line)
    return found


def first_word(name: str) -> str:
    return name.split(" ", 1)[0]


def inv1_violations(text: str) -> list[str]:
    """INV-1: each scenario name starts with a D-2 id of its requirement's use case, none twice."""
    violations = []
    seen = set()
    for requirement, _, scenarios in requirements(text):
        for name in scenarios:
            match = SCENARIO_ID.match(first_word(name))
            if not match:
                violations.append(f"{name}: no scenario id")
            elif match[1] != first_word(requirement):
                violations.append(f"{match[0]}: under {first_word(requirement)}")
            elif match[0] in seen:
                violations.append(f"{match[0]}: twice")
            else:
                seen.add(match[0])
    return violations


def use_case_ids(path: Path) -> list[str]:
    """The use case id leading each requirement header of a file; an absent file holds none."""
    if not path.is_file():
        return []
    return [first_word(name) for name, _, _ in requirements(path.read_text(encoding="utf-8"))]


def inv2_violations(root: Path) -> list[str]:
    """INV-2: each requirement's id has a row naming its file, and each present row's file holds its id."""
    rows = []
    if (root / TABLE).is_file():
        with (root / TABLE).open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
    named = {(row["id"], row["file"]) for row in rows}
    violations = []
    for spec in sorted((root / "architecture/use-cases").glob("*/spec.md")):
        file = spec.relative_to(root).as_posix()
        violations += [f"{uc}: no row names {file}" for uc in use_case_ids(spec) if (uc, file) not in named]
    violations += [f"{row['id']}: present, but not in {row['file']}" for row in rows
                   if row["status"] == "present" and row["id"] not in use_case_ids(root / row["file"])]
    return violations


def form_violations(text: str) -> list[str]:
    """D-8: the shape of one use case file (title, Purpose, one White, its Blue ones, each block)."""
    violations = []
    if not re.match(r"# UC-W\d+ ", text):
        violations.append("title: line 1 is not '# UC-W<n> '")
    if not re.search(r"^## Purpose\n\s*(?!## )\S", text, re.MULTILINE):
        violations.append("Purpose: missing")
    blocks = requirements(text)
    ids = [first_word(name) for name, _, _ in blocks]
    whites = [uc.removeprefix("UC-W") for uc in ids if uc.startswith("UC-W")]
    if len(whites) != 1:
        violations.append(f"White: {len(whites)} requirements, not one")
    else:
        violations += [f"{uc}: not a Blue of UC-W{whites[0]}" for uc in ids
                       if uc.startswith("UC-B") and uc.removeprefix("UC-B").split(".")[0] != whites[0]]
    for uc, (_, body, _) in zip(ids, blocks):
        prose = "\n".join(body).strip()
        if "SHALL" not in prose.split("\n")[0]:
            violations.append(f"{uc}: no SHALL in the first line")
        if not any(line.startswith("**Level:**") for line in body):
            violations.append(f"{uc}: no metadata line")
        if len(prose) > 500:
            violations.append(f"{uc}: {len(prose)} characters, over 500")
    violations += [f"{line}: a #### heading that is no scenario" for line in text.splitlines()
                   if line.startswith("####") and not line.startswith(SCENARIO)]
    return violations


VALID = """\
### Requirement: UC-W1 A client sends a request and gets an answer
#### Scenario: UC-W1.MS Main success
#### Scenario: UC-W1.A1 Cached answer
#### Scenario: UC-W1.E2a Invalid request
### Requirement: UC-B1.1 The service validates the request
#### Scenario: UC-B1.1.MS Main success
"""


SKILLS = Path(__file__).resolve().parent.parent / "skills"


def skill_text(path: str) -> str:
    return (SKILLS / path).read_text(encoding="utf-8")


def test_reference_states_the_form():
    reference = skill_text("architecture/references/use-cases-cockburn.md")
    for part in (
        "`MS`", "`A<n>`", "`E<step><letter>`", "next unused number", "500", "@UC-W1.E2a",
        "architecture/use-cases/", "use-cases.csv", "refines",
        "use-case-template-white.md", "use-case-template-blue.md",
    ):
        assert part in reference, part
    skill = skill_text("architecture/SKILL.md")
    assert "use-case-template-white.md" in skill and "use-case-template-blue.md" in skill
    for text in (reference, skill):
        assert ".adoc`" not in text.replace("index.adoc", "")
        assert "[#uc-" not in text


def test_no_asciidoc_use_case_template():
    assert list(TEMPLATES.glob("use-case-template-*.adoc")) == []


def test_bdd_tags_scenario_ids():
    skill = skill_text("bdd-gherkin/SKILL.md")
    check = " ".join(skill[skill.index("## Quality checks"):skill.index("## Scenario sign-off")].split())
    assert "scenario id" in check and "tag" in check and "@UC-W1.E2a" in check
    assert "start of the scenario's name" in check  # D-6's fallback


TRUTH = ("the use cases in `architecture/use-cases/`, and `openspec/specs/` for a spec no "
         "`use-cases.csv` row names")


def test_stewardship_names_use_cases():
    skill = " ".join(skill_text("spec-stewardship/SKILL.md").split())
    for part in (
        "A spec that a `use-cases.csv` row names is a use case",
        "`openspec/specs/` holds its projection",
        "a change that adds a use case adds its planned row",
        "`make check-specs` passes", "`openspec archive <change>`",
        "`make specs-absorb CHANGE=<change>`", "not archived", "`removed` line",
        "`# UC-W<n> <name>`", "Purpose", "A Blue use case belongs in its White one's capability",
        "planned rows become present", "a removed use case loses its row",
        "delete its folder and rows", "`make specs-project`",
    ):
        assert part in skill, part
    assert skill.count(TRUTH) == 2  # grooming and the orientation index
    assert "Truth = `openspec/specs/`" not in skill
    assert "durable truth is `openspec/specs/" not in skill


def test_homes_name_the_use_cases():
    skill = skill_text("living-specification/SKILL.md")
    table = skill[skill.index("### Homes today"):skill.index("### The four lifetimes")]
    rows = [[cell.strip() for cell in line.strip("|").split("|")]
            for line in table.splitlines() if line.startswith("|")]
    (use_cases,) = [row for row in rows if "`architecture/use-cases/`" in row[1]]
    assert use_cases[2] == "`architecture`"
    for part in ("use cases", "`use-cases.csv`", "`openspec/specs/`"):
        assert part in " ".join(use_cases), part
    (statements,) = [row for row in rows if row[1] == "`openspec/specs/`"]
    assert statements[2] == "`spec-stewardship`"
    assert "SHALL" in statements[0] and "no row names as a use case" in statements[0]
    assert [row for row in rows if "use cases" in row[0]] == [use_cases]
    for word in ("openspec/architecture", "specs-project", "make index", "docs-generate", "pages-owed"):
        assert word not in skill, word
    assert len(skill.split("\n---\n", 1)[1].encode()) <= 6144


def test_inv1_checker_finds_breaks():
    assert inv1_violations(VALID) == []
    breaks = {
        "UC-W1.E2a": VALID.replace("UC-W1.A1 Cached answer", "UC-W1.E2a Cached answer"),
        "UC-W2.MS": VALID.replace("UC-W1.MS Main success", "UC-W2.MS Main success"),
        "Main success": VALID.replace("UC-W1.MS Main success", "Main success"),
    }
    for name, text in breaks.items():
        found = inv1_violations(text)
        assert len(found) == 1, (name, found)
        assert name in found[0]


ROW_FILE = "architecture/use-cases/process-request/spec.md"


def inv2_tree(root: Path, rows: list[str]) -> Path:
    """A project with one use case file holding UC-W1, and these `id,status,file` rows."""
    spec = root / ROW_FILE
    spec.parent.mkdir(parents=True)
    spec.write_text("### Requirement: UC-W1 A client sends a request\n", encoding="utf-8")
    table = root / TABLE
    table.parent.mkdir(parents=True)
    table.write_text("\n".join(["id,status,file", *rows, ""]), encoding="utf-8")
    return root


def test_inv2_checker_finds_breaks(tmp_path):
    valid = [f"UC-W1,present,{ROW_FILE}", f"UC-B1.2,planned,{ROW_FILE}"]
    assert inv2_violations(inv2_tree(tmp_path / "valid", valid)) == []
    breaks = {
        "no-row": ("UC-W1", []),
        "missing-file": ("UC-W2", [*valid, "UC-W2,present,architecture/use-cases/gone/spec.md"]),
        "not-in-file": ("UC-B1.2", [valid[0], f"UC-B1.2,present,{ROW_FILE}"]),
    }
    for case, (name, rows) in breaks.items():
        found = inv2_violations(inv2_tree(tmp_path / case, rows))
        assert len(found) == 1, (case, found)
        assert name in found[0]


FORM_VALID = """\
# UC-W1 A client sends a request

## Purpose
A client asks the service for an answer.

## Requirements

### Requirement: UC-W1 A client sends a request and gets an answer
The system SHALL return an answer.
**Level:** White · **Primary actor:** Client · **Scope:** the service

#### Scenario: UC-W1.MS Main success

### Requirement: UC-B1.1 The service validates the request
The system SHALL validate the request.
**Level:** Blue · **Primary actor:** Client · **Scope:** the handler

#### Scenario: UC-B1.1.MS Main success
"""


def test_form_checker_finds_breaks():
    assert form_violations(FORM_VALID) == []
    white = FORM_VALID[FORM_VALID.index("### Requirement: UC-W1"):FORM_VALID.index("### Requirement: UC-B1.1")]
    breaks = {
        "title": FORM_VALID.replace("# UC-W1 A client sends a request\n", "# process-request Specification\n"),
        "no White": FORM_VALID.replace(white, ""),
        "two White": FORM_VALID + "\n" + white,
        "UC-B2.1": FORM_VALID.replace("Requirement: UC-B1.1", "Requirement: UC-B2.1"),
        "Purpose": FORM_VALID.replace("A client asks the service for an answer.\n", ""),
        "SHALL": FORM_VALID.replace("SHALL return", "will return"),
        "metadata": FORM_VALID.replace("**Level:** White", "**Scope:** White"),
        "500": FORM_VALID.replace("return an answer.", "return an answer." + " x" * 250),
        "####": FORM_VALID.replace("#### Scenario: UC-W1.MS", "#### Notes\n#### Scenario: UC-W1.MS"),
    }
    for name, text in breaks.items():
        found = form_violations(text)
        expected = "White" if "White" in name else name
        assert len(found) == 1, (name, found)
        assert expected in found[0], (name, found)


FIXTURE = Path(__file__).resolve().parent / "fixtures/sample-project"


def test_fixture_is_valid():
    assert inv2_violations(FIXTURE) == []
    text = (FIXTURE / "architecture/use-cases/process-request/spec.md").read_text(encoding="utf-8")
    assert inv1_violations(text) == []
    assert form_violations(text) == []


TEMPLATES = Path(__file__).resolve().parent.parent / "skills/architecture/assets"
WHITE = TEMPLATES / "use-case-template-white.md"
BLUE = TEMPLATES / "use-case-template-blue.md"


def white_with_blue() -> str:
    """The White template with the Blue block appended, as an author uses them."""
    return WHITE.read_text(encoding="utf-8") + "\n" + BLUE.read_text(encoding="utf-8")


def test_templates_hold_the_form():
    text = WHITE.read_text(encoding="utf-8")
    for part in (
        "**Level:**", "**Primary actor:**", "**Scope:**",
        "**Stakeholders and Interests:**", "**Brief Description:**", "**Out of Scope:**",
        "**Notes and Business Rules:**", "**Technology and Data Variations:**", "**Frequency:**",
        "UC-W1.MS", "UC-W1.A1", "UC-W1.E1a", "**GIVEN**", "**WHEN** 1.", "**THEN**",
    ):
        assert part in text, part
    assert inv1_violations(text) == []
    assert form_violations(text) == []

    both = white_with_blue()
    assert "### Requirement: UC-B1.1 " in both and "UC-B1.1.MS" in both
    assert "**Supporting actors:**" in both
    assert "**Refines:**" not in both
    assert "restates nothing" in both
    assert inv1_violations(both) == []
    assert form_violations(both) == []
