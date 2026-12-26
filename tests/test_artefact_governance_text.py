"""The wording that artefact-governance changes in the skills: one home for the model targets (D-3)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
GENERATION = SKILLS / "linkml-engineering/references/generation-and-templates.md"
GATES = SKILLS / "linkml-engineering/references/quality-gates.md"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_recipes_point_to_the_scaffold():
    for path in (GENERATION, GATES):
        assert not re.search(r"^(generate-models|check-models):", _text(path), re.M), path.name
    text = _text(GENERATION)
    for name in (
        "model-extra",
        "PYDANTIC_FLAGS",
        "ruff",
        "gen_neo4j_constraints.py",
        "gen_neomodel.py",
    ):
        assert name in text, name


def test_living_specification_points_to_the_registry():
    text = _text(SKILLS / "living-specification/SKILL.md")
    (pointer,) = [line for line in text.split("\n\n") if "artefacts.csv" in line]
    assert "`project-setup` scaffolds" in " ".join(pointer.split())
    assert "modules/architecture" not in text
    assert "assets/templates" not in text
    assert "accepted ADR" not in " ".join(text.split())
    (mistake,) = [line for line in text.splitlines() if line.startswith("| Recording a read-back")]
    assert "a row's `read_by` and the page's record do not replace" in mistake


@pytest.mark.parametrize(
    "name, start",
    [
        ("SKILL.md", "**Archetypes.**"),
        ("references/ci-and-infra.md", "CI is a light lint"),
        ("assets/templates/project/README.md.tmpl", "`make check-all`"),
        ("assets/templates/project/CONTRIBUTING.md.tmpl", "CI is a light lint"),
    ],
)
def test_ci_statements_name_the_lane(name, start):
    (statement,) = [p for p in _text(SKILLS / "project-setup" / name).split("\n\n") if start in p]
    words = " ".join(statement.split())
    assert "job `artefacts`" in words, words


@pytest.mark.parametrize(
    "name, start",
    [
        ("SKILL.md", "**Archetypes.**"),
        ("assets/templates/project/README.md.tmpl", "`make check-all`"),
        ("assets/templates/project/CONTRIBUTING.md.tmpl", "CI is a light lint"),
    ],
)
def test_the_artefacts_job_is_only_for_product_and_library(name, start):
    (statement,) = [p for p in _text(SKILLS / "project-setup" / name).split("\n\n") if start in p]
    words = " ".join(statement.split())
    assert "product or library" in words, words
    assert "doc-only" in words, words


def test_generated_folder_is_named():
    text = _text(SKILLS / "conceptual-modelling/SKILL.md")
    assert "model/generated/" in text
    assert "(`models/`" not in text


def test_one_status_vocabulary():
    skill = SKILLS / "architecture/SKILL.md"
    reference = SKILLS / "architecture/references/architecture-index-page.md"
    mapping = (
        "A decision's status is its row's: draft while proposed; planned or present once the developer "
        "accepted it, after the walkthrough. A superseded one keeps its row, its successor's "
        "`supersedes` names it; a rejected one's draft row and page are removed."
    )
    words = " ".join(_text(reference).split())
    assert words.count(mapping) == 1
    for name, text in (
        (skill.name, " ".join(_text(skill).split())),
        (reference.name, words.replace(mapping, "")),
    ):
        assert not re.findall(r"accepted|proposed|status line", text, re.I), name
    assert skill.stat().st_size <= 9063
