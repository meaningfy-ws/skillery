"""The present behaviour of ``check_env.py`` in the lines its cleaning changes.

``own-code-shipped-scripts`` D-3: the mutation run left mutants alive in the line that labels a
missing engine and in the line that reads ``--need any``.
"""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/formal-reasoning/scripts/check_env.py"
_spec = importlib.util.spec_from_file_location("check_env_present", SCRIPT)
check_env = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_env)

MISSING = 3
PAGE = "(see docs/modules/ROOT/pages/bundles/meaningfy-architecture/index.adoc)"


def test_a_missing_clingo_is_named_clingo():
    assert check_env.missing_message("clingo") == (
        "clingo: missing; install it as the `clingo` entry of skillery's dependencies.yaml says "
        + PAGE
    )


def test_a_missing_prolog_is_named_with_its_command():
    assert check_env.missing_message("prolog") == (
        "SWI-Prolog (swipl): missing; install it as the `SWI-Prolog` entry of skillery's "
        "dependencies.yaml says " + PAGE
    )


@pytest.mark.parametrize(
    ("found", "need", "code"),
    [
        ({"clingo": None, "prolog": None}, "any", MISSING),
        ({"clingo": "5.8.0", "prolog": None}, "any", 0),
        ({"clingo": None, "prolog": "SWI-Prolog version 9.2.1"}, "any", 0),
        ({"clingo": None, "prolog": "SWI-Prolog version 9.2.1"}, "clingo", MISSING),
        ({"clingo": None, "prolog": "SWI-Prolog version 9.2.1"}, "prolog", 0),
    ],
)
def test_need_any_asks_for_one_engine_and_a_name_asks_for_that_one(monkeypatch, found, need, code):
    monkeypatch.setattr(check_env, "status", lambda: found)

    assert check_env.main(["--need", need]) == code
