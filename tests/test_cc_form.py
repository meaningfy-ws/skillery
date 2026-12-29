"""The form of the concept-classification skill: no package file, and a self-declaring script."""

import ast
import re
from pathlib import Path

import tomllib

SKILL = Path(__file__).resolve().parents[1] / "skills" / "concept-classification"
SCRIPT = SKILL / "scripts" / "classify.py"


def test_the_skill_holds_no_package_or_lock_file():
    found = [
        path
        for pattern in ("pyproject.toml", "*.lock", "requirements*.txt")
        for path in SKILL.rglob(pattern)
    ]

    assert found == []


def test_the_script_declares_its_dependencies_inline():
    block = re.search(r"(?m)^# /// script\n((?:#.*\n)*?)# ///$", SCRIPT.read_text("utf-8"))
    assert block is not None
    metadata = tomllib.loads(re.sub(r"(?m)^# ?", "", block.group(1)))

    assert metadata == {
        "requires-python": ">=3.10",
        "dependencies": ["pyyaml>=6", "pydantic>=2.11", "linkml-runtime>=1.8"],
    }


def test_the_script_names_its_origin():
    docstring = ast.get_docstring(ast.parse(SCRIPT.read_text("utf-8")))

    assert docstring is not None
    assert "meaningfy-ws/vaultsmith-meaningfy-tenant" in docstring
    assert "b6052aaf" in docstring
    assert "imported and adapted" in docstring
