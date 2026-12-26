"""The one module of `tests/` that reads the environment (own-code-tests D-7, INV-2)."""

from tests.config_resolver import environment

NAME = "SKILLERY_TESTS_CONFIG_RESOLVER_TEST"


def test_a_variable_set_after_import_shows_in_the_next_call(monkeypatch):
    monkeypatch.delenv(NAME, raising=False)
    assert NAME not in environment()
    monkeypatch.setenv(NAME, "one")
    assert environment()[NAME] == "one"


def test_changing_the_result_leaves_the_environment_unchanged(monkeypatch):
    monkeypatch.delenv(NAME, raising=False)
    env = environment()
    env[NAME] = "changed"
    assert NAME not in environment()
