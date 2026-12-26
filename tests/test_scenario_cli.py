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
HEADER = (
    "| Date | Id | Scope | Models | Runs | Cap USD | Ceiling USD |\n|---|---|---|---|---|---|---|\n"
)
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
    (scn / "limits.yaml").write_text(
        "roles:\n  lead: claude-opus-5-5\nmax_sessions: 1\nmax_workers: 0\nmax_review_runs: 0\n"
    )
    (scn / "scenario.yaml").write_text(
        "id: demo\nentry: x\ncovers: [a]\nbundles: [b]\nprompt: go\n"
        "allowed_tools: [Read]\nmax_turns: 3\n"
    )
    score = scn / "score"
    score.write_text("#!/bin/sh\necho 'score: 1'\necho 'decisions: 2'\n")
    score.chmod(score.stat().st_mode | stat.S_IEXEC)
    login = tmp_path / "login.json"
    login.write_text(
        json.dumps(
            {
                "claudeAiOauth": {
                    "accessToken": SECRET,
                    "refreshToken": "rt-FAKE",
                    "expiresAt": 9999999999999,
                }
            }
        )
    )
    tmp = tmp_path / "tmp"
    tmp.mkdir()
    out = []
    state = {"calls": [], "result": SessionResult("ok", 0.5, 3), "digest_ok": True, "leak": False}

    def session(scenario, home, cap):
        state["calls"].append(cap)
        assert (
            home / ".claude" / ".credentials.json"
        ).exists()  # the login is present during the run
        if state["leak"]:
            proj = home / ".claude" / "projects" / "p"
            proj.mkdir(parents=True)
            (proj / "s.jsonl").write_text(SECRET if state["leak"] is True else state["leak"])
        return state["result"]

    def digest(root, out_dir):
        out_dir.mkdir()
        (out_dir / "sessions.jsonl").write_text(json.dumps({"main": {"first_ctx": 7}}) + "\n")
        (out_dir / "events.jsonl").write_text(
            json.dumps(
                {
                    "kind": "llm",
                    "agent": "",
                    "name": "claude-opus-5-5",
                    "ts": "1",
                    "tin": 1,
                    "cw": 0,
                    "cr": 0,
                    "out": 2,
                }
            )
            + "\n"
        )
        return state["digest_ok"]

    deps = R.Deps(
        repo=repo,
        login=login,
        tmp_root=tmp,
        home_run=lambda a, c, e: None,
        session=session,
        digest=digest,
        cli_version=lambda: "9.9",
        today=lambda: TODAY,
        env={},
        out=out.append,
    )
    argv = ["run", "--change", "chg", "--approval", "A-1", "--scenario", str(scn)]
    return type(
        "W",
        (),
        dict(
            repo=repo,
            scn=scn,
            deps=deps,
            out=out,
            state=state,
            argv=argv,
            tmp=tmp,
            approvals=approvals,
            evidence=repo / EVIDENCE,
        ),
    )


def lines(world):
    return [json.loads(x) for x in world.evidence.read_text().splitlines()]


def test_ok_run_records_started_then_final_and_cleans_up(world):
    assert scenario_run.main(world.argv, world.deps) == 0
    started, final = lines(world)
    assert started["kind"] == "started"
    assert started["cap"] == 2.0
    assert started["approval"] == "A-1"
    assert final["kind"] == "final"
    assert final["status"] == "ok"
    assert final["run_id"] == started["run_id"]
    assert final["score"] == 1.0
    assert final["decisions"] == 2
    assert final["cost_usd"] == 0.5
    assert final["bundle_version"] == "9.9.9"
    assert final["cli"] == "9.9"
    assert len(final["covers_hash"]) == 64
    assert final["start_tokens"] == 7
    assert final["models"]["lead"] == "claude-opus-5-5"
    assert list(world.tmp.iterdir()) == []  # home and login removed


def test_refusal_without_a_row_runs_nothing_and_exits_2(world):
    world.approvals.write_text(HEADER)
    assert scenario_run.main(world.argv, world.deps) == 2
    assert world.state["calls"] == []
    assert any("REFUSED" in o for o in world.out)


def test_ci_refuses_before_anything_is_written(world):
    world.deps.env = {"CI": "true"}
    assert scenario_run.main(world.argv, world.deps) == 2
    assert world.state["calls"] == []
    assert not world.evidence.exists()


def test_broken_scenario_folder_is_a_refusal(world):
    (world.scn / "limits.yaml").unlink()
    assert scenario_run.main(world.argv, world.deps) == 2
    assert world.state["calls"] == []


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


def test_the_final_record_shows_the_scan_took_place_and_how_many_tokens(world):
    assert scenario_run.main(world.argv, world.deps) == 0
    final = lines(world)[-1]
    assert final["scanned"] is True
    assert final["scanned_tokens"] == 2  # access and refresh token


@pytest.mark.parametrize(
    "login",
    [
        {"claudeAiOauth": {"expiresAt": 9999999999999}},  # no token in the file
        {"claudeAiOauth": {"accessToken": "", "refreshToken": None, "expiresAt": 9999999999999}},
    ],
)
def test_no_token_read_fails_closed_as_invalid(world, login):
    def session(
        scenario, home, cap
    ):  # the login is emptied after the copy, as an unreadable file would be
        (home / ".claude" / ".credentials.json").write_text(json.dumps(login))
        return world.state["result"]

    world.deps.session = session
    assert scenario_run.main(world.argv, world.deps) == 1
    final = lines(world)[-1]
    assert final["status"] == "invalid"
    assert final["scanned"] is False
    assert final["scanned_tokens"] == 0


def test_unreadable_credentials_file_fails_closed_as_invalid(world):
    def session(scenario, home, cap):
        (home / ".claude" / ".credentials.json").write_text("not json")
        return world.state["result"]

    world.deps.session = session
    assert scenario_run.main(world.argv, world.deps) == 1
    final = lines(world)[-1]
    assert final["status"] == "invalid"
    assert final["scanned"] is False


def test_a_run_with_no_session_measure_records_scanned_false(world):
    world.state["result"] = SessionResult("infra")
    scenario_run.main(world.argv, world.deps)
    final = lines(world)[-1]
    assert final["scanned"] is False
    assert final["scanned_tokens"] == 0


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
    assert final["status"] == "infra"
    assert final["cost_usd"] == 2.0


def test_auth_failure_stops_the_batch(world):
    world.approvals.write_text(HEADER + ROW.replace("5.00", "7.00"))
    world.state["result"] = SessionResult("error", 0.1, 1, auth_failed=True)
    assert scenario_run.main(world.argv + ["--runs", "3"], world.deps) == 1
    assert len(world.state["calls"]) == 1


@pytest.mark.parametrize(
    "login",
    [
        None,  # no file
        {"claudeAiOauth": {"accessToken": SECRET, "expiresAt": 1}},  # expired
    ],
)
def test_an_unusable_login_is_a_refusal_that_uses_up_no_run(world, login):
    world.deps.login = world.repo.parent / "other.json"
    if login:
        world.deps.login.write_text(json.dumps(login))
    assert scenario_run.main(world.argv, world.deps) == 2
    assert world.state["calls"] == []
    assert lines(world) == []
    assert any(o.startswith("REFUSED") and "log in" in o for o in world.out)
    assert list(world.tmp.iterdir()) == []


def test_a_login_that_expires_between_runs_stops_the_batch_and_keeps_the_first_run(world):
    def session(scenario, home, cap):
        world.deps.login.write_text(json.dumps({"claudeAiOauth": {"expiresAt": 1}}))
        return world.state["result"]

    world.deps.session = session
    assert scenario_run.main(world.argv + ["--runs", "2"], world.deps) == 2
    assert [l["kind"] for l in lines(world)] == ["started", "final"]


def test_a_failed_home_command_is_infra_at_no_cost_and_stops_the_batch(world):
    def fail(args, cwd, env):
        raise R.home.HomeError("command failed: claude")

    world.deps.home_run = fail
    assert scenario_run.main(world.argv + ["--runs", "2"], world.deps) == 1
    started, final = lines(world)
    assert final["status"] == "infra"
    assert final["cost_usd"] == 0.0
    assert world.state["calls"] == []


def test_an_error_after_the_paid_session_is_recorded_invalid_with_its_cost(world):
    def digest(root, out_dir):
        out_dir.mkdir()
        (out_dir / "sessions.jsonl").write_text('{"main": ')  # measure cannot read it
        return True

    world.deps.digest = digest
    assert scenario_run.main(world.argv, world.deps) == 1
    final = lines(world)[-1]
    assert final["status"] == "invalid"
    assert final["cost_usd"] == 0.5
    assert any("JSONDecodeError" in o for o in world.out)
    assert list(world.tmp.iterdir()) == []


def test_an_unreadable_score_output_is_invalid_but_still_measured_and_kept(world, tmp_path):
    (world.scn / "score").write_text("#!/bin/sh\nprintf 'score: 1\\n\\377\\n'\n")
    assert scenario_run.main(world.argv + ["--keep", str(tmp_path / "kept")], world.deps) == 1
    final = lines(world)[-1]
    assert final["status"] == "invalid"
    assert final["scanned"]
    assert final["models"]
    assert final["kept"]


def test_fewer_than_one_run_and_a_missing_approvals_file_are_refused(world):
    assert scenario_run.main(world.argv + ["--runs", "0"], world.deps) == 2
    world.approvals.unlink()
    assert scenario_run.main(world.argv, world.deps) == 2
    assert "no approvals file" in world.out[-1]
    assert world.state["calls"] == []
    assert not world.evidence.exists()


def test_a_leaked_refresh_token_makes_the_run_invalid(world):
    world.state["leak"] = "rt-FAKE"
    assert scenario_run.main(world.argv, world.deps) == 1
    assert lines(world)[-1]["status"] == "invalid"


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
    stub.write_text(
        "import sys, json\nopen(sys.argv[sys.argv.index('--out') + 1] + '.args', 'w')"
        ".write(json.dumps(sys.argv[1:]))\n"
    )
    monkeypatch.setattr(R, "DIGEST_SCRIPT", stub)
    assert R.run_digest(tmp_path / "root", tmp_path / "out") is True
    args = json.loads((tmp_path / "out.args").read_text())
    assert args == ["--days", "1", "--root", str(tmp_path / "root"), "--out", str(tmp_path / "out")]
    stub.write_text("import sys\nsys.exit(1)\n")
    assert R.run_digest(tmp_path / "root", tmp_path / "out") is False


# ---- compare, accept, affected (scenario-runner D-8, D-9, D-10, INV-3) ----

POLICY = "margin: 0.15\nruns: 3\nscore_tolerance: 0\nmax_reruns: 2\n"


@pytest.fixture
def cmp(world):
    """The `world` plus a policy file and a way to append final records of the current content."""
    from tools.scenarios import record

    (world.repo / "tests" / "scenarios").mkdir(parents=True)
    (world.repo / "tests" / "scenarios" / "policy.yaml").write_text(POLICY)
    current = record.covers_hash(world.repo, ["a"], world.scn)

    def add(n=3, *, cost=0.5, score=1.0, status="ok", covers_hash=None):
        world.evidence.parent.mkdir(parents=True, exist_ok=True)
        with open(world.evidence, "a") as handle:
            for i in range(n):
                handle.write(
                    json.dumps(
                        {
                            "kind": "final",
                            "run_id": f"r{i}-{cost}-{status}",
                            "scenario": "demo",
                            "status": status,
                            "covers_hash": covers_hash or current,
                            "score": score,
                            "cost_usd": cost,
                            "models": {"lead": "claude-opus-5-5"},
                            "cli": "9.9",
                            "sessions": 1,
                            "workers": 0,
                            "review_runs": 0,
                        }
                    )
                    + "\n"
                )

    world.add = add
    world.baseline = world.scn / "baseline.json"
    world.cmp = lambda sub, *extra: [sub, "--change", "chg", "--scenario", str(world.scn), *extra]
    return world


def test_compare_without_a_baseline_prints_no_baseline_and_exits_0(cmp):
    cmp.add()
    assert scenario_run.main(cmp.cmp("compare"), cmp.deps) == 0
    assert cmp.out[-1].startswith("NO-BASELINE demo")
    assert "non-ok 0" in cmp.out[-1]
    assert not cmp.baseline.exists()  # compare never writes the baseline


def test_accept_then_compare_passes_and_a_cost_rise_fails_with_exit_1(cmp):
    cmp.add()
    assert scenario_run.main(cmp.cmp("accept"), cmp.deps) == 0
    assert cmp.baseline.exists()
    assert scenario_run.main(cmp.cmp("compare"), cmp.deps) == 0
    assert cmp.out[-1].startswith("PASS demo")
    cmp.add(cost=0.9)  # +80 %, the latest three
    assert scenario_run.main(cmp.cmp("compare"), cmp.deps) == 1
    assert cmp.out[-1].startswith("FAIL demo")
    assert "$0.50→$0.90" in cmp.out[-1]


def test_accept_refuses_a_failed_verdict_exits_2_and_keeps_the_baseline(cmp):
    cmp.add()
    scenario_run.main(cmp.cmp("accept"), cmp.deps)
    before = cmp.baseline.read_bytes()
    cmp.add(score=0.2)
    assert scenario_run.main(cmp.cmp("accept"), cmp.deps) == 2
    assert cmp.baseline.read_bytes() == before
    assert "REFUSED" in cmp.out[-1]


def test_a_cost_rise_is_accepted_only_with_a_decision_naming_the_scenario(cmp):
    cmp.add()
    scenario_run.main(cmp.cmp("accept"), cmp.deps)
    cmp.add(cost=0.9)
    decision = cmp.repo / "openspec/changes/other/proposal.md"
    decision.parent.mkdir(parents=True)
    decision.write_text("- **DEC-3** demo may cost more.\n")
    assert scenario_run.main(cmp.cmp("accept", "--accept", "other:DEC-3"), cmp.deps) == 0
    assert json.loads(cmp.baseline.read_text())["accepted"] == "other:DEC-3"
    assert scenario_run.main(cmp.cmp("compare"), cmp.deps) == 0


def test_a_decision_that_does_not_name_the_scenario_is_not_accepted(cmp):
    cmp.add()
    scenario_run.main(cmp.cmp("accept"), cmp.deps)
    cmp.add(cost=0.9)
    decision = cmp.repo / "openspec/changes/other/proposal.md"
    decision.parent.mkdir(parents=True)
    decision.write_text("- **DEC-3** another-one may cost more.\n")
    assert scenario_run.main(cmp.cmp("accept", "--accept", "other:DEC-3"), cmp.deps) == 2


def test_accept_takes_one_scenario_per_call(cmp):
    cmp.add()
    argv = ["accept", "--change", "chg", "--scenario", str(cmp.scn), "--scenario", str(cmp.scn)]
    assert scenario_run.main(argv, cmp.deps) == 2
    assert not cmp.baseline.exists()
    assert "one scenario" in cmp.out[-1]


def test_stale_and_insufficient_are_reported_with_exit_1(cmp):
    cmp.add(2)
    assert scenario_run.main(cmp.cmp("compare"), cmp.deps) == 1
    assert cmp.out[-1].startswith("INSUFFICIENT")
    cmp.add(1, covers_hash="old")
    assert scenario_run.main(cmp.cmp("compare"), cmp.deps) == 1
    assert cmp.out[-1].startswith("STALE")


def test_compare_and_accept_refuse_bad_input_with_exit_2(cmp):
    cmp.add()
    assert scenario_run.main(cmp.cmp("compare", "--accept", "nonsense"), cmp.deps) == 2
    (cmp.repo / "tests" / "scenarios" / "policy.yaml").write_text("margin: 0.15\n")
    assert scenario_run.main(cmp.cmp("compare"), cmp.deps) == 2
    (cmp.repo / "tests" / "scenarios" / "policy.yaml").write_text(POLICY)
    (cmp.scn / "limits.yaml").unlink()
    assert scenario_run.main(cmp.cmp("accept"), cmp.deps) == 2
    assert not cmp.baseline.exists()


def test_a_run_and_a_compare_leave_the_baseline_as_it_was(cmp):
    cmp.add()
    scenario_run.main(cmp.cmp("accept"), cmp.deps)
    before = cmp.baseline.read_bytes()
    scenario_run.main(cmp.cmp("compare"), cmp.deps)
    scenario_run.main(cmp.argv, cmp.deps)  # a model-free `run` through the stubs
    assert cmp.baseline.read_bytes() == before


def test_affected_lists_scenarios_without_a_baseline_and_exits_0(cmp, capsys):
    root = str(cmp.scn.parent)
    assert scenario_run.main(["affected", "--root", root], cmp.deps) == 0
    assert any(o.startswith("AFFECTED demo") and "no baseline" in o for o in cmp.out)
    cmp.add()
    scenario_run.main(cmp.cmp("accept"), cmp.deps)
    cmp.out.clear()
    assert scenario_run.main(["affected", "--root", root], cmp.deps) == 0
    assert cmp.out == ["no scenario affected"]


def test_affected_defaults_to_the_repository_scenarios_folder_and_writes_nothing(cmp):
    before = sorted(p for p in cmp.repo.rglob("*") if p.is_file())
    assert scenario_run.main(["affected"], cmp.deps) == 0
    assert cmp.out == ["no scenario affected"]
    assert sorted(p for p in cmp.repo.rglob("*") if p.is_file()) == before


def test_keep_copies_the_run_and_records_where(world, tmp_path):
    keep = tmp_path / "kept"
    assert scenario_run.main(world.argv + ["--keep", str(keep)], world.deps) == 0
    final = lines(world)[-1]
    assert final["kept"] == str(keep / final["run_id"])
    assert (keep / final["run_id"]).is_dir()
    assert not any(SECRET in p.read_text() for p in keep.rglob("*") if p.is_file())
    assert list(world.tmp.iterdir()) == []


def test_without_keep_the_record_says_nothing_was_kept(world):
    assert scenario_run.main(world.argv, world.deps) == 0
    assert lines(world)[-1]["kept"] is None


def test_keep_with_a_leaked_login_keeps_nothing(world, tmp_path):
    world.state["leak"] = True
    keep = tmp_path / "kept"
    assert scenario_run.main(world.argv + ["--keep", str(keep)], world.deps) == 1
    final = lines(world)[-1]
    assert final["kept"] is None
    assert not (keep / final["run_id"]).exists()


def test_keep_with_a_leaked_refresh_token_keeps_nothing(world, tmp_path):
    world.state["leak"] = "rt-FAKE"  # the refresh token, not the access token
    keep = tmp_path / "kept"
    assert scenario_run.main(world.argv + ["--keep", str(keep)], world.deps) == 1
    final = lines(world)[-1]
    assert final["kept"] is None
    assert not (keep / final["run_id"]).exists()


def test_keep_inside_the_repository_is_refused_before_anything_runs(world):
    inside = world.repo / "kept"
    assert scenario_run.main(world.argv + ["--keep", str(inside)], world.deps) == 2
    assert world.state["calls"] == []
    assert not world.evidence.exists()
    assert not inside.exists()
    assert any("REFUSED" in o and "repository" in o for o in world.out)


def test_a_stopped_run_stops_the_batch(world):
    world.approvals.write_text(HEADER + ROW.replace("5.00", "7.00"))
    world.state["result"] = SessionResult("stopped", 2.0, 1)
    assert scenario_run.main(world.argv + ["--runs", "3"], world.deps) == 1
    assert len(world.state["calls"]) == 1
    assert lines(world)[-1]["status"] == "stopped"


def test_help_lists_every_subcommand(capsys):
    with pytest.raises(SystemExit) as exc:
        scenario_run.main(["--help"])
    text = capsys.readouterr().out
    assert exc.value.code == 0
    assert all(s in text for s in ("run", "compare", "accept", "affected"))


def test_help_and_missing_flags(capsys):
    with pytest.raises(SystemExit) as exc:
        scenario_run.main(["run", "--help"])
    assert exc.value.code == 0
    assert "--approval" in capsys.readouterr().out
    with pytest.raises(SystemExit) as exc:
        scenario_run.main(["run", "--change", "x"])
    assert exc.value.code == 2
