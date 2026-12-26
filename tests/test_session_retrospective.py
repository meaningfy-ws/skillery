"""The session-retrospective scripts digest transcripts and report per-epic cost (delivery-retrospective, task 1.3).

Fixtures under tests/fixtures/session-retrospective/projects/ are hand-written and synthetic (DEC-7): one
session with a Skill call and a failing `make validate`, plus one subagent (`agent-x`) with its meta file.
The scripts are loaded by path, as tests/test_rulebook.py loads its script.
"""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/session-retrospective/scripts"
PROJECTS = ROOT / "tests/fixtures/session-retrospective/projects"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


digest_mod = _load("session_digest")
report_mod = _load("epic_report")
audit_mod = _load("agent_audit")


@pytest.fixture
def digest_dir(tmp_path):
    out = tmp_path / "digest"
    assert digest_mod.digest(PROJECTS, out, 36500) == 1
    return out


def test_command_head_names_the_command():
    assert digest_mod.command_head("cd /x && FOO=1 uv run pytest -q tests") == "pytest"
    assert digest_mod.command_head("git commit -m 'x'") == "git commit"
    assert digest_mod.command_head("make validate 2>&1 | tail -5") == "make validate"


def test_epic_re_finds_live_and_archived_epics():
    text = "openspec/changes/archive/2026-10-29-reasoning/x openspec/changes/lean-delivery/tasks.md"
    assert digest_mod.EPIC_RE.findall(text) == ["reasoning", "lean-delivery"]


def test_parse_stream_counts_a_response_once_and_times_the_command():
    st, events = digest_mod.parse_stream(PROJECTS / "-home-u-work-repos-demo/sess-1.jsonl", "s")
    assert st["calls"] == 2
    assert st["first_ctx"] == 120
    bash = [e for e in events if e["kind"] == "bash"][0]
    assert (bash["name"], bash["dur_s"], bash["err"], bash["epic"]) == (
        "make validate",
        40.0,
        True,
        "demo-epic",
    )
    assert digest_mod.repo_of(st["cwd"], "") == "demo"


def test_digest_then_report_writes_the_three_outputs(digest_dir):
    sessions = [json.loads(line) for line in (digest_dir / "sessions.jsonl").open()]
    assert len(sessions) == 1
    assert sessions[0]["repo"] == "demo"
    assert sessions[0]["subagents"]["count"] == 1
    report_mod.main(digest_dir)
    for name in ("epics.tsv", "phases.tsv", "rounds.tsv", "signals.txt"):
        assert (digest_dir / name).is_file()
    row = (digest_dir / "epics.tsv").read_text().splitlines()[1].split("\t")
    assert row[:2] == ["demo", "demo-epic"]
    assert row[4] == "1"


def test_repo_of_is_the_git_root_of_the_cwd(tmp_path):
    (tmp_path / "myrepo/.git").mkdir(parents=True)
    deep = tmp_path / "myrepo/pkg/sub"
    deep.mkdir(parents=True)
    assert digest_mod.repo_of(str(deep), "fb") == "myrepo"


def test_repo_of_a_worktree_is_the_main_repository(tmp_path):
    main = tmp_path / "mainrepo"
    (main / ".git/worktrees/wt").mkdir(parents=True)
    wt = tmp_path / "elsewhere/wt"
    wt.mkdir(parents=True)
    (wt / ".git").write_text(f"gitdir: {main}/.git/worktrees/wt\n")
    assert digest_mod.repo_of(str(wt), "fb") == "mainrepo"


def test_repo_of_a_removed_worktree_uses_the_part_before_claude_worktrees(tmp_path):
    cwd = str(tmp_path / "gone/.claude/worktrees/feat")  # does not exist
    assert digest_mod.repo_of(cwd, "fb") == "gone"
    assert digest_mod.repo_of(str(tmp_path / "removed/lastdir"), "fb") == "lastdir"
    assert digest_mod.repo_of("", "fb") == "fb"


def _jsonl(records):
    return "\n".join(r if isinstance(r, str) else json.dumps(r) for r in records) + "\n"


def _write_session(root, records, name="s1", agents=None):
    """A one-session projects tree from record dicts (or raw strings); `agents` maps a name to its records."""
    folder = root / "projects/-x"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.jsonl").write_text(_jsonl(records))
    for agent, recs in (agents or {}).items():
        sub = folder / name / "subagents"
        sub.mkdir(parents=True, exist_ok=True)
        (sub / f"agent-{agent}.jsonl").write_text(_jsonl(recs))
        (sub / f"agent-{agent}.meta.json").write_text(
            json.dumps({"agentType": "implementer", "description": "d", "spawnDepth": 1})
        )
    return root / "projects"


USER = {
    "type": "user",
    "timestamp": "2026-11-01T10:00:00Z",
    "cwd": "/x/demo",
    "message": {"content": "hello"},
}
USAGE = {"input_tokens": 1, "output_tokens": 1}
ASSISTANT = {
    "type": "assistant",
    "timestamp": "2026-11-01T10:00:05Z",
    "message": {
        "id": "m1",
        "model": "m",
        "usage": USAGE,
        "content": [{"type": "text", "text": "hi"}],
    },
}
COST = {
    "type": "cost-state",
    "startTime": "s0",
    "totalCostUSD": 1.0,
    "timestamp": "2026-11-01T10:00:09Z",
}


def _run(root, tmp_path):
    return digest_mod.digest(root, tmp_path / "out", 36500)


def test_two_percent_unknown_records_warn_with_counts_and_types(tmp_path, capsys):
    filler = [{"type": "mode"}] * 95
    root = _write_session(
        tmp_path, [USER, ASSISTANT, COST, *filler, {"type": "mystery"}, "{not json"]
    )
    _run(root, tmp_path)
    err = capsys.readouterr().err
    assert "warning: unknown records 2 of 100 lines (2.0%, threshold 1%): " in err
    assert "mystery=1" in err
    assert "(unparseable)=1" in err


def test_known_records_and_skipped_blobs_do_not_warn(tmp_path, capsys):
    filler = ['{"type":"api-request","x":1}', '{"type":"attachment"}', *[{"type": "mode"}] * 50]
    root = _write_session(tmp_path, [USER, ASSISTANT, COST, *filler])
    _run(root, tmp_path)
    assert capsys.readouterr().err == ""


def test_assistant_records_with_no_usage_warn(tmp_path, capsys):
    bare = {**ASSISTANT, "message": {"id": "m1", "content": [{"type": "text", "text": "hi"}]}}
    root = _write_session(tmp_path, [USER, bare, COST])
    _run(root, tmp_path)
    assert "warning: session s1 has assistant records and no usage" in capsys.readouterr().err


def test_a_run_without_cost_state_warns(tmp_path, capsys):
    root = _write_session(tmp_path, [USER, ASSISTANT])
    assert _run(root, tmp_path) == 1  # output is still written
    assert "warning: no session has a cost-state record" in capsys.readouterr().err
    report_mod.main(tmp_path / "out")  # F6: no cost, no division by zero
    signals = (tmp_path / "out/signals.txt").read_text()
    assert "guessed share of cost: -" in signals


def _git_init(folder):
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(folder)], check=True)


def _args(root, *extra):
    return ["--root", str(root), "--days", "36500", *extra]


def test_output_inside_a_git_tree_is_refused_and_nothing_is_written(tmp_path, capsys):
    root = _write_session(tmp_path, [USER, ASSISTANT, COST])
    repo = tmp_path / "repo"
    _git_init(repo)
    with pytest.raises(SystemExit) as exc:
        digest_mod.main(_args(root, "--out", str(repo / "deep/out")))
    assert exc.value.code == 2
    assert (
        f"output folder is inside a git working tree: {repo.resolve()}; pass --out outside it"
        in capsys.readouterr().err
    )
    assert not (repo / "deep").exists()


def test_git_variables_in_the_environment_do_not_hide_a_tree(tmp_path, monkeypatch):
    root = _write_session(tmp_path, [USER, ASSISTANT, COST])
    repo = tmp_path / "repo"
    _git_init(repo)
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "nowhere"))
    with pytest.raises(SystemExit) as exc:
        digest_mod.main(_args(root, "--out", str(repo / "out")))
    assert exc.value.code == 2
    assert not (repo / "out").exists()


def test_a_folder_inside_the_git_directory_is_refused(tmp_path):
    root = _write_session(tmp_path, [USER, ASSISTANT, COST])
    repo = tmp_path / "repo"
    _git_init(repo)
    with pytest.raises(SystemExit) as exc:
        digest_mod.main(_args(root, "--out", str(repo / ".git/retro")))
    assert exc.value.code == 2
    assert not (repo / ".git/retro").exists()


def test_the_default_under_a_home_kept_in_git_is_refused(tmp_path, monkeypatch):
    root = _write_session(tmp_path / "t", [USER, ASSISTANT, COST])
    home = tmp_path / "home"
    _git_init(home)
    monkeypatch.setenv("HOME", str(home))
    with pytest.raises(SystemExit) as exc:
        digest_mod.main(_args(root))
    assert exc.value.code == 2
    assert not (home / ".cache").exists()


def test_the_default_output_is_under_the_home_cache(tmp_path, monkeypatch):
    root = _write_session(tmp_path / "t", [USER, ASSISTANT, COST])
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    digest_mod.main(_args(root))
    assert (
        tmp_path
        / "home/.cache/session-retrospective"
        / time.strftime("%Y-%m-%d")
        / "sessions.jsonl"
    ).is_file()


def test_an_output_folder_outside_any_tree_is_written(tmp_path):
    root = _write_session(tmp_path / "t", [USER, ASSISTANT, COST])
    digest_mod.main(_args(root, "--out", str(tmp_path / "free/out")))
    assert (tmp_path / "free/out/sessions.jsonl").is_file()


def test_the_output_folder_is_readable_by_its_owner_only(tmp_path):
    root = _write_session(tmp_path / "t", [USER, ASSISTANT, COST])
    out = tmp_path / "out"
    out.mkdir(mode=0o755)
    digest_mod.digest(root, out, 36500)
    assert out.stat().st_mode & 0o777 == 0o700


def test_a_symlinked_output_file_is_replaced_not_followed(tmp_path):
    root = _write_session(tmp_path / "t", [USER, ASSISTANT, COST])
    out, target = tmp_path / "out", tmp_path / "elsewhere.txt"
    out.mkdir()
    target.write_text("keep")
    for name in ("sessions.jsonl", "phases.tsv"):
        (out / name).symlink_to(target)
    digest_mod.digest(root, out, 36500)
    report_mod.main(out)
    assert target.read_text() == "keep"
    assert not (out / "sessions.jsonl").is_symlink()
    assert not (out / "phases.tsv").is_symlink()


def test_the_report_refuses_a_digest_folder_inside_a_git_tree(tmp_path, capsys):
    root = _write_session(tmp_path / "t", [USER, ASSISTANT, COST])
    repo = tmp_path / "repo"
    _git_init(repo)
    digest_mod.digest(root, tmp_path / "out", 36500)
    shutil.move(str(tmp_path / "out"), str(repo / "out"))
    with pytest.raises(SystemExit) as exc:
        report_mod.main(repo / "out")
    assert exc.value.code == 2
    assert "inside a git working tree" in capsys.readouterr().err
    assert not (repo / "out/epics.tsv").exists()


# --- task 2.4: marks, result lines, rounds -------------------------------------------------------

MARK_LINES = json.loads((ROOT / "tests/fixtures/session-retrospective/mark-lines.json").read_text())
COST10 = {**COST, "totalCostUSD": 10.0}
MARK_X2 = "mark: change=x phase=deliver stage=2"
WORKER_LINE = "result: stage=2 role=reviewer lens=L1+L2 findings=3 accepted=-"
LEAD_LINE = "result: stage=2 role=reviewer lens=L1+L2 findings=3 accepted=1"


def _t(n):
    return f"2026-11-01T10:{n // 60:02d}:{n % 60:02d}Z"


def _a(n, *blocks):
    """An assistant record at second n holding the given content blocks."""
    return {
        "type": "assistant",
        "timestamp": _t(n),
        "message": {"id": f"m{n}", "model": "m", "usage": USAGE, "content": list(blocks)},
    }


def _text(s):
    return {"type": "text", "text": s}


def _tool(i, name, **inp):
    return {"type": "tool_use", "id": i, "name": name, "input": inp}


def _done(n, i):
    return {
        "type": "user",
        "timestamp": _t(n),
        "message": {"content": [{"type": "tool_result", "tool_use_id": i}]},
    }


def _brief(n):
    return {"type": "user", "timestamp": _t(n), "message": {"content": "brief"}}


def _review(tmp_path, records, agents=None):
    """Digest then report a synthetic session; returns (phases rows, rounds rows, signals text, events)."""
    root = _write_session(tmp_path, [USER, *records, COST10], agents=agents)
    out = tmp_path / "out"
    digest_mod.digest(root, out, 36500)
    report_mod.main(out)

    def table(name):
        return [ln.split("\t") for ln in (out / name).read_text().splitlines()[1:]]

    events = [json.loads(ln) for ln in (out / "events.jsonl").open()]
    return table("phases.tsv"), table("rounds.tsv"), (out / "signals.txt").read_text(), events


@pytest.mark.parametrize("case", MARK_LINES, ids=[c["line"] or "(empty)" for c in MARK_LINES])
def test_the_shared_mark_lines_fixture(case):
    assert bool(digest_mod.MARK_RE.match(case["line"])) is case["mark"]


def test_a_session_with_marks_has_no_guessed_row(tmp_path):
    phases, _, signals, events = _review(
        tmp_path, [_a(1, _text(MARK_X2)), _a(3, _text("work")), _a(5, _text("more"))]
    )
    assert [e["name"] for e in events if e["kind"] == "mark"] == ["x"]
    assert [(p[1], p[2], p[3]) for p in phases] == [("x", "deliver", "2")]
    assert "guessed share of cost: 0%" in signals


def test_a_late_mark_leaves_the_earlier_events_guessed(tmp_path):
    phases, _, signals, _ = _review(
        tmp_path, [_a(1, _text("early")), _a(3, _text(MARK_X2)), _a(5, _text("late"))]
    )
    by_phase = {p[2]: p[3] for p in phases}
    assert by_phase == {"guessed:unmarked": "-", "deliver": "2"}
    assert "guessed share of cost: 33%" in signals


def test_a_malformed_mark_is_counted_and_ignored(tmp_path):
    phases, _, signals, events = _review(
        tmp_path, [_a(1, _text("mark: change=x phase=ship stage=2"))]
    )
    assert [e["kind"] for e in events if e["kind"].startswith("mark")] == ["mark-bad"]
    assert [p[2] for p in phases] == ["guessed:unmarked"]
    assert "malformed mark lines: 1" in signals


def test_a_mark_inside_a_fence_is_ignored(tmp_path):
    phases, _, _, events = _review(tmp_path, [_a(1, _text(f"Example:\n```\n{MARK_X2}\n```\ndone"))])
    assert not [e for e in events if e["kind"].startswith("mark")]
    assert [p[2] for p in phases] == ["guessed:unmarked"]


def test_a_tilde_fence_hides_a_mark_and_a_backtick_line_inside_it_does_not_close_it(tmp_path):
    text = f"~~~\n{MARK_X2}\n~~~\nthen\n~~~\n```\n{MARK_X2}\n```\n~~~"
    _, _, _, events = _review(tmp_path, [_a(1, _text(text))])
    assert not [e for e in events if e["kind"].startswith("mark")]


def test_a_subagent_keeps_the_epic_phase_and_stage_of_its_spawn(tmp_path):
    lead = [
        _a(1, _text(MARK_X2)),
        _a(5, _text("mark: change=y phase=deliver stage=3")),
        _a(9, _text("end")),
    ]
    sub = [_brief(2), _a(3, _text("a")), _a(7, _text("b"))]
    phases, _, _, _ = _review(tmp_path, lead, agents={"w": sub})
    assert ("x", "deliver/build", "2") in {(p[1], p[2], p[3]) for p in phases}
    assert not [p for p in phases if p[1] == "y" and p[2] == "deliver/build"]


def test_an_archive_skill_after_a_deliver_mark_is_guessed_from_there(tmp_path):
    after = {
        "type": "user",
        "timestamp": _t(5),
        "message": {"content": "see openspec/changes/next-one/tasks.md"},
    }
    lead = [
        _a(1, _text("mark: change=x phase=deliver stage=3")),
        _a(3, _tool("k", "Skill", skill="spec-stewardship")),
        _done(4, "k"),
        after,
        _a(6, _text("archiving")),
    ]
    phases, _, _, _ = _review(tmp_path, lead)
    # F3: after the span ends the epic falls back to the path guess, not the archived change
    assert {(p[1], p[2], p[3]) for p in phases} == {
        ("x", "deliver", "3"),
        ("next-one", "guessed:archive", "-"),
    }


def test_a_commit_skill_keeps_the_mark_and_a_release_skill_ends_it(tmp_path):
    lead = [
        _a(1, _text("mark: change=x phase=deliver stage=3")),
        _a(3, _tool("k", "Skill", skill="meaningfy-core:meaningfy-git-workflow")),
        _done(4, "k"),
        _a(6, _text("committed")),
        _a(8, _tool("r", "Skill", skill="meaningfy-building:meaningfy-release")),
        _done(9, "r"),
        _a(11, _text("released")),
    ]
    phases, _, _, _ = _review(tmp_path, lead)
    assert {(p[2], p[3]) for p in phases} == {("deliver", "3"), ("guessed:release", "-")}
    lead = lead[:4]
    phases, _, _, _ = _review(tmp_path / "b", lead)
    assert {(p[2], p[3]) for p in phases} == {("deliver", "3")}


def test_a_session_with_no_mark_files_its_events_as_guessed(digest_dir):
    report_mod.main(digest_dir)  # the demo fixture has a Skill call and no mark
    signals = (digest_dir / "signals.txt").read_text()
    assert "guessed share of cost: 100%" in signals
    assert "guessed:deliver" in signals


def test_worker_line_and_lead_line_in_a_body_file_make_one_round(tmp_path):
    lead = [
        _a(1, _text(MARK_X2)),
        _a(5, _tool("w", "Write", file_path="/b.md", content=f"body\n{LEAD_LINE}\n")),
        _done(6, "w"),
    ]
    sub = [_brief(2), _a(3, _text(f"findings:\n{WORKER_LINE}"))]
    _, rounds, signals, _ = _review(tmp_path, lead, agents={"r": sub})
    assert rounds == [["demo", "x", "s1", "2", "reviewer", "L1+L2", "1", "3", "1", "-"]]
    assert "reviewer" in signals


def test_a_lead_quoting_an_unaccepted_line_adds_no_round(tmp_path):
    lead = [_a(1, _text(MARK_X2)), _a(5, _text(f"The worker wrote:\n{WORKER_LINE}"))]
    _, rounds, _, _ = _review(tmp_path, lead, agents={"r": [_brief(2), _a(3, _text(WORKER_LINE))]})
    assert [(r[6], r[8]) for r in rounds] == [("1", "-")]


def test_a_re_review_is_a_second_round(tmp_path):
    lead = [
        _a(1, _text(MARK_X2)),
        _a(5, _text(LEAD_LINE)),
        _a(9, _text(LEAD_LINE.replace("accepted=1", "accepted=0"))),
    ]
    sub = [_brief(2), _a(3, _text(WORKER_LINE)), _a(7, _text(WORKER_LINE))]
    _, rounds, _, _ = _review(tmp_path, lead, agents={"r": sub})
    assert [(r[6], r[8]) for r in rounds] == [("1", "1"), ("2", "0")]


def test_a_lead_line_with_no_worker_line_is_one_round_and_a_repeat_adds_none(tmp_path):
    body = f"gh pr create --title t --body \"$(cat <<'EOF'\nsummary\n- {LEAD_LINE}\nEOF\n)\""
    lead = [
        _a(1, _text(MARK_X2)),
        _a(3, _tool("p", "Bash", command=body)),
        _done(4, "p"),
        _a(5, _tool("q", "Bash", command=body.replace("create", "edit"))),
        _done(6, "q"),
    ]
    _, rounds, _, _ = _review(tmp_path, lead)
    assert [(r[4], r[6], r[8]) for r in rounds] == [("reviewer", "1", "1")]


def test_an_edited_pr_body_repeating_an_earlier_round_does_not_fill_a_later_one(tmp_path):
    w3, w1 = WORKER_LINE, WORKER_LINE.replace("findings=3", "findings=1")
    l3, l1 = LEAD_LINE, LEAD_LINE.replace("findings=3 accepted=1", "findings=1 accepted=0")
    body = f"gh pr edit 7 --body \"$(cat <<'EOF'\n- {l3}\n- {l1}\nEOF\n)\""
    lead = [
        _a(1, _text(MARK_X2)),
        _a(5, _text(l3)),
        _a(9, _tool("p", "Bash", command=body)),
        _done(10, "p"),
    ]
    sub = [_brief(2), _a(3, _text(w3)), _a(7, _text(w1))]
    _, rounds, _, _ = _review(tmp_path, lead, agents={"r": sub})
    assert [(r[6], r[7], r[8]) for r in rounds] == [("1", "3", "1"), ("2", "1", "0")]


def test_a_quoted_lead_line_in_a_pr_body_keeps_its_count(tmp_path):
    body = f'gh pr create --title t --body "summary\n{LEAD_LINE}"'
    lead = [_a(1, _text(MARK_X2)), _a(3, _tool("p", "Bash", command=body)), _done(4, "p")]
    _, rounds, _, _ = _review(tmp_path, lead)
    assert [(r[6], r[8]) for r in rounds] == [("1", "1")]


# --- stage-1 review fixes: malformed records ------------------------------------------------------


@pytest.mark.parametrize(
    "bad",
    [
        {**ASSISTANT, "message": "x"},
        {**USER, "message": {"content": 5}},
        {
            **ASSISTANT,
            "message": {
                "id": "m9",
                "usage": USAGE,
                "content": ["str", {"type": "text", "text": "ok"}],
            },
        },
        {**ASSISTANT, "timestamp": None},
        {**ASSISTANT, "message": {"id": "m9", "usage": "x", "content": []}},
    ],
    ids=["message", "content", "block", "no-timestamp", "usage"],
)
def test_a_wrong_shape_record_is_counted_malformed_and_skipped(tmp_path, bad):
    path = tmp_path / "s.jsonl"
    path.write_text(_jsonl([USER, bad, ASSISTANT]))
    st, _ = digest_mod.parse_stream(path, "s")
    assert (
        st["unknown"]["(malformed)"] == 1
    )  # a bad block drops the block only, the other kinds the whole record


def test_a_corrupt_agent_meta_is_counted_malformed(tmp_path, capsys):
    root = _write_session(
        tmp_path, [USER, ASSISTANT, COST], agents={"a": [_brief(2), _a(3, _text("x"))]}
    )
    (tmp_path / "projects/-x/s1/subagents/agent-a.meta.json").write_text("{not json")
    assert _run(root, tmp_path) == 1
    assert "(malformed)=1" in capsys.readouterr().err


def test_a_fenced_result_line_is_ignored(tmp_path):
    lead = [_a(1, _text(MARK_X2)), _a(3, _text(f"```\n{LEAD_LINE}\n```"))]
    _, rounds, _, _ = _review(tmp_path, lead)
    assert rounds == []


@pytest.mark.parametrize("missing", ["sessions.jsonl", "agents.jsonl", "events.jsonl"])
def test_report_exits_2_naming_the_missing_file(digest_dir, tmp_path, capsys, missing):
    (digest_dir / missing).unlink()
    with pytest.raises(SystemExit) as exc:
        report_mod.main(digest_dir)
    assert exc.value.code == 2
    assert missing in capsys.readouterr().err


# agent_audit listing (agent-runtime task 2.2): synthetic listing records, built in tmp_path (DEC-7).
LISTING = "\n".join(
    [
        "TRIGGER: header line, not a skill",
        "- plain-one",
        "- ns:plain-two",
        "- mine:with-desc: Does a thing: with a colon",
        "- other:also-desc: Another",
        "- bare",
    ]
)


def _listing_rec(content, ts="2026-12-01T10:00:00Z", initial=True):
    return {
        "type": "attachment",
        "timestamp": ts,
        "attachment": {"type": "skill_listing", "content": content, "isInitial": initial},
    }


@dataclass(frozen=True)
class _Place:
    sub: bool = False
    project: str = "-p"


def _session(root, sid, records, mtime, **place):
    given = _Place(**place)
    path = (
        root / given.project / (f"{sid}/subagents/agent-x.jsonl" if given.sub else f"{sid}.jsonl")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in records) + "not json\n")
    os.utime(path, (mtime, mtime))
    return path


ASSISTANT_REC = {
    "type": "assistant",
    "timestamp": "2026-12-01T10:00:01Z",
    "message": {"model": "m-1", "content": []},
}


def test_parse_listing_splits_described_and_name_only():
    described, name_only = audit_mod.parse_listing(LISTING)
    assert described == ["mine:with-desc", "other:also-desc"]
    assert name_only == ["plain-one", "ns:plain-two", "bare"]


def test_newest_main_session_ignores_subagent_transcripts(tmp_path):
    _session(tmp_path, "old", [_listing_rec("- a: x")], 1000)
    _session(tmp_path, "new", [_listing_rec(LISTING), ASSISTANT_REC], 2000)
    _session(tmp_path, "new", [_listing_rec("- z: z")], 3000, sub=True)
    assert audit_mod.newest_main_session(tmp_path).name == "new.jsonl"


def test_listing_reports_the_counts_and_marks_our_skills(tmp_path, capsys):
    _session(tmp_path, "s1", [_listing_rec(LISTING), ASSISTANT_REC], 2000)
    bundles = tmp_path / "bundles.yaml"
    bundles.write_text("bundles:\n  - name: ns\n    skills: []\n  - name: mine\n")
    assert audit_mod.main(["listing", "--root", str(tmp_path), "--bundles", str(bundles)]) == 0
    out = capsys.readouterr().out
    assert "session: s1" in out
    assert "model: m-1" in out
    assert "date: 2026-12-01" in out
    assert "with description: 2" in out
    assert "name only: 3" in out
    assert "total: 5" in out
    assert f"characters: {len(LISTING)}" in out
    assert "  ns:plain-two (ours)" in out
    assert "  plain-one\n" in out
    assert "Does a thing" not in out


def test_listing_exits_1_without_a_transcript_or_a_listing(tmp_path, capsys):
    assert audit_mod.main(["listing", "--root", str(tmp_path)]) == 1
    _session(tmp_path, "s1", [ASSISTANT_REC], 2000)
    assert audit_mod.main(["listing", "--root", str(tmp_path)]) == 1
    assert "no skill listing" in capsys.readouterr().err


# agent_audit agents (agent-runtime task 4.4): a made tree of one main session and its subagents (DEC-7).
INV = {
    "bundles": ["meaningfy-building"],
    "roles": {
        "builder": {"model": "sonnet", "agents": ["implementer"], "played_by": []},
        "fixer": {"model": "sonnet", "agents": [], "played_by": ["implementer"]},
        "checker": {"model": "sonnet", "agents": ["checker"], "played_by": []},
        "attack": {"model": "opus", "agents": [], "played_by": ["general-purpose"]},
        "general": {"model": None, "agents": ["general-purpose"], "played_by": []},
        "explorer": {"model": "haiku", "agents": ["Explore"], "played_by": []},
    },
}
OPUS, SONNET, HAIKU = "claude-opus-4-7", "claude-sonnet-4-6", "claude-haiku-4-5"
SECRET = "SECRET-PROMPT-TEXT"


def _call(name, **inp):
    return {"type": "tool_use", "id": "t", "name": name, "input": inp}


def _warn(rule):
    return {
        "type": "hook_additional_context",
        "hookEvent": "PreToolUse",
        "content": [f"x {SECRET} [role-rule: {rule}]"],
    }


def _start(text):
    return {"type": "hook_additional_context", "hookEvent": "SubagentStart", "content": [text]}


@dataclass(frozen=True)
class _Transcript:
    brief: str
    calls: tuple = ()
    hooks: tuple = ()
    meta_model: str = "inherit"
    project: str = "-p"


def _sub(root, sid, aid, atype, model, **transcript):
    given = _Transcript(**transcript)
    d = root / given.project / sid / "subagents"
    d.mkdir(parents=True, exist_ok=True)
    recs = [{"type": "user", "message": {"role": "user", "content": given.brief}}]
    recs += [{"type": "attachment", "attachment": h} for h in given.hooks]
    recs.append({"type": "assistant", "message": {"model": model, "content": list(given.calls)}})
    (d / f"agent-{aid}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    (d / f"agent-{aid}.meta.json").write_text(
        json.dumps({"agentType": atype, "model": given.meta_model, "description": aid})
    )


@pytest.fixture
def tree(tmp_path):
    root = tmp_path / "projects"
    main = [{"type": "weird", "x": 1}, {"type": "attachment", "attachment": _warn("spawn-model")}]
    _session(root, "s1", main, time.time())

    def bash(c, **k):
        return _call("Bash", command=c, **k)

    _sub(
        root,
        "s1",
        "a1",
        "meaningfy-building:implementer",
        SONNET,
        brief=f"Goal {SECRET}",
        hooks=[_start("Rules (rules-first): coding")],
        calls=[
            bash("sed -i s/a/b/ f"),
            bash("ls 2>&1"),
            bash("echo x > /dev/null"),
            bash("echo x > out.txt"),
            bash("make", dangerouslyDisableSandbox=True),
            _call("Edit", file_path="f"),
            _call("Write", file_path="g"),
            _call("mcp__serena__replace_symbol_body"),
            _call("mcp__serena__find_symbol"),
        ],
    )
    _sub(root, "s1", "a2", "meaningfy-building:implementer", SONNET, brief="Goal\n## Rules\n- one")
    _sub(
        root,
        "s1",
        "a3",
        "meaningfy-building:implementer",
        SONNET,
        brief="Goal",
        hooks=[_warn("sandbox-bypass")],
        calls=[bash("ls | tee log.txt"), bash("echo hi >> /dev/null")],
    )
    _sub(root, "s1", "c1", "meaningfy-building:checker", OPUS, brief="check")
    _sub(root, "s1", "g1", "general-purpose", OPUS, brief="role: attack\nGo", meta_model=OPUS)
    _sub(root, "s1", "g2", "general-purpose", OPUS, brief="Go")
    _sub(root, "s1", "g3", "general-purpose", SONNET, brief="Go")
    _sub(root, "s1", "e1", "Explore", HAIKU, brief="look")
    _sub(root, "s1", "o1", "other:code-reviewer", SONNET, brief="review")
    inv = tmp_path / "inv.json"
    inv.write_text(json.dumps(INV))
    return root, inv


def _agents(root, inv=None, *extra):
    out, err = io.StringIO(), io.StringIO()
    argv = ["agents", "--root", str(root), "--json", *extra] + (
        ["--inventory", str(inv)] if inv else []
    )
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = audit_mod.main(argv)
    return code, out.getvalue(), err.getvalue()


def test_agents_counts_every_column_per_agent_type(tree):
    code, out, err = _agents(*tree)
    data = json.loads(out)
    assert code == 0
    imp = data["rows"]["implementer"]
    assert imp["runs"] == 3
    assert imp["models"] == {SONNET: 3}
    assert imp["writes"] == {"bash": 3, "edit_write": 2, "serena": 1}
    assert imp["bypasses"] == 1
    assert imp["rules"] == {"start": 1, "brief": 1, "none": 1}
    assert imp["warnings"] == {"sandbox-bypass": 1}
    assert data["rows"]["lead"]["warnings"] == {"spawn-model": 1}
    assert data["rows"]["general-purpose"]["runs"] == 3
    assert data["rows"]["general-purpose"]["models"] == {OPUS: 2, SONNET: 1}
    assert data["rows"]["other:code-reviewer"]["runs"] == 1
    assert data["total"]["runs"] == 9
    assert data["total"]["rules"] == {
        "start": 1,
        "brief": 1,
        "none": 7,
    }
    assert "weird=1" in err


def test_agents_names_each_opus_run_outside_its_role(tree):
    root, inv = tree
    data = json.loads(_agents(root, inv)[1])
    assert data["rows"]["checker"]["opus_outside"] == 1
    assert data["rows"]["general-purpose"]["opus_outside"] == 1
    assert data["rows"]["implementer"]["opus_outside"] == 0
    assert {(r["agent"], r["id"]) for r in data["opus_outside"]} == {
        ("checker", "c1"),
        ("general-purpose", "g2"),
    }
    assert data["total"]["opus_outside"] == 2


def test_agents_without_an_inventory_prints_n_a_and_the_reason(tree, capsys):
    root, inv = tree
    data = json.loads(_agents(root)[1])
    assert data["rows"]["meaningfy-building:checker"]["opus_outside"] == "n/a"
    assert "no --inventory" in data["opus_note"]
    assert (
        audit_mod.main(["agents", "--root", str(root), "--inventory", str(root / "missing.json")])
        == 0
    )
    out = capsys.readouterr().out
    assert "n/a" in out
    assert "missing.json" in out


def test_agents_text_output_has_the_last_line_and_no_prompt_text(tree, capsys):
    root, inv = tree
    assert audit_mod.main(["agents", "--root", str(root), "--inventory", str(inv)]) == 0
    out = capsys.readouterr()
    assert out.out.rstrip().splitlines()[-1] == "warnings 2 of 9 spawns (22.2 %)"
    assert "implementer" in out.out
    assert SECRET not in out.out + out.err
    assert "sed -i" not in out.out
    assert "out.txt" not in out.out


def test_agents_last_line_for_one_warning_in_forty_spawns(tmp_path):
    root = tmp_path / "projects"
    _session(root, "s1", [], time.time())
    for i in range(40):
        _sub(
            root,
            "s1",
            f"x{i}",
            "Explore",
            HAIKU,
            brief="look",
            hooks=[_warn("spawn-model")] if i == 0 else [],
        )
    data = json.loads(_agents(root)[1])
    assert data["line"] == "warnings 1 of 40 spawns (2.5 %)"


def test_agents_last_line_counts_only_the_two_rules_the_switch_is_measured_on(tmp_path):
    root = tmp_path / "projects"
    _session(root, "s1", [], time.time())
    hooks = [_warn("inventory")] * 5 + [_warn("kill-by-pattern"), _warn("spawn-model")]
    _sub(root, "s1", "x1", "meaningfy-building:implementer", SONNET, brief="Goal", hooks=hooks)
    data = json.loads(_agents(root)[1])
    assert data["line"].startswith("warnings 1 of 1 spawns")
    assert data["warnings"] == 1
    assert data["total"]["warnings"] == {"inventory": 5, "kill-by-pattern": 1, "spawn-model": 1}


def test_agents_selects_by_days_or_session_and_exits_1_with_no_match(tree, tmp_path):
    root, inv = tree
    assert _agents(tmp_path / "empty")[0] == 1
    assert _agents(root, None, "--session", "nope")[0] == 1
    assert json.loads(_agents(root, None, "--session", "s1")[1])["total"]["runs"] == 9
    old = time.time() - 40 * 86400
    for p in (root / "-p").rglob("*"):
        if p.is_file():
            os.utime(p, (old, old))
    assert _agents(root)[0] == 1
    assert _agents(root, None, "--days", "60")[0] == 0


# --- review-restructure task 1.2: the review-cost record -----------------------------------------

MARK_RISK = MARK_X2 + " risk=recorded"


def _rv(lens, acc, extra="", stage=2):
    return f"result: stage={stage} role=reviewer lens={lens} findings=2 accepted={acc}{extra}"


def _late(source, lens, stage=2, acc=1):
    return f"result: stage={stage} role=late source={source} lens={lens} findings=1 accepted={acc}"


def _evidence(tmp_path, folder, text, name="review-cost.md"):
    path = tmp_path / "changes" / folder / "evidence" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def _cost(tmp_path, records, agents=None, evidence=()):
    """Digest, then report with evidence files; returns (review-cost rows as dicts, signals text, digest folder)."""
    root = _write_session(tmp_path, [USER, *records, COST10], agents=agents)
    out = tmp_path / "out"
    digest_mod.digest(root, out, 36500)
    report_mod.main(out, [str(p) for p in evidence])
    lines = (out / "review-cost.tsv").read_text().splitlines()
    return (
        [dict(zip(lines[0].split("\t"), ln.split("\t"), strict=False)) for ln in lines[1:]],
        (out / "signals.txt").read_text(),
        out,
    )


def _lens_run(lens_lines):
    """A lead and one reviewer agent: worker lines, then lead lines; (lead records, agents)."""
    worker = [_brief(2)] + [_a(3 + i, _text(w)) for i, (w, _) in enumerate(lens_lines)]
    lead = [_a(1, _text(MARK_X2))] + [_a(10 + i, _text(ln)) for i, (_, ln) in enumerate(lens_lines)]
    return lead, {"r": worker}


def test_result_re_reads_the_late_role():
    assert digest_mod.RESULT_RE.match(_late("ci", "design"))
    assert not digest_mod.RESULT_RE.match(_late("ci", "design").replace("role=late", "role=other"))


def test_a_grouped_run_with_a_line_per_lens_shares_its_tokens_and_cost(tmp_path):
    lead, agents = _lens_run(
        [(_rv("correctness", "-"), _rv("correctness", 2)), (_rv("design", "-"), _rv("design", 1))]
    )
    rows, _, _ = _cost(tmp_path, lead, agents)
    by = {r["lens"]: r for r in rows}
    assert set(by) == {"correctness", "design"}
    assert [(by[ln]["units"], by[ln]["cost"], by[ln]["runs"]) for ln in by] == [
        ("6", "2.00", "1")
    ] * 2
    assert (by["correctness"]["accepted"], by["design"]["accepted"]) == ("2", "1")
    assert by["correctness"]["epic"] == "x"
    assert by["correctness"]["stage"] == "2"
    assert by["correctness"]["role"] == "reviewer"


def test_an_old_grouped_line_is_reported_in_the_new_ids(tmp_path):
    lead, agents = _lens_run([(WORKER_LINE, LEAD_LINE)])
    rows, _, out = _cost(tmp_path, lead, agents)
    by = {r["lens"]: r for r in rows}
    assert set(by) == {"security", "correctness"}
    assert [(by[ln]["units"], by[ln]["cost"]) for ln in by] == [("3", "1.67")] * 2
    # counts are not doubled
    assert sum(int(r["findings"]) for r in rows) == 3
    assert sum(int(r["accepted"]) for r in rows) == 1
    assert "L1+L2" in (out / "rounds.tsv").read_text()  # rounds.tsv keeps the raw line


def test_the_three_old_design_lenses_are_one_row(tmp_path):
    w, ln = (WORKER_LINE.replace("L1+L2", "L3+L4+L5"), LEAD_LINE.replace("L1+L2", "L3+L4+L5"))
    rows, _, _ = _cost(tmp_path, *_lens_run([(w, ln)]))
    assert [(r["lens"], r["runs"], r["units"]) for r in rows] == [("design", "1", "6")]


@pytest.mark.parametrize(
    "extra, critical, warnings", [("", "2", 0), (" critical=1", "1", 0), (" critical=3", "2", 1)]
)
def test_critical_defaults_to_accepted_and_is_capped_at_it(tmp_path, extra, critical, warnings):
    rows, signals, _ = _cost(tmp_path, *_lens_run([(_rv("design", "-"), _rv("design", 2, extra))]))
    assert [(r["accepted"], r["critical"]) for r in rows] == [("2", critical)]
    assert f"warnings: {warnings}" in signals


def test_the_risk_flag_follows_the_mark_in_force_for_the_round(tmp_path):
    lead = [
        _a(1, _text(MARK_RISK)),
        _a(3, _text(_rv("design", 1))),
        _a(5, _text(MARK_X2)),
        _a(7, _text(_rv("design", 1, stage=3))),
    ]
    rows, _, _ = _cost(tmp_path, lead)
    assert {(r["stage"], r["risk"]) for r in rows} == {("2", "risk"), ("3", "-")}


def test_a_subagent_round_takes_the_risk_of_its_spawn_mark(tmp_path):
    lead = [_a(1, _text(MARK_RISK)), _a(5, _text(MARK_X2)), _a(10, _text(_rv("design", 1)))]
    rows, _, _ = _cost(tmp_path, lead, {"r": [_brief(2), _a(3, _text(_rv("design", "-")))]})
    assert [(r["risk"], r["units"]) for r in rows] == [("risk", "6")]


def test_a_transcript_round_without_an_agent_keeps_its_row_and_warns(tmp_path):
    rows, signals, _ = _cost(tmp_path, [_a(1, _text(MARK_X2)), _a(3, _text(_rv("design", 1)))])
    assert [(r["units"], r["cost"], r["runs"]) for r in rows] == [("-", "-", "1")]
    assert "warnings: 1" in signals


def test_two_late_lines_with_equal_counts_and_different_sources_are_two_rounds(tmp_path):
    lead = [
        _a(1, _text(MARK_X2)),
        _a(3, _text(_late("checker", "design"))),
        _a(5, _text(_late("ci", "design"))),
    ]
    rows, signals, out = _cost(tmp_path, lead)
    assert [(r["role"], r["lens"], r["runs"], r["units"], r["critical"]) for r in rows] == [
        ("late", "design", "2", "-", "2")
    ]
    assert len((out / "rounds.tsv").read_text().splitlines()) == 3
    assert "warnings: 0" in signals  # a late line has no agent and needs none


def test_a_late_line_never_fills_a_worker_round(tmp_path):
    lead, agents = _lens_run([(_rv("design", "-"), _rv("design", 1))])
    lead.append(_a(20, _text(_late("ci", "design"))))
    rows, _, _ = _cost(tmp_path, lead, agents)
    assert {(r["role"], r["runs"], r["accepted"]) for r in rows} == {
        ("reviewer", "1", "1"),
        ("late", "1", "1"),
    }


def test_recall_per_lens_and_a_recall_miss_for_a_covered_lens(tmp_path):
    lead, agents = _lens_run(
        [(_rv("correctness", "-"), _rv("correctness", 3)), (_rv("design", "-"), _rv("design", 0))]
    )
    lead += [_a(20, _text(_late("ci", "correctness"))), _a(22, _text(_late("checker", "security")))]
    _, signals, _ = _cost(tmp_path, lead, agents)
    assert "RECALL MISS: x stage=2 lens=correctness source=ci" in signals
    assert "MISS: x stage=2 lens=security" not in signals
    assert "recall epic=x lens=correctness 0.75 (3/4)" in signals
    assert "recall epic=x lens=security 0.00 (0/1)" in signals
    assert "recall epic=x lens=design -" in signals
    assert "SKIP MISS" not in signals


def test_a_late_critical_in_a_stage_with_no_review_is_a_skip_miss(tmp_path):
    lead, agents = _lens_run([(_rv("correctness", "-"), _rv("correctness", 1))])
    lead.append(_a(20, _text(_late("checker", "correctness", stage=3))))
    _, signals, _ = _cost(tmp_path, lead, agents)
    assert "SKIP MISS: x stage=3 lens=correctness source=checker" in signals
    assert "RECALL MISS" not in signals


def test_a_round_whose_lead_count_is_in_no_transcript_warns(tmp_path):
    lead, agents = _lens_run(
        [(_rv("correctness", "-"), "no line"), (_rv("design", "-"), _rv("design", 0))]
    )
    twin = _evidence(
        tmp_path, "x", f"{_rv('correctness', 2)}\n"
    )  # dropped as a twin, so its count is not used
    rows, signals, _ = _cost(tmp_path, lead, agents, [twin])
    assert {(r["lens"], r["accepted"]) for r in rows} == {("correctness", "0"), ("design", "0")}
    assert "NO COUNT: x stage=2 role=reviewer lens=correctness" in signals
    assert signals.count("NO COUNT:") == 1  # a lead's 0 is a count
    assert "warnings: 1" in signals


def test_a_run_with_units_and_no_recorded_cost_warns(tmp_path):
    lead, agents = _lens_run([(_rv("design", "-"), _rv("design", 1))])
    root = _write_session(tmp_path, [USER, *lead], agents=agents)  # no cost-state record
    out = tmp_path / "out"
    digest_mod.digest(root, out, 36500)
    report_mod.main(out)
    signals = (out / "signals.txt").read_text()
    assert "NO COST: x stage=2 role=reviewer lens=design" in signals
    assert "warnings: 1" in signals


def test_evidence_lines_count_without_a_twin_and_drop_with_one(tmp_path):
    lead, agents = _lens_run([(_rv("correctness", "-"), _rv("correctness", 1))])
    twin = _evidence(
        tmp_path,
        "x",
        f"{_rv('correctness', 1)}\n```\n{_late('ci', 'design')}\n```\n{_late('ci', 'correctness')}\n",
    )
    arch = _evidence(
        tmp_path,
        "archive/2026-12-20-review-restructure",
        f"- {_late('after-merge', 'design', acc=2)}\n",
        "acceptance.md",
    )
    rows, signals, out = _cost(tmp_path, lead, agents, [twin, arch])

    def key(r):
        return (r["epic"], r["role"], r["lens"], r["runs"], r["critical"])

    assert sorted(map(key, rows)) == [
        ("review-restructure", "late", "design", "1", "2"),
        ("x", "late", "correctness", "1", "1"),
        ("x", "reviewer", "correctness", "1", "1"),
    ]
    assert "warnings: 0" in signals
    before = (out / "review-cost.tsv").read_text()
    report_mod.main(out, [str(twin), str(arch)])  # a second run counts nothing twice
    assert (out / "review-cost.tsv").read_text() == before


def test_an_evidence_line_with_an_old_id_is_filed_under_the_new_one(tmp_path):
    ev = _evidence(tmp_path, "x", f"{_rv('L3+L4', 1)}\n")
    rows, _, _ = _cost(tmp_path, [_a(1, _text(MARK_X2))], evidence=[ev])
    assert [(r["lens"], r["units"]) for r in rows] == [("design", "-")]


def test_a_missing_evidence_file_exits_2_and_writes_nothing(tmp_path, capsys):
    root = _write_session(tmp_path, [USER, _a(1, _text(MARK_X2)), COST10])
    out = tmp_path / "out"
    digest_mod.digest(root, out, 36500)
    with pytest.raises(SystemExit) as exc:
        report_mod.main(out, [str(tmp_path / "nope.md")])
    assert exc.value.code == 2
    assert "nope.md" in capsys.readouterr().err
    assert not (out / "review-cost.tsv").exists()
    assert not (out / "signals.txt").exists()


def test_the_command_line_takes_evidence_files(tmp_path):
    ev = _evidence(tmp_path, "x", f"{_late('ci', 'design')}\n")
    root = _write_session(tmp_path, [USER, _a(1, _text(MARK_X2)), COST10])
    out = tmp_path / "out"
    digest_mod.digest(root, out, 36500)
    report_mod.cli([str(out), "--evidence", str(ev)])
    assert "\tlate\tdesign\t" in (out / "review-cost.tsv").read_text()


# --- delivery-telemetry task 1.1: the time table --------------------------------------------------


def _ev(session, kind, agent="", repo="demo", dur=None, **extra):
    return {
        "ts": _t(1),
        "session": session,
        "agent": agent,
        "kind": kind,
        "name": "",
        "text": "",
        "dur_s": dur,
        "err": False,
        "epic": "",
        "repo": repo,
        "tin": 1,
        "cw": 0,
        "cr": 0,
        "out": 1,
        **extra,
    }


def _mark(session, change="x", **extra):
    return _ev(session, "mark", name=change, phase="deliver", stage="2", **extra)


def _time(tmp_path, events, agents=()):
    """Report on a hand-made digest; returns (time.tsv rows as lists, the path of time.tsv)."""
    sessions = [
        {"session": s, "repo": "demo", "cost_usd": 1.0, "main": {"first_ctx": 0}}
        for s in sorted({e["session"] for e in events})
    ]
    subs = [
        {
            "session": s,
            "agent": a,
            "type": t,
            "description": "",
            "prompt": "",
            "repo": "demo",
            "epic": "",
            "first_ctx": 0,
            "dur_s": 0,
            "calls": 0,
            "in": 0,
            "out": 0,
            "cache_read": 0,
            "cache_write": 0,
            "prompt_chars": 0,
            "report_chars": 0,
        }
        for s, a, t in agents
    ]
    for name, records in (("sessions", sessions), ("agents", subs), ("events", events)):
        (tmp_path / f"{name}.jsonl").write_text(_jsonl(records) if records else "")
    report_mod.main(tmp_path)
    lines = [ln.split("\t") for ln in (tmp_path / "time.tsv").read_text().splitlines()]
    assert lines[0] == ["epic", "phase", "stage", "model_h", "tool_h", "ask_h", "idle_h"]
    return lines[1:], tmp_path / "time.tsv"


def test_time_table_merges_one_epic(tmp_path):
    rows, _ = _time(
        tmp_path,
        [
            _mark("s1"),
            _ev("s1", "llm", dur=1800),
            _mark("s2", "2026-12-24-x", repo="wt"),
            _ev("s2", "llm", repo="wt", dur=5400),
        ],
    )
    assert rows == [["x", "deliver", "2", "2.00", "0.00", "0.00", "0.00"]]


def test_time_table_splits_by_kind(tmp_path):
    rows, _ = _time(
        tmp_path,
        [
            _mark("s1"),
            _ev("s1", "llm", dur=1800),
            _ev("s1", "ask", dur=900),
            _ev("s1", "prompt", idle_s=7200),
            *[_ev("s1", kind, dur=900) for kind in ("bash", "tool", "file", "skill")],
        ],
    )
    assert rows == [["x", "deliver", "2", "0.50", "1.00", "0.25", "2.00"]]


def test_time_table_gives_a_subagent_its_role(tmp_path):
    rows, _ = _time(
        tmp_path,
        [
            _mark("s1"),
            _ev("s1", "llm", dur=1800),
            _ev("s1", "dispatch", dur=9000),
            _ev("s1", "llm", "w", dur=5400),
            _ev("s1", "bash", "w", dur=3600),
            _ev("s1", "bash", "unlisted", dur=3600),
        ],
        agents=[("s1", "w", "implementer")],
    )
    assert rows == [
        ["x", "deliver", "2", "0.50", "0.00", "0.00", "0.00"],
        ["x", "deliver/build", "2", "1.50", "1.00", "0.00", "0.00"],
        ["x", "deliver/other", "2", "0.00", "1.00", "0.00", "0.00"],
    ]


def test_time_table_loses_no_second(tmp_path):
    events = [
        _ev("s1", "llm", dur=1234.5),
        _ev("s1", "llm", dur=None),
        _ev("s1", "bash", dur=-50),
        _ev("s1", "prompt", idle_s=4321),
        _ev("s1", "prompt"),
        _mark("s1"),
        _ev("s1", "llm", dur=777),
        _ev("s1", "file", dur=3333),
        _ev("s1", "ask", dur=2222),
        _ev("s2", "tool", "w", dur=1111),
        _ev("s2", "compact"),
        _mark("s2", "a"),
        _ev("s2", "skill", dur=5555),
    ]
    rows, path = _time(tmp_path, events)
    assert [r[:3] for r in rows] == [
        ["(no epic)", "guessed:unmarked", "-"],
        ["(no epic)", "guessed:unmarked/other", "-"],
        ["a", "deliver", "2"],
        ["x", "deliver", "2"],
    ]
    for column, seconds in zip(
        (3, 4, 5, 6), (1234.5 + 777, 3333 + 1111 + 5555, 2222, 4321), strict=False
    ):
        assert sum(float(r[column]) for r in rows) * 3600 == pytest.approx(
            seconds, abs=18 * len(rows)
        )
    before = path.read_bytes()
    report_mod.main(tmp_path)
    assert path.read_bytes() == before
