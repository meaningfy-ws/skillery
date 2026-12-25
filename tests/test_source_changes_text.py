"""source-changes: what the skill texts and documents say (the model's home, DEC-9)."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MAKEFILE = ROOT / "skills/project-setup/assets/templates/root/Makefile.tmpl"
CONCEPTUAL = "skills/conceptual-modelling/SKILL.md"
GENERATION = "skills/linkml-engineering/references/generation-and-templates.md"
# a `model/` folder that is not `architecture/model/`, and not the tail of another word
ROOT_MODEL = re.compile(r"(?<![\w-])(?<!architecture/)model/")
SETUP = "skills/project-setup/SKILL.md"
INTERVIEW = "skills/project-setup/references/interview.md"
MODERNIZING = "skills/project-setup/references/modernizing-existing-projects.md"
AGENTS_TEMPLATE = "skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl"
NAVIGATOR = "docs/modules/ROOT/pages/bundles/meaningfy-navigator/navigator.adoc"
USE_CASE = "architecture/use-cases/conceptual-modeller-and-ontology-engineer/spec.md"


def _text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "path",
    [CONCEPTUAL, GENERATION, SETUP, INTERVIEW, MODERNIZING, AGENTS_TEMPLATE, NAVIGATOR, USE_CASE],
)
def test_no_root_model_path(path):
    text = _text(path)
    assert not ROOT_MODEL.findall(text)
    if path == GENERATION and "generate-models:" not in MAKEFILE.read_text(encoding="utf-8"):
        assert "SCHEMA = $(MODEL_DIR)/schema.yaml" in text


def test_modernizing_names_the_edits():
    text = " ".join(_text(MODERNIZING).split())
    for named in (
        "MODEL_DIR=model",
        "check-setup",
        "three `Makefile` edits",
        "`check-fit`",
        "`records-flip`",
        "`openspec/changes` to `check-records`",
    ):
        assert named in text, named


def test_rule_of_change_is_stated():
    text = _text("skills/living-specification/SKILL.md")
    flat = " ".join(text.split())
    for statement in (
        "A change never edits a present row: it adds a planned row of the same id.",
        "It names each source file it edits, a file a present row names included, and each its archive "
        "touches, in a decision line of its `design.md`.",
        "A planned row replaces or becomes the present row when the change it names is archived.",
    ):
        assert statement in flat, statement
    quick = " ".join(text[text.index("## Quick Start") : text.index("## Rules")].split())
    assert "`` `schema.yaml`: ride-along, optional `nickname` slot of `Customer` ``" in quick


def test_rule_of_change_names_its_order_and_its_exception_once():
    """#859: the guard lifts a wording fix by name, and no branch flips a replacing row it planned itself."""
    flat = " ".join(_text("skills/living-specification/SKILL.md").split())
    assert "Merge a replacing planned row before starting the branch that flips it." in flat
    assert (
        "`D-<n> <path>: <id> wording only` there allows a wording fix in place; a row already read "
        "also needs a later `read_on`." in flat
    )
    assert flat.count("replaces") == 2  # the archive rule and `supersedes`, each stated once


def test_records_at_archive_in_order():
    text = _text("skills/spec-stewardship/SKILL.md")
    steps = " ".join(
        text[
            text.index("## Archiving in a project") : text.index("## Grooming the durable")
        ].split()
    )
    order = [
        "`make check-specs`",
        "`openspec archive",
        "`make specs-absorb",
        "`make records-flip CHANGE=<id>`",
        "`make specs-project`",
        "`make fix-spec-links`",
    ]
    found = [steps.index(command) for command in order]
    assert found == sorted(found)
    assert "planned rows become present" not in text
    assert "a removed use case loses its row, deleted by hand" in steps
    assert "`make records-flip CHANGE=<id>` makes the planned rows present" in steps
    flat = " ".join(text.split())
    assert "**Records at archive.**" in flat
    assert "rule of change: `living-specification`" in flat


def test_grooming_flips_an_archived_change_before_it_removes_a_row():
    text = _text("skills/spec-stewardship/SKILL.md")
    bullet = text.split("- A planned row naming no open change")[1].split("\n- ")[0]
    assert (
        bullet.index("archived")
        < bullet.index("`make records-flip CHANGE=<id>`")
        < bullet.index("removed")
    )


@pytest.mark.parametrize("start", ["- The durable truth is ", "- **Truth = "])
def test_the_truth_includes_records_and_model(start):
    statement = _text("skills/spec-stewardship/SKILL.md").split(start)[1].split("\n- ")[0]
    assert "records and model" in " ".join(statement.split())


def test_link_repair_works_without_the_make_target():
    text = _text("skills/spec-stewardship/SKILL.md")
    bullet = " ".join(
        text.split("- **After archive, repair the links.**")[1].split("\n- **")[0].split()
    )
    assert "Where the `Makefile` has `fix-spec-links`" in bullet
    assert "without it" in bullet
    assert "git grep" in bullet
    assert "other open changes" in bullet
