"""The `run` subcommand (tools/scenario_run.py, tools/scenarios/run.py, scenario-runner D-2, D-5, INV-1, INV-2).

No model runs: the session, the digest and every external command are stubs; the login is a fake file."""
import datetime as dt
import json
import stat
import sys
from pathlib import Path

import pytest

from tools import scenario_run
from tools.scenarios import run as R
from tools.scenarios.session import SessionResult

SECRET = "sk-ant-FAKE-ACCESS"
TODAY = dt.date(2026, 12, 15)
HEADER = "| Date | Id | Scope | Models | Runs | Cap USD | Ceiling USD |\n|---|---|---|---|---|---|---|\n"
ROW = "| 2026-12-15 | A-1 | demo | claude-opus-5-5 | 3 | 2.00 | 5.00 |\n"
EVIDENCE = "openspec/changes/chg/evidence/scenario-runs.jsonl"


@pytest.fixture
def world(tmp_path):
    repo = tmp_path / "repo"
    (repo / "skills" / "a").mkdir(parents=True)
    (repo / "skills" / "a" / "SKILL.md").write_text("x")
    (repo / "VERSION").write_text("9.9.9\n")
    (repo / "openspec/changes/chg/inputs").mkdir(parents=True)
    approvals = repo / "openspec/changes/chg/inputs/approvals.md"
    approvals.write_text(HEADER + ROW)
    scn = tmp_path / "scn"
    (scn / "input").mkdir(parents=True)
    (scn / "expected.md").write_text("e")
    (scn / "limits.yaml").write_text("roles:\n  lead: claude-opus-5-5\nmax_sessions: 1\nmax_workers: 0\nmax_review_runs: 0\n")
    (scn / "scenario.yaml").write_text("id: demo\nentry: x\ncovers: [a]\nbundles: [b]\nprompt: go\n"
                                       "allowed_tools: [Read]\nmax_turns: 3\n")
    score = scn / "score"
    score.write_text("#!/bin/sh\necho 'score: 1'\necho 'decisions: 2'\n")
    score.chmod(score.stat().st_mode | stat.S_IEXEC)
    login = tmp_path / "login.json"
    login.write_text(json.dumps({"claudeAiOauth": {"accessToken": SECRET, "refreshToken": "rt-FAKE",
                                                   "expiresAt": 9999999999999}}))
    tmp = tmp_path / "tmp"
    tmp.mkdir()
    out = []
    state = {"calls": [], "result": SessionResult("ok", 0.5, 3), "digest_ok": True, "leak": False}

    def session(scenario, home, cap):
        state["calls"].append(cap)
        assert (home / ".claude" / ".credentials.json").exists()  # the login is present during the run
        if state["leak"]:
            proj = home / ".claude" / "projects" / "p"
            proj.mkdir(parents=True)
            (proj / "s.jsonl").write_text(SECRET)
        return state["result"]

    def digest(root, out_dir):
        out_dir.mkdir()
        (out_dir / "sessions.jsonl").write_text(json.dumps({"main": {"first_ctx": 7}}) + "\n")
        (out_dir / "events.jsonl").write_text(json.dumps({"kind": "llm", "agent": "", "name": "claude-opus-5-5",
                                                          "ts": "1", "tin": 1, "cw": 0, "cr": 0, "out": 2}) + "\n")
        return state["digest_ok"]

    deps = R.Deps(repo=repo, login=login, tmp_root=tmp, home_run=lambda a, c, e: None, session=session,
                  digest=digest, cli_version=lambda: "9.9", today=lambda: TODAY, env={}, out=out.append)
    argv = ["run", "--change", "chg", "--approval", "A-1", "--scenario", str(scn)]
    return type("W", (), dict(repo=repo, scn=scn, deps=deps, out=out, state=state, argv=argv, tmp=tmp,
                              approvals=approvals, evidence=repo / EVIDENCE))


def lines(world):
    return [json.loads(x) for x in world.evidence.read_text().splitlines()]


def test_ok_run_records_started_then_final_and_cleans_up(world):
    assert scenario_run.main(world.argv, world.deps) == 0
    started, final = lines(world)
    assert started["kind"] == "started" and started["cap"] == 2.0 and started["approval"] == "A-1"
    assert final["kind"] == "final" and final["status"] == "ok" and final["run_id"] == started["run_id"]
    assert final["score"] == 1.0 and final["decisions"] == 2 and final["cost_usd"] == 0.5
    assert final["bundle_version"] == "9.9.9" and final["cli"] == "9.9" and len(final["covers_hash"]) == 64
    assert final["start_tokens"] == 7 and final["models"]["lead"] == "claude-opus-5-5"
    assert list(world.tmp.iterdir()) == []  # home and login removed


def test_refusal_without_a_row_runs_nothing_and_exits_2(world):
    world.approvals.write_text(HEADER)
    assert scenario_run.main(world.argv, world.deps) == 2
    assert world.state["calls"] == [] and any("REFUSED" in o for o in world.out)


def test_ci_refuses_before_anything_is_written(world):
    world.deps.env = {"CI": "true"}
    assert scenario_run.main(world.argv, world.deps) == 2
    assert world.state["calls"] == [] and not world.evidence.exists()


def test_broken_scenario_folder_is_a_refusal(world):
    (world.scn / "limits.yaml").unlink()
    assert scenario_run.main(world.argv, world.deps) == 2 and world.state["calls"] == []


def test_non_ok_session_exits_1_and_records_its_status(world):
    world.state["result"] = SessionResult("error", 0.4, 2)
    assert scenario_run.main(world.argv, world.deps) == 1
    assert lines(world)[-1]["status"] == "error"


def test_each_run_gets_the_cap_and_runs_are_counted(world):
    world.approvals.write_text(HEADER + ROW.replace("5.00", "7.00"))
    assert scenario_run.main(world.argv + ["--runs", "3"], world.deps) == 0
    assert world.state["calls"] == [2.0, 2.0, 2.0]
    assert scenario_run.main(world.argv, world.deps) == 2  # 3 of 3 runs used


def test_leaked_login_makes_the_run_invalid(world):
    world.state["leak"] = True
    assert scenario_run.main(world.argv, world.deps) == 1
    assert lines(world)[-1]["status"] == "invalid"


def test_score_failure_and_digest_failure_are_invalid(world):
    (world.scn / "score").write_text("#!/bin/sh\nexit 3\n")
    assert scenario_run.main(world.argv, world.deps) == 1
    assert lines(world)[-1]["status"] == "invalid"
    (world.scn / "score").write_text("#!/bin/sh\necho 'score: 1'\n")
    world.state["digest_ok"] = False
    assert scenario_run.main(world.argv, world.deps) == 1
    assert lines(world)[-1]["status"] == "invalid"


def test_unreported_cost_is_charged_the_cap(world):
    world.state["result"] = SessionResult("infra")
    assert scenario_run.main(world.argv, world.deps) == 1
    final = lines(world)[-1]
    assert final["status"] == "infra" and final["cost_usd"] == 2.0


def test_auth_failure_stops_the_batch(world):
    world.approvals.write_text(HEADER + ROW.replace("5.00", "7.00"))
    world.state["result"] = SessionResult("error", 0.1, 1, auth_failed=True)
    assert scenario_run.main(world.argv + ["--runs", "3"], world.deps) == 1
    assert len(world.state["calls"]) == 1


def test_missing_login_is_a_refusal_with_a_final_line_and_no_home_left(world):
    world.deps.login = world.repo.parent / "nope.json"
    assert scenario_run.main(world.argv, world.deps) == 2
    assert world.state["calls"] == [] and lines(world)[-1]["cost_usd"] == 0.0
    assert list(world.tmp.iterdir()) == []


def test_login_removed_when_the_session_raises(world):
    def boom(*a):
        raise RuntimeError("crash")
    world.deps.session = boom
    with pytest.raises(RuntimeError):
        scenario_run.main(world.argv, world.deps)
    assert list(world.tmp.iterdir()) == []
    assert [l["kind"] for l in lines(world)] == ["started"]  # killed: charged at its cap by `spent`


def test_second_call_is_refused_by_the_lock(world):
    from tools.scenarios import record
    with record.open_evidence(world.evidence):
        assert scenario_run.main(world.argv, world.deps) == 2
    assert world.state["calls"] == []


def test_leftover_homes_are_swept_at_start(world):
    old = world.tmp / "skillery-scenario-old"
    old.mkdir()
    scenario_run.main(world.argv, world.deps)
    assert not old.exists()


def test_digest_is_a_command_with_an_argument_list(tmp_path, monkeypatch):
    stub = tmp_path / "digest.py"
    stub.write_text("import sys, json\nopen(sys.argv[sys.argv.index('--out') + 1] + '.args', 'w')"
                    ".write(json.dumps(sys.argv[1:]))\n")
    monkeypatch.setattr(R, "DIGEST_SCRIPT", stub)
    assert R.run_digest(tmp_path / "root", tmp_path / "out") is True
    args = json.loads((tmp_path / "out.args").read_text())
    assert args == ["--days", "1", "--root", str(tmp_path / "root"), "--out", str(tmp_path / "out")]
    stub.write_text("import sys\nsys.exit(1)\n")
    assert R.run_digest(tmp_path / "root", tmp_path / "out") is False


def test_help_and_missing_flags(capsys):
    with pytest.raises(SystemExit) as exc:
        scenario_run.main(["run", "--help"])
    assert exc.value.code == 0 and "--approval" in capsys.readouterr().out
    with pytest.raises(SystemExit) as exc:
        scenario_run.main(["run", "--change", "x"])
    assert exc.value.code == 2
