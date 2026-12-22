"""The wording that artefact-governance changes in the skills: one home for the model targets (D-3)."""

from __future__ import annotations

import re
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
GENERATION = SKILLS / "linkml-engineering/references/generation-and-templates.md"
GATES = SKILLS / "linkml-engineering/references/quality-gates.md"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_recipes_point_to_the_scaffold():
    for path in (GENERATION, GATES):
        assert not re.search(r"^(generate-models|check-models):", _text(path), re.M), path.name
    text = _text(GENERATION)
    for name in ("model-extra", "PYDANTIC_FLAGS", "ruff", "gen_neo4j_constraints.py", "gen_neomodel.py"):
        assert name in text, name


def test_generated_folder_is_named():
    text = _text(SKILLS / "conceptual-modelling/SKILL.md")
    assert "model/generated/" in text
    assert "(`models/`" not in text
