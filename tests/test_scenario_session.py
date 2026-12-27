"""The scenario session (tools/scenarios/session.py, scenario-runner D-4, DEC-2, DEC-14, INV-2).

`claude` is a stub script on PATH that records its arguments; the real one never runs."""

import json
import stat
import sys

import pytest

from tools.scenarios import session
from tools.scenarios.layout import Scenario

LEAD = "claude-opus-5-5"


def make_scenario(tmp_path, timeout_s=30):
    return Scenario(
        path=tmp_path / "scn",
        id="demo",
        entry="demo",
        covers=("a",),
        bundles=("b",),
        prompt="shape this",
        allowed_tools=("Skill", "Read", "Bash(git *)"),
        max_turns=7,
        timeout_s=timeout_s,
        limits={"roles": {"lead": LEAD}},
    )


def result_event(**kw):
    event = {
        "type": "result",
        "is_error": False,
        "total_cost_usd": 0.5,
        "num_turns": 3,
        "result": "done",
    }
    event.update(kw)
    return json.dumps(event)


@pytest.fixture
def stub(tmp_path, monkeypatch):
    """Install a stub `claude`; `install(stdout_lines, code=0, sleep=0)` sets its behaviour."""
    bindir, home = tmp_path / "bin", tmp_path / "home"
    (home / "work").mkdir(parents=True)
    bindir.mkdir()
    log = tmp_path / "args.json"
    monkeypatch.setenv("PATH", f"{bindir}:/usr/bin:/bin")

    def install(lines, code=0, sleep=0):
        script = bindir / "claude"
        script.write_text(
            f"#!{sys.executable}\nimport json, os, sys, time\n"
            f"json.dump({{'argv': sys.argv[1:], 'cwd': os.getcwd(), 'home': os.environ.get('HOME')}}, open({str(log)!r}, 'w'))\n"
            f"time.sleep({sleep})\nsys.stdout.write({chr(10).join(lines)!r})\nsys.exit({code})\n"
        )
        script.chmod(script.stat().st_mode | stat.S_IEXEC)
        return home

    install.log = lambda: json.loads(log.read_text())
    install.home = home
    return install


def test_flags_carry_model_tools_turns_and_cap(tmp_path, stub):
    home = stub([result_event()])
    out = session.run_session(make_scenario(tmp_path), home, cap=1.25)
    seen = stub.log()
    argv = seen["argv"]
    assert argv[:2] == ["-p", "shape this"]

    def flag(name):
        return argv[argv.index(name) + 1]

    assert flag("--model") == LEAD
    assert flag("--output-format") == "stream-json"
    assert flag("--max-turns") == "7"
    assert flag("--allowedTools") == "Skill Read Bash(git *)"
    assert flag("--max-budget-usd") == "1.25"
    assert "--verbose" in argv
    assert "--strict-mcp-config" in argv
    assert seen["cwd"] == str(home / "work")
    assert seen["home"] == str(home)
    assert out.status == "ok"
    assert out.cost == 0.5
    assert out.turns == 3


def test_error_result_is_error(tmp_path, stub):
    home = stub([result_event(is_error=True, result="boom")])
    assert session.run_session(make_scenario(tmp_path), home, cap=1).status == "error"


def test_no_result_event_is_infra(tmp_path, stub):
    home = stub(
        ["not json", json.dumps({"type": "assistant", "message": {"content": []}})], code=137
    )
    out = session.run_session(make_scenario(tmp_path), home, cap=1)
    assert out.status == "infra"
    assert out.cost is None


def test_timeout_is_infra(tmp_path, stub):
    home = stub([result_event()], sleep=5)
    out = session.run_session(make_scenario(tmp_path, timeout_s=1), home, cap=1)
    assert out.status == "infra"


def test_budget_stop_is_stopped(tmp_path, stub):
    # D-32: the spike's field is `subtype` `error_max_budget_usd`, with the cost and turns reported
    home = stub(
        [
            result_event(
                is_error=True, subtype="error_max_budget_usd", total_cost_usd=1.02, num_turns=9
            )
        ]
    )
    out = session.run_session(make_scenario(tmp_path), home, cap=1)
    assert out.status == "stopped"
    assert out.cost == 1.02
    assert out.turns == 9
    assert out.auth_failed is False


def test_other_error_subtype_stays_error(tmp_path, stub):
    home = stub([result_event(is_error=True, subtype="error_max_turns")])
    assert session.run_session(make_scenario(tmp_path), home, cap=1).status == "error"


def test_success_subtype_stays_ok(tmp_path, stub):
    home = stub([result_event(subtype="success")])
    assert session.run_session(make_scenario(tmp_path), home, cap=1).status == "ok"


def test_authentication_error_is_flagged_to_stop_the_batch(tmp_path, stub):
    home = stub(
        [
            result_event(
                is_error=True, result="Invalid API key · Please run /login: authentication failed"
            )
        ]
    )
    out = session.run_session(make_scenario(tmp_path), home, cap=1)
    assert out.status == "error"
    assert out.auth_failed is True


def test_plain_error_is_not_an_auth_failure(tmp_path, stub):
    home = stub([result_event(is_error=True, result="max turns")])
    assert session.run_session(make_scenario(tmp_path), home, cap=1).auth_failed is False


def test_five_statuses():
    assert session.STATUSES == ("ok", "error", "infra", "stopped", "invalid")


def test_non_positive_cap_is_invalid_and_runs_nothing(tmp_path, stub):
    home = stub([result_event()])
    out = session.run_session(make_scenario(tmp_path), home, cap=0)
    assert out.status == "invalid"
    assert not (tmp_path / "args.json").exists()


def test_cap_is_the_smaller_of_remaining_ceiling_and_per_run_cap():
    assert session.run_cap(ceiling=10.0, spent=9.0, cap=3.0) == 1.0
    assert session.run_cap(ceiling=10.0, spent=1.0, cap=3.0) == 3.0
    assert session.run_cap(ceiling=10.0, spent=10.5, cap=3.0) == 0.0


def test_the_command_is_an_argument_list_and_the_login_never_enters_it(tmp_path):
    argv = session.build_command(make_scenario(tmp_path), 1.0)
    assert isinstance(argv, list)
    assert argv[0] == "claude"
    assert not any("credentials" in a.lower() for a in argv)
