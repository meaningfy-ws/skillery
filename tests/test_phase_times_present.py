"""Pins of phase_times.py: the files it opens at configure are closed at unconfigure."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/test-suite-care/scripts/phase_times.py"


def load():
    spec = importlib.util.spec_from_file_location("phase_times_present", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Config:
    """The part of pytest's config the plugin reads."""

    def __init__(self, out, worker=None):
        self.stash = pytest.Stash()
        self.out = out
        if worker:
            self.workerinput = {"workerid": worker}

    def getoption(self, _name):
        return self.out


def test_the_controller_opens_both_files_and_unconfigure_closes_them(tmp_path):
    plugin = load()
    out = tmp_path / "phases.jsonl"
    config = Config(str(out))
    plugin.pytest_configure(config)
    entry = config.stash[plugin._KEY]
    phases, fixtures = entry[0], entry[1]
    assert (phases.name, fixtures.name) == (str(out), f"{out}.fixtures")
    assert (phases.closed, fixtures.closed) == (False, False)
    plugin.pytest_unconfigure(config)
    assert (phases.closed, fixtures.closed) == (True, True)


def test_a_worker_opens_only_its_fixture_file_and_unconfigure_closes_it(tmp_path):
    plugin = load()
    out = tmp_path / "phases.jsonl"
    config = Config(str(out), worker="gw0")
    plugin.pytest_configure(config)
    entry = config.stash[plugin._KEY]
    assert entry[0] is None
    assert entry[1].name == f"{out}.gw0"
    assert not out.exists()
    plugin.pytest_unconfigure(config)
    assert entry[1].closed


def test_without_the_option_nothing_is_opened_and_unconfigure_does_nothing(tmp_path):
    plugin = load()
    config = Config(None)
    plugin.pytest_configure(config)
    assert plugin._KEY not in config.stash
    plugin.pytest_unconfigure(config)
    assert list(tmp_path.iterdir()) == []
