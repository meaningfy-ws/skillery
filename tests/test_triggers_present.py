"""The present behaviour of `tools.trigger_run` on the lines no other test runs.

Written before the lines are cleaned (own-code-repository-tools D-4): each test asserts what the
code does today. No test starts a model: `run_one` is replaced.
"""

import json

import pytest

from tools import trigger_run


def _row(name, query, should, run):
    return {
        "side": "after",
        "set": name,
        "idx": 0,
        "query": query,
        "should_trigger": should,
        "run": run,
        "skills": [name],
        "first_tool": "Skill",
        "fired": True,
        "cost": 0.5,
        "turns": 2,
        "error": False,
    }


def test_main_writes_one_line_per_item_and_run_and_prints_each(tmp_path, monkeypatch, capsys):
    sets = tmp_path / "tests" / "evals" / "triggers"
    sets.mkdir(parents=True)
    alpha = [{"query": "a0", "should_trigger": True}, {"query": "a1", "should_trigger": False}]
    (sets / "alpha.json").write_text(json.dumps(alpha))
    (sets / "beta.json").write_text(json.dumps([{"query": "b0", "should_trigger": False}]))
    calls = []

    def fake(home, max_turns, skill, query):
        calls.append((home, max_turns, skill, query))
        return {
            "skills": [skill],
            "first_tool": "Skill",
            "fired": True,
            "cost": 0.5,
            "turns": 2,
            "error": False,
        }

    monkeypatch.setattr(trigger_run, "REPO", tmp_path)
    monkeypatch.setattr(trigger_run, "run_one", fake)
    out = tmp_path / "out.jsonl"
    out.write_text('{"kept": true}\n')

    assert trigger_run.main(["/h", "after", str(out), "2", "7", "1", "alpha:1", "beta"]) is None

    assert [json.loads(line) for line in out.read_text().splitlines()] == [
        {"kept": True},
        _row("alpha", "a0", True, 0),
        _row("alpha", "a0", True, 1),
        _row("beta", "b0", False, 0),
        _row("beta", "b0", False, 1),
    ]
    assert calls == [
        ("/h", 7, "alpha", "a0"),
        ("/h", 7, "alpha", "a0"),
        ("/h", 7, "beta", "b0"),
        ("/h", 7, "beta", "b0"),
    ]
    assert capsys.readouterr().out == (
        "alpha 0 0 True ['alpha'] 0.5\n"
        "alpha 0 1 True ['alpha'] 0.5\n"
        "beta 0 0 True ['beta'] 0.5\n"
        "beta 0 1 True ['beta'] 0.5\n"
    )


def test_scratch_env_without_a_path_raises_the_key_error_of_the_environment(monkeypatch):
    monkeypatch.delenv("PATH")
    with pytest.raises(KeyError) as caught:
        trigger_run.scratch_env("/h")
    assert caught.value.args == ("PATH",)


def test_scratch_env_without_a_user_holds_an_empty_user(monkeypatch):
    monkeypatch.delenv("USER", raising=False)
    assert trigger_run.scratch_env("/h")["USER"] == ""
