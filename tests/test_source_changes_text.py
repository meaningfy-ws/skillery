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
NAVIGATOR = "docs/environment/navigator.md"
USE_CASE = "use-cases/UC-W20-conceptual-modeller.md"


def _text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


@pytest.mark.parametrize("path", [CONCEPTUAL, GENERATION, SETUP, INTERVIEW, MODERNIZING, AGENTS_TEMPLATE, NAVIGATOR, USE_CASE])
def test_no_root_model_path(path):
    text = _text(path)
    assert not ROOT_MODEL.findall(text)
    if path == GENERATION and "generate-models:" not in MAKEFILE.read_text(encoding="utf-8"):
        assert "SCHEMA = $(MODEL_DIR)/schema.yaml" in text


def test_modernizing_names_the_edits():
    text = " ".join(_text(MODERNIZING).split())
    for named in ("MODEL_DIR=model", "check-setup", "three `Makefile` edits", "`check-fit`", "`records-flip`",
                  "`openspec/changes` to `check-records`"):
        assert named in text, named
