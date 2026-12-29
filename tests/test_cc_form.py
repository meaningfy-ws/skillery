"""The form of the concept-classification skill: no package file, and a self-declaring script."""

import ast
import re
import sys
from pathlib import Path

import tomllib

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.settings_file import RUN_NAMES, checked_settings, read_settings
from classifier.domain.settings import (
    DEFAULT_JOBS,
    DEFAULT_MODEL,
    DEFAULT_SECOND_MODEL,
    TreeSettings,
)
from classifier.entrypoints.cli import main

SKILL = Path(__file__).resolve().parents[1] / "skills" / "concept-classification"
EXAMPLES = SKILL / "assets" / "examples"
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


def test_the_example_of_the_quick_start_gives_the_results_it_shows(tmp_path: Path):
    run = tmp_path / "run"

    code = main(
        ["run", str(EXAMPLES / "model.yaml"), "--framework", "rea", "--out", str(run)]
        + ["--answers", str(EXAMPLES / "answers.yaml")]
    )

    assert code == 0
    rows = [line for line in (run / "report.md").read_text("utf-8").splitlines() if "| " in line]
    assert len(rows) == 4  # the head and the three classes
    skill = (SKILL / "SKILL.md").read_text("utf-8").splitlines()
    assert [row for row in rows if row not in skill] == []


def test_the_example_answers_for_the_walk_are_complete(tmp_path: Path):
    run = tmp_path / "run"

    code = main(
        ["run", str(EXAMPLES / "model.yaml"), "--framework", "d3", "--mode", "walk"]
        + ["--answers", str(EXAMPLES / "answers-walk.yaml"), "--out", str(run)]
    )

    assert code == 0
    report = (run / "report.md").read_text("utf-8")
    assert "| Bicycle | Non-Agentive Physical Object |" in report
    assert report.count("| no category |") == 2


def test_the_example_settings_are_the_defaults():
    path = EXAMPLES / "settings.yaml"
    asked = {"mode": "tree", "answerer": "claude"}

    given = checked_settings(TreeSettings, path, {**read_settings(path, RUN_NAMES), **asked})

    assert given == TreeSettings(
        **asked,
        model=DEFAULT_MODEL,
        jobs=DEFAULT_JOBS,
        describe=False,
        second_look=True,
        second_look_model=DEFAULT_SECOND_MODEL,
    )
