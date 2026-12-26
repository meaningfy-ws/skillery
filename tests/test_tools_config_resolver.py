"""The one module of `tools/` that reads the environment (own-code-repository-tools D-6)."""

import pytest

from tools import config_resolver

NAME = "SKILLERY_CONFIG_RESOLVER_TEST"


def test_environment_is_a_copy_read_at_call_time(monkeypatch):
    monkeypatch.setenv(NAME, "one")
    env = config_resolver.environment()
    assert env[NAME] == "one"
    env[NAME] = "changed"
    assert config_resolver.environment()[NAME] == "one"
    monkeypatch.setenv(NAME, "two")
    assert config_resolver.environment()[NAME] == "two"


def test_require_returns_the_value(monkeypatch):
    monkeypatch.setenv(NAME, "value")
    assert config_resolver.require(NAME) == "value"


def test_require_raises_the_key_error_of_the_environment(monkeypatch):
    monkeypatch.delenv(NAME, raising=False)
    with pytest.raises(KeyError) as raised:
        config_resolver.require(NAME)
    assert raised.value.args == (NAME,)


def test_optional_returns_the_value_or_the_default(monkeypatch):
    monkeypatch.setenv(NAME, "value")
    assert config_resolver.optional(NAME) == "value"
    assert config_resolver.optional(NAME, "default") == "value"
    monkeypatch.delenv(NAME)
    assert config_resolver.optional(NAME) is None
    assert config_resolver.optional(NAME, "default") == "default"
