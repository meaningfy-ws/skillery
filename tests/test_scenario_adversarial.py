"""Adversarial tests of stage 3 (scenario-runner): token scan, upload, accept, affected, compare order.

No model, no network, no real Langfuse call: LANGFUSE_* is cleared and urlopen is stubbed to fail."""

import json
from pathlib import Path

import pytest

from tests.config_resolver import environment
from tools.scenarios import affected, baseline, compare, record, run, session, upload
from tools.scenarios.refusal import Refused
from tools.scenarios.run import Deps

TOKEN, REFRESH = "sk-ant-oat-FAKE-ACCESS", "sk-ant-ort-FAKE-REFRESH"
KEYS = {
    "LANGFUSE_BASE_URL": "http://lf.invalid",
    "LANGFUSE_PUBLIC_KEY": "pk",
    "LANGFUSE_SECRET_KEY": "sk",
}


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    for name in list(environment()):
        if name.startswith(("LANGFUSE", "CC_LANGFUSE")):
            monkeypatch.delenv(name)

    def refuse(*args, **kwargs):
        raise AssertionError("a test reached the network")

    monkeypatch.setattr("urllib.request.urlopen", refuse)


# ---- (1) the token scan in run.py -------------------------------------------------------------


def make_home(tmp_path, creds="default", transcripts=()):
    home = tmp_path / "home"
    (home / ".claude" / "projects").mkdir(parents=True)
    if creds == "default":
        creds = json.dumps({"claudeAiOauth": {"accessToken": TOKEN, "refreshToken": REFRESH}})
    if creds is not None:
        (home / ".claude" / ".credentials.json").write_text(creds)
    for rel, text in transcripts:
        path = home / ".claude" / "projects" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return home


def measured(home):
    return run.measure_run(home, Deps(digest=lambda root, out: True))


def test_clean_transcripts_with_both_tokens_read_are_valid(tmp_path):
    result = measured(make_home(tmp_path, transcripts=[("a/s.jsonl", '{"x": "hello"}\n')]))
    assert result["invalid"] is False
    assert result["scanned_tokens"] == 2


@pytest.mark.parametrize("where", ["a/main.jsonl", "a/sub/agent-1.jsonl", "deep/er/est/x.jsonl"])
def test_access_token_in_any_transcript_depth_is_invalid(tmp_path, where):
    assert (
        measured(make_home(tmp_path, transcripts=[(where, f'{{"t": "{TOKEN}"}}\n')]))["invalid"]
        is True
    )


@pytest.mark.parametrize("where", ["a/main.jsonl", "a/subagents/agent-2.jsonl"])
def test_refresh_token_in_a_transcript_is_invalid(tmp_path, where):
    assert (
        measured(make_home(tmp_path, transcripts=[(where, f'{{"t": "{REFRESH}"}}\n')]))["invalid"]
        is True
    )


def test_token_embedded_in_a_longer_string_or_a_second_line_is_caught(tmp_path):
    text = '{"a": 1}\n{"b": "prefix-' + TOKEN + '-suffix"}\n'
    assert measured(make_home(tmp_path, transcripts=[("a/s.jsonl", text)]))["invalid"] is True


@pytest.mark.parametrize(
    "creds",
    [
        None,
        "",
        "not json",
        "[]",
        "null",
        "{}",
        '{"claudeAiOauth": null}',
        '{"claudeAiOauth": {}}',
        '{"claudeAiOauth": {"accessToken": ""}}',
        '{"claudeAiOauth": []}',
        '{"claudeAiOauth": "x"}',
        '{"claudeAiOauth": {"accessToken": 5, "refreshToken": ["x"]}}',
    ],
)
def test_no_readable_token_fails_closed(tmp_path, creds):
    """With nothing to scan for, the run is invalid, whatever the credentials look like.
    found: `"claudeAiOauth": null` (or a list or string) raises AttributeError in `_login_tokens`
    instead of failing closed."""
    result = measured(make_home(tmp_path, creds=creds, transcripts=[("a/s.jsonl", "{}\n")]))
    assert result["invalid"] is True
    assert result["scanned"] is False


def test_only_a_refresh_token_present_is_still_scanned_for(tmp_path):
    creds = json.dumps({"claudeAiOauth": {"refreshToken": REFRESH}})
    assert (
        measured(make_home(tmp_path, creds=creds, transcripts=[("a/s.jsonl", REFRESH)]))["invalid"]
        is True
    )


def test_failed_digest_gives_no_measure_so_the_run_is_invalid(tmp_path):
    assert run.measure_run(make_home(tmp_path), Deps(digest=lambda r, o: False)) is None
    assert run.final_status(session.SessionResult("ok"), 1.0, None) == "invalid"


def test_ok_session_with_a_leak_or_no_score_is_never_ok():
    assert run.final_status(session.SessionResult("ok"), 1.0, {"invalid": True}) == "invalid"
    assert run.final_status(session.SessionResult("ok"), None, {"invalid": False}) == "invalid"


@pytest.mark.parametrize("status", ["timeout", "killed", "error", "budget"])
def test_a_session_that_did_not_finish_but_leaked_the_login_is_invalid(status):
    """found: final_status returns the session's own status first, so a leaked login under a
    timed-out or killed run is recorded as that status, not `invalid`, and `upload` is not blocked."""
    assert run.final_status(session.SessionResult(status), None, {"invalid": True}) == "invalid"


def test_a_leak_in_a_non_jsonl_transcript_file_is_caught(tmp_path):
    """found: the scan reads only *.jsonl; a token in a tool-result text file under projects/ passes."""
    result = measured(
        make_home(tmp_path, transcripts=[("a/tool-results/out.txt", f"echo {TOKEN}")])
    )
    assert result["invalid"] is True


# ---- (2) upload.py ----------------------------------------------------------------------------


def final(run_id="r1", started="2026-12-15T10:00:00+00:00", status="ok", **extra):
    base = {
        "kind": "final",
        "run_id": run_id,
        "scenario": "demo",
        "covers_hash": "h",
        "bundle_version": "9.9.9",
        "cli": "2.0",
        "approval": "A-1",
        "started": started,
        "status": status,
        "score": 1.0,
        "decisions": 2,
        "models": {"lead": "claude-opus-5-5"},
        "sessions": 1,
        "workers": 0,
        "review_runs": 0,
        "tokens": {"shaping/1": 100},
        "marks": 1,
        "start_tokens": 7,
        "cost_usd": 0.5,
    }
    return {**base, **extra}


class Scn:
    id, covers, bundles = "demo", ("skill-a",), ("bundle-x",)


@pytest.fixture
def uworld(tmp_path):
    repo = tmp_path / "repo"
    (repo / "openspec/changes/chg/evidence").mkdir(parents=True)
    scn = tmp_path / "scn"
    (scn / "input").mkdir(parents=True)
    (scn / "expected.md").write_text("e")
    (scn / "limits.yaml").write_text(
        "roles:\n  lead: claude-opus-5-5\nmax_sessions: 1\nmax_workers: 0\nmax_review_runs: 0\n"
    )
    (scn / "scenario.yaml").write_text(
        "id: demo\nentry: x\ncovers: [skill-a]\nbundles: [bundle-x]\n"
        "prompt: go\nallowed_tools: [Read]\nmax_turns: 3\n"
    )
    (scn / "score").write_text("#!/bin/sh\necho 'score: 1'\n")
    (scn / "score").chmod(0o755)
    calls, out = [], []

    def post(path, body):
        calls.append((path, body))
        return 200, json.dumps({"id": "ds-1"})

    def write(*records):
        (repo / "openspec/changes/chg/evidence/scenario-runs.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in records)
        )

    return {"repo": repo, "scn": scn, "calls": calls, "out": out, "post": post, "write": write}


def go(w, env=None, records=()):
    w["write"](*records)
    deps = Deps(repo=w["repo"], env=dict(KEYS) if env is None else env, out=w["out"].append)
    return upload.upload_command("chg", w["scn"], deps, post_fn=w["post"])


def test_a_stray_secret_field_in_a_record_never_reaches_a_span(uworld):
    rec = final(token=TOKEN, error=TOKEN, stdout=TOKEN, secret=REFRESH)
    assert go(uworld, records=[rec]) == 0
    assert TOKEN not in json.dumps(uworld["calls"])
    assert REFRESH not in json.dumps(uworld["calls"])


def test_langfuse_secret_key_never_reaches_a_posted_body(uworld):
    env = {**KEYS, "LANGFUSE_SECRET_KEY": "sk-lf-VERYSECRET"}
    assert go(uworld, env=env, records=[final()]) == 0
    assert "VERYSECRET" not in json.dumps(uworld["calls"])


@pytest.mark.parametrize("missing", list(upload.KEYS))
@pytest.mark.parametrize("value", [None, ""])
def test_each_missing_or_empty_key_refuses_before_any_post(uworld, missing, value):
    env = (
        {**KEYS, missing: value}
        if value is not None
        else {k: v for k, v in KEYS.items() if k != missing}
    )
    assert go(uworld, env=env, records=[final()]) == 2
    assert uworld["calls"] == []
    assert "REFUSED" in uworld["out"][0]


def test_no_keys_at_all_and_no_records_refuse(uworld):
    assert go(uworld, env={}, records=[final()]) == 2
    assert uworld["calls"] == []
    assert go(uworld, records=[]) == 2
    assert uworld["calls"] == []


def test_one_invalid_record_among_many_blocks_the_whole_upload(uworld):
    recs = [final("a"), final("b", status="invalid"), final("c")]
    assert go(uworld, records=recs) == 2
    assert uworld["calls"] == []


def test_a_record_of_another_scenario_that_is_invalid_does_not_block_this_one(uworld):
    assert go(uworld, records=[final("a"), final("b", scenario="other", status="invalid")]) == 0


def test_trace_ids_are_distinct_across_runs_positions_and_scenarios():
    base = final()
    ids = {
        upload.trace_id(base, 0),
        upload.trace_id(final("r2"), 0),
        upload.trace_id(base, 1),
        upload.trace_id(final(started="2026-12-15T10:00:01+00:00"), 0),
        upload.trace_id(final(scenario="other"), 0),
    }
    assert len(ids) == 5
    assert all(len(i) == 32 for i in ids)


def test_a_re_upload_of_the_same_record_gives_the_same_ids(uworld):
    go(uworld, records=[final()])
    first = [c for c in uworld["calls"] if "otel" in c[0]]
    uworld["calls"].clear()
    go(uworld, records=[final()])
    again = [c for c in uworld["calls"] if "otel" in c[0]]

    def key(c):
        return c[1]["resourceSpans"][0]["scopeSpans"][0]["spans"][0]["traceId"]

    assert key(first[0]) == key(again[0])


def test_two_runs_in_one_upload_have_distinct_trace_span_and_score_ids(uworld):
    assert go(uworld, records=[final("a"), final("b")]) == 0
    spans = [
        c[1]["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        for c in uworld["calls"]
        if "otel" in c[0]
    ]
    scores = [c[1]["id"] for c in uworld["calls"] if c[0].endswith("/scores")]
    assert len({s["traceId"] for s in spans}) == 2
    assert len({s["spanId"] for s in spans}) == 2
    assert len(set(scores)) == len(scores) == 4


def test_identical_run_id_and_start_in_two_positions_still_get_distinct_traces(uworld):
    """A duplicated line in the evidence file must not collapse two traces into one."""
    assert go(uworld, records=[final("a"), final("a")]) == 0
    spans = [
        c[1]["resourceSpans"][0]["scopeSpans"][0]["spans"][0]["traceId"]
        for c in uworld["calls"]
        if "otel" in c[0]
    ]
    assert len(set(spans)) == 2


# ---- (3) accept --------------------------------------------------------------------------------

POLICY = compare.Policy(margin=0.15, runs=3, score_tolerance=0.0, max_reruns=2)
LIMITS = {"max_sessions": 1, "max_workers": 2, "max_review_runs": 1}
MODELS, CLI = {"lead": "m"}, "2.1 (Claude Code)"


def rec(score=1.0, cost=0.8, **kw):
    return {
        **{
            "kind": "final",
            "run_id": "r",
            "scenario": "demo",
            "covers_hash": "H1",
            "status": "ok",
            "score": score,
            "cost_usd": cost,
            "models": MODELS,
            "cli": CLI,
            "sessions": 1,
            "workers": 0,
            "review_runs": 0,
            "decisions": 2,
            "start_tokens": 10,
        },
        **kw,
    }


def judge(records, existing=None, **kw):
    return compare.compare("demo", records, existing, POLICY, "H1", LIMITS, **kw)


BASE = {
    "covers_hash": "H1",
    "models": MODELS,
    "cli": CLI,
    "medians": {"score": 1.0, "cost_usd": 0.8},
}


@pytest.mark.parametrize(
    "code",
    [
        "FAIL score",
        "FAIL cost",
        "FAIL limit max_workers",
        "STALE",
        "INSUFFICIENT",
        "INCOMPARABLE",
        "pass",
        "Pass",
        "PASS ",
        "",
        "NO_BASELINE",
        "ACCEPTED",
    ],
)
def test_accept_refuses_every_verdict_not_pass_or_no_baseline_and_writes_nothing(tmp_path, code):
    verdict = compare.Verdict(code, "x", (rec(), rec(), rec()))
    with pytest.raises(Refused):
        baseline.accept(tmp_path, "demo", verdict, "H1")
    assert list(tmp_path.iterdir()) == []


def test_a_refused_accept_leaves_an_existing_baseline_byte_identical(tmp_path):
    (tmp_path / "baseline.json").write_text(json.dumps(BASE))
    before = (tmp_path / "baseline.json").read_bytes()
    for verdict in (
        judge([rec(score=0.1)] * 3, BASE),
        judge([rec()], BASE),
        judge([rec(cost=9.0)] * 3, BASE),
    ):
        with pytest.raises(Refused):
            baseline.accept(tmp_path, "demo", verdict, "H1")
    assert (tmp_path / "baseline.json").read_bytes() == before
    assert [p.name for p in tmp_path.iterdir()] == ["baseline.json"]


def test_no_baseline_verdict_cannot_overwrite_an_existing_baseline(tmp_path):
    (tmp_path / "baseline.json").write_text(json.dumps(BASE))
    before = (tmp_path / "baseline.json").read_bytes()
    with pytest.raises(Refused):
        baseline.accept(tmp_path, "demo", judge([rec()] * 3, None), "H1")
    assert (tmp_path / "baseline.json").read_bytes() == before


def test_empty_records_and_a_wrong_run_count_refuse_even_under_pass(tmp_path):
    for verdict, runs in (
        (compare.Verdict("PASS", "x", ()), None),
        (compare.Verdict("PASS", "x", (rec(),)), 3),
    ):
        with pytest.raises(Refused):
            baseline.accept(tmp_path, "demo", verdict, "H1", runs)
    assert list(tmp_path.iterdir()) == []


def test_accept_writes_only_baseline_json_and_leaves_no_temp_file(tmp_path):
    baseline.accept(tmp_path, "demo", judge([rec()] * 3), "H1")
    assert [p.name for p in tmp_path.iterdir()] == ["baseline.json"]


def test_a_cost_rise_with_an_unrelated_decision_is_refused_by_accept(tmp_path):
    verdict = judge(
        [rec(cost=2.0)] * 3, BASE, accept="chg:DEC-1", texts=["- DEC-1: unrelated demo-2 only"]
    )
    assert verdict.code == "FAIL cost"
    with pytest.raises(Refused):
        baseline.accept(tmp_path, "demo", verdict, "H1")


def test_compare_and_a_lookup_of_the_baseline_never_write_it(tmp_path):
    (tmp_path / "baseline.json").write_text(json.dumps(BASE))
    snap = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    judge([rec(cost=2.0)] * 3, baseline.load(tmp_path))
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == snap


@pytest.mark.parametrize(
    "text",
    [
        "chg:DEC-1\n",
        "chg:DEC-1 ",
        "../x:DEC-1",
        "a/b:DEC-1",
        "chg:DEC-",
        ":DEC-1",
        "chg:dec-1",
        "chg:DEC-1:DEC-2",
        "",
        "chg",
    ],
)
def test_parse_accept_refuses_anything_but_change_colon_dec(text):
    with pytest.raises(Refused):
        compare.parse_accept(text)


# ---- (4) affected hashes -----------------------------------------------------------------------


def make_repo(root: Path, covers=("alpha",)):
    for skill in ("alpha", "gamma"):
        (root / "skills" / skill).mkdir(parents=True, exist_ok=True)
        (root / "skills" / skill / "SKILL.md").write_text(f"{skill} body")
    (root / "bundles" / "b").mkdir(parents=True, exist_ok=True)
    (root / "bundles" / "b" / "SKILL.md").write_text("generated")
    folder = root / "tests" / "scenarios" / "demo"
    (folder / "input").mkdir(parents=True)
    (folder / "expected.md").write_text("e")
    (folder / "limits.yaml").write_text(
        "roles:\n  lead: claude-opus-5-5\nmax_sessions: 1\nmax_workers: 0\nmax_review_runs: 0\n"
    )
    (folder / "score").write_text("#!/bin/sh\necho 'score: 1'\n")
    (folder / "score").chmod(0o755)
    (folder / "scenario.yaml").write_text(
        f"id: demo\nentry: x\ncovers: [{', '.join(covers)}]\nbundles: [b]\n"
        "prompt: go\nallowed_tools: [Read]\nmax_turns: 3\n"
    )
    return folder


def hash_of(root, folder):
    return record.covers_hash(root, ["alpha"], folder)


def test_rename_delete_and_add_of_a_covered_file_each_change_the_hash(tmp_path):
    folder = make_repo(tmp_path)
    (tmp_path / "skills/alpha/notes.md").write_text("n")
    h0 = hash_of(tmp_path, folder)
    (tmp_path / "skills/alpha/notes.md").rename(tmp_path / "skills/alpha/renamed.md")
    h1 = hash_of(tmp_path, folder)
    (tmp_path / "skills/alpha/renamed.md").unlink()
    h2 = hash_of(tmp_path, folder)
    (tmp_path / "skills/alpha/empty.md").write_text("")
    h3 = hash_of(tmp_path, folder)
    assert len({h0, h1, h2, h3}) == 4


def test_an_empty_new_file_in_a_nested_folder_changes_the_hash(tmp_path):
    folder = make_repo(tmp_path)
    h0 = hash_of(tmp_path, folder)
    (tmp_path / "skills/alpha/refs").mkdir()
    (tmp_path / "skills/alpha/refs/x.md").write_text("")
    assert hash_of(tmp_path, folder) != h0


def test_bundles_gamma_and_pycache_edits_leave_the_hash_unchanged(tmp_path):
    folder = make_repo(tmp_path)
    h0 = hash_of(tmp_path, folder)
    (tmp_path / "bundles/b/SKILL.md").write_text("regenerated")
    (tmp_path / "skills/gamma/SKILL.md").write_text("changed")
    (tmp_path / "skills/alpha/__pycache__").mkdir()
    (tmp_path / "skills/alpha/__pycache__/x.pyc").write_text("junk")
    (folder / "baseline.json").write_text("{}")
    assert hash_of(tmp_path, folder) == h0


def test_a_scenario_edit_in_its_input_or_score_affects_it(tmp_path):
    folder = make_repo(tmp_path)
    h0 = hash_of(tmp_path, folder)
    (folder / "input" / "seed.txt").write_text("x")
    h1 = hash_of(tmp_path, folder)
    (folder / "score").write_text("#!/bin/sh\necho 'score: 2'\n")
    assert len({h0, h1, hash_of(tmp_path, folder)}) == 3


def test_a_covered_name_that_does_not_exist_is_listed_not_skipped(tmp_path):
    make_repo(tmp_path, covers=("ghost",))
    found = affected.affected(tmp_path, tmp_path / "tests" / "scenarios")
    assert [(a.id, a.reason.split(":")[0]) for a in found] == [("demo", "cannot hash")]


@pytest.mark.parametrize(
    "raw", ["", "not json", "[]", "null", '{"covers_hash": "x"}', '{"medians": 3}']
)
def test_an_unreadable_or_odd_baseline_means_affected_never_clean(tmp_path, raw):
    folder = make_repo(tmp_path)
    (folder / "baseline.json").write_text(raw)
    assert [a.id for a in affected.affected(tmp_path, tmp_path / "tests" / "scenarios")] == ["demo"]


def test_a_baseline_with_the_hash_of_other_content_is_affected(tmp_path):
    folder = make_repo(tmp_path)
    (folder / "baseline.json").write_text(
        json.dumps({"covers_hash": hash_of(tmp_path, folder), "medians": {}})
    )
    assert affected.affected(tmp_path, tmp_path / "tests" / "scenarios") == []
    (tmp_path / "skills/alpha/SKILL.md").write_text("edited")
    assert [a.id for a in affected.affected(tmp_path, tmp_path / "tests" / "scenarios")] == ["demo"]


def test_affected_writes_nothing(tmp_path):
    folder = make_repo(tmp_path)
    (folder / "baseline.json").write_text("garbage")
    snap = {p.as_posix(): p.read_bytes() for p in sorted(tmp_path.rglob("*")) if p.is_file()}
    affected.affected(tmp_path, tmp_path / "tests" / "scenarios")
    assert {
        p.as_posix(): p.read_bytes() for p in sorted(tmp_path.rglob("*")) if p.is_file()
    } == snap


# ---- (5) compare ordering ----------------------------------------------------------------------


def test_stale_beats_insufficient():
    assert judge([rec(covers_hash="OLD")], None).code == "STALE"


def test_stale_beats_no_baseline_incomparable_and_failures():
    old = [rec(covers_hash="OLD", score=0.0, cost=99.0, models={"lead": "z"})] * 3
    assert judge(old, None).code == "STALE"
    assert judge(old, BASE).code == "STALE"


def test_old_ok_runs_outside_the_latest_window_do_not_make_it_stale():
    assert judge([rec(covers_hash="OLD")] + [rec()] * 3, BASE).code == "PASS"


def test_a_single_old_run_inside_the_window_makes_it_stale():
    assert judge([rec()] * 2 + [rec(covers_hash="OLD")], BASE).code == "STALE"
    assert judge([rec(covers_hash="OLD")] + [rec()] * 2, BASE).code == "STALE"


def test_non_ok_runs_never_count_toward_the_window_or_hide_staleness():
    mixed = [
        rec(),
        rec(),
        rec(status="invalid"),
        rec(status="infra", score=None),
        rec(status="timeout"),
    ]
    assert judge(mixed, None).code == "INSUFFICIENT"
    assert judge([rec(covers_hash="OLD", status="invalid")] + [rec()] * 3, BASE).code == "PASS"


def test_insufficient_beats_incomparable_and_failures_and_no_baseline():
    two = [rec(score=0.0, cost=99.0, models={"lead": "z"})] * 2
    assert judge(two, BASE).code == "INSUFFICIENT"
    assert judge(two, None).code == "INSUFFICIENT"


def test_no_records_at_all_is_insufficient_and_never_passes():
    assert judge([], BASE).code == "INSUFFICIENT"
    assert judge([], None).code == "INSUFFICIENT"


def test_incomparable_beats_a_score_fail():
    assert judge([rec(score=0.0, cli="9.9")] * 3, BASE).code == "INCOMPARABLE"


def test_score_fail_beats_limit_and_cost_fail_and_accept():
    verdict = judge(
        [rec(score=0.5, cost=9.0, workers=9)] * 3, BASE, accept="chg:DEC-1", texts=["- DEC-1: demo"]
    )
    assert verdict.code == "FAIL score"


def test_limit_fail_beats_an_accepted_cost_rise():
    verdict = judge(
        [rec(cost=9.0, workers=9)] * 3, BASE, accept="chg:DEC-1", texts=["- DEC-1: demo"]
    )
    assert verdict.code == "FAIL limit max_workers"


@pytest.mark.parametrize(
    "tolerance,score,code",
    [
        (0.0, 1.0, "PASS"),
        (0.0, 0.999999, "FAIL score"),
        (0.1, 0.9, "PASS"),
        (0.1, 0.8999, "FAIL score"),
        (0.1, 0.7 + 0.2, "PASS"),
    ],
)
def test_score_tolerance_edges_including_float_noise(tolerance, score, code):
    policy = compare.Policy(0.15, 3, tolerance, 2)
    verdict = compare.compare("demo", [rec(score=score)] * 3, BASE, policy, "H1", LIMITS)
    assert verdict.code == code


@pytest.mark.parametrize("cost,code", [(0.92, "PASS"), (0.9201, "FAIL cost"), (0.0, "PASS")])
def test_cost_margin_edge(cost, code):
    assert judge([rec(cost=cost)] * 3, BASE).code == code


def test_a_zero_cost_baseline_with_any_spend_fails_without_crashing():
    zero = {**BASE, "medians": {"score": 1.0, "cost_usd": 0.0}}
    verdict = judge([rec(cost=0.01)] * 3, zero)
    assert verdict.code == "FAIL cost"
    assert "n/a" in verdict.line


def test_score_median_not_mean_decides():
    assert judge([rec(score=0.0), rec(), rec()], BASE).code == "PASS"
    assert judge([rec(score=0.0), rec(score=0.0), rec()], BASE).code == "FAIL score"


@pytest.mark.parametrize(
    "scenario,text,named",
    [
        ("demo", "- DEC-1: demo-2 only", False),
        ("demo", "- DEC-1: my-demo", False),
        ("demo", "- DEC-10: demo", False),
        ("demo", "- DEC-1: demo", True),
        ("demo", "- DEC-1: first line\n  continues with demo", True),
        ("demo", "- DEC-1: nothing\n\n  demo after a blank line", False),
        ("demo", "- DEC-1: nothing\n- DEC-2: demo", False),
    ],
)
def test_an_accepted_decision_must_name_exactly_this_scenario_in_its_own_item(
    scenario, text, named
):
    verdict = judge([rec(cost=2.0)] * 3, BASE, accept="chg:DEC-1", texts=[text])
    assert (verdict.code == "PASS") is named


def test_a_policy_with_a_bool_negative_or_missing_key_refuses(tmp_path):
    for body in (
        "margin: true\nruns: 3\nscore_tolerance: 0\nmax_reruns: 2\n",
        "margin: -1\nruns: 3\nscore_tolerance: 0\nmax_reruns: 2\n",
        "margin: 0.1\nruns: 3\nscore_tolerance: 0\n",
        "- a\n",
        "margin: '0.1'\nruns: 3\n",
    ):
        path = tmp_path / "policy.yaml"
        path.write_text(body)
        with pytest.raises(Refused):
            compare.load_policy(path)
