"""The present behaviour of the scenario tools on the lines no other test runs.

Written before the lines are cleaned (own-code-repository-tools D-4): each test asserts what the
code does today.
"""

import subprocess
import sys
from pathlib import Path

import pytest

from tests.test_scenario_layout import GOOD_LIMITS, make
from tools.scenarios import home, run
from tools.scenarios.layout import LayoutError, load_scenario

REPO = Path(__file__).resolve().parents[1]


def test_sweep_removes_a_home_whose_login_cannot_be_removed(tmp_path, monkeypatch):
    left = tmp_path / f"{home.PREFIX}locked"
    (left / ".claude").mkdir(parents=True)

    def refuse(folder):
        raise OSError("locked")

    monkeypatch.setattr(home, "_remove_login", refuse)
    assert home.sweep(tmp_path) == [left]
    assert not left.exists()


def test_roles_without_a_lead_fail_and_say_so(tmp_path):
    limits = {**GOOD_LIMITS, "roles": {"worker": "claude-opus-5-5"}}
    with pytest.raises(LayoutError) as caught:
        load_scenario(make(tmp_path, limits=limits))
    assert str(caught.value) == "s1: limits.yaml roles must name `lead`"


@pytest.mark.parametrize("name", ["scenario.yaml", "limits.yaml"])
def test_a_file_that_is_no_mapping_fails_and_is_named(tmp_path, name):
    folder = make(tmp_path)
    (folder / name).write_text("- a\n")
    with pytest.raises(LayoutError) as caught:
        load_scenario(folder)
    assert str(caught.value) == f"s1: {name} is not a mapping"


def test_the_default_environment_of_deps_is_a_copy_taken_at_construction(monkeypatch):
    monkeypatch.setenv("SKILLERY_PRESENT", "1")
    deps = run.Deps()
    monkeypatch.setenv("SKILLERY_PRESENT", "2")
    assert isinstance(deps.env, dict)
    assert deps.env["SKILLERY_PRESENT"] == "1"


def test_the_runner_started_by_its_path_finds_its_own_modules(tmp_path):
    done = subprocess.run(
        [sys.executable, str(REPO / "tools" / "scenario_run.py"), "affected", "--root", "."],
        cwd=tmp_path,
        env={},
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert (done.returncode, done.stdout, done.stderr) == (0, "no scenario affected\n", "")
