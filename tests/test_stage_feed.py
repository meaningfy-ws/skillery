"""`stage-feed.py`: the UserPromptSubmit hook that tells a coordinator its stage's hand-over (D-1, D-2).

Scenario names are those of `tests/features/stage-automation.feature`: "The coordinator is told the
hand-over at its first prompt", "A worker's report later in the chat adds nothing". The script runs as
a subprocess with a recording fake `gh` alone on PATH; INV-3 (reads only) and INV-5 (exit 0 always).
"""

import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import gh_fake

from tests.config_resolver import environment

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "skills/epic-delivery/scripts/stage-feed.py"

CHANGE = "demo-change"
BASE = f"openspec/changes/{CHANGE}"
SHA = "a1b2c3d4e5f6"
SLUG = "meaningfy-ws/skillery"
TASKS = "# Tasks\n\n- [ ] 1.1 first\n- [x] 1.2 second\n- [ ] 2.1 third\n"
DESIGN = "# Design\n\n- **D-1 one.** a\n- **D-2 two.** b\n"
NOTE = (
    f"# Hand-over: {CHANGE}, after stage 1\n\n"
    "## Done\nSTAGE-ONE-DONE-TEXT.\n\n"
    "## Decided since the PLAN\nD-1, D-2 (design.md).\n\n"
    "## Open\nOPEN-TEXT\n\n"
    "## Next\nStage 2, task 2.1. Read first: design.md D-1.\n\n"
    f"## Prompt\nStart on sonnet. Deliver stage 2 of {BASE} from handover.md.\n"
)


def event(pr="540", repo=SLUG) -> str:
    return (
        f"[Orca event: GitHub · pr merged]\nTitle: x\nLink: https://github.com/{repo}/pull/{pr}\n"
    )


def scenario(state="MERGED", note=NOTE, plan=False, **kw) -> dict:
    s = gh_fake.stage_scenario(CHANGE, SHA, note, TASKS, DESIGN, **kw)
    s["pr"]["state"] = state
    if plan:
        for f in s["files"]:
            f["status"] = "added"
    if note is None:
        del s["contents"][f"{BASE}/handover.md"]
    return s


CENSUS = "branches: clean"


def stub_census(tmp_path, body=f"print({CENSUS!r})") -> Path:
    """A fake census script; the hook runs it as `<script> --summary`."""
    path = tmp_path / "census_stub.py"
    path.write_text(f"import sys\nassert sys.argv[1:] == ['--summary']\n{body}\n")
    return path


@dataclass(frozen=True)
class _RunOptions:
    prompt: str | None = None
    stdin: str | None = None
    args: list | None = None
    census: object = None
    extra_env: dict | None = None


def run(tmp_path, scn, **options):
    given = _RunOptions(**options)
    fake = gh_fake.install(tmp_path, scn)
    data = (
        given.stdin
        if given.stdin is not None
        else json.dumps({"prompt": event() if given.prompt is None else given.prompt})
    )
    stub = given.census if given.census is not None else stub_census(tmp_path)
    done = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *(given.args or ["--repo", SLUG])],
        input=data,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**fake.env(), "STAGE_FEED_CENSUS": str(stub), **(given.extra_env or {})},
        timeout=60,
    )
    assert done.returncode == 0
    forbidden = {"-X", "--method", "-f", "-F", "--field", "--raw-field", "--input"}
    assert all(c[0] in ("pr", "api") and not forbidden & set(c) for c in fake.calls())
    return done, fake


def test_valid_handover_is_told(tmp_path):
    """Scenario: first prompt about a merged stage PR with a valid hand-over: Prompt, Next and Open."""
    done, _ = run(tmp_path, scenario())
    lines = done.stdout.splitlines()
    assert lines[0] == f"Stage hand-over of {BASE} from PR #540:"
    assert "OPEN-TEXT" in done.stdout
    assert "task 2.1" in done.stdout
    assert f"Deliver stage 2 of {BASE}" in done.stdout
    assert "Held until" not in done.stdout
    assert "STAGE-ONE-DONE-TEXT" not in done.stdout
    assert "no stage may start" not in done.stdout
    assert done.stderr == ""
    assert len(lines) <= 61
    assert lines[-1] == CENSUS


def test_a_hold_on_the_next_stage_is_told(tmp_path):
    """#971: the session learns that the next stage waits."""
    held = NOTE.replace("## Next\n", "## Held until\n- other archived\n\n## Next\n")
    done, _ = run(tmp_path, scenario(note=held))
    assert "## Held until\n- other archived" in done.stdout
    assert "No stage may start" not in done.stdout


def test_invalid_handover_says_no_stage_may_start(tmp_path):
    """Scenario: merged stage PR with an invalid hand-over: the sections and that no stage may start."""
    done, _ = run(tmp_path, scenario(last_commit_files=["skills/x/SKILL.md"]))
    assert "OPEN-TEXT" in done.stdout
    assert "last non-merge commit changes" in done.stdout
    assert "No stage may start" in done.stdout


def test_missing_handover_says_so(tmp_path):
    """Scenario: merged stage PR with no hand-over: it is missing and no stage may start."""
    done, _ = run(tmp_path, scenario(note=None))
    assert "missing hand-over note" in done.stdout
    assert "No stage may start" in done.stdout


def test_long_note_is_capped_at_sixty_lines(tmp_path):
    """Scenario: first prompt, valid hand-over: the told text is at most 60 lines, problems kept."""
    long_note = NOTE.replace("OPEN-TEXT", "\n".join(f"line {i}" for i in range(200)))
    done, _ = run(tmp_path, scenario(note=long_note, last_commit_files=["x"]))
    lines = done.stdout.splitlines()
    assert len(lines) == 61
    assert lines[-2].startswith("No stage may start")
    assert lines[-1] == CENSUS


def test_plan_pr_prints_only_the_census_line(tmp_path):
    """Scenario: merged plan pull request: no hand-over, the census line alone."""
    done, _ = run(tmp_path, scenario(plan=True))
    assert (done.stdout, done.stderr) == (CENSUS + "\n", "")


def test_open_stage_pr_prints_only_the_census_line(tmp_path):
    """Scenario: a stage PR that is not merged: the census line alone."""
    done, _ = run(tmp_path, scenario(state="OPEN"))
    assert done.stdout == CENSUS + "\n"


def test_findings_line_and_stale_line_pass_through(tmp_path):
    """The census stdout is printed as is: a stale notice, then the findings count."""
    body = "print('branches: remote not read, results may be stale'); print('branches: 3 findings, run make branches')"
    done, _ = run(tmp_path, scenario(plan=True), census=stub_census(tmp_path, body))
    assert done.stdout == (
        "branches: remote not read, results may be stale\nbranches: 3 findings, run make branches\n"
    )


def test_census_error_is_one_stderr_line_and_stdout_as_before(tmp_path):
    """A census that fails (exit 2) adds one stderr line and nothing on stdout."""
    stub = stub_census(tmp_path, "print('partial'); print('boom', file=sys.stderr); sys.exit(2)")
    done, _ = run(tmp_path, scenario(), census=stub)
    assert "OPEN-TEXT" in done.stdout
    assert CENSUS not in done.stdout
    assert "partial" not in done.stdout
    assert done.stderr.startswith("stage-feed: ")
    assert len(done.stderr.splitlines()) == 1


def test_census_timeout_is_one_stderr_line(tmp_path):
    """A census past its timeout is cut: one stderr line, stdout as before, exit 0."""
    stub = stub_census(tmp_path, "import time; time.sleep(30)")
    done, _ = run(
        tmp_path, scenario(plan=True), census=stub, extra_env={"STAGE_FEED_CENSUS_TIMEOUT": "1"}
    )
    assert done.stdout == ""
    assert done.stderr.startswith("stage-feed: ")
    assert len(done.stderr.splitlines()) == 1


def test_missing_census_script_is_one_stderr_line(tmp_path):
    """The census lives in another plugin bundle; when it is not there, the feed goes on without it."""
    done, _ = run(tmp_path, scenario(), census=tmp_path / "absent.py")
    assert "OPEN-TEXT" in done.stdout
    assert "branches:" not in done.stdout
    assert done.stderr.startswith("stage-feed: ")
    assert len(done.stderr.splitlines()) == 1


def test_other_event_adds_nothing(tmp_path):
    """Scenario: about a failed check: nothing, and no gh call."""
    done, fake = run(tmp_path, scenario(), prompt=event().replace("pr merged", "check failed"))
    assert (done.stdout, done.stderr, fake.calls()) == ("", "", [])


def test_other_repository_adds_nothing(tmp_path):
    """Scenario: a pull request of another repository: nothing, and no gh call."""
    done, fake = run(tmp_path, scenario(), prompt=event(repo="other/repo"))
    assert (done.stdout, done.stderr, fake.calls()) == ("", "", [])


def test_malformed_link_adds_nothing(tmp_path):
    """Scenario: a non-digit pull request number: nothing, and no gh call."""
    done, fake = run(tmp_path, scenario(), prompt=event(pr="12x"))
    assert (done.stdout, fake.calls()) == ("", [])


def test_worker_report_later_adds_nothing(tmp_path):
    """Scenario: A worker's report later in the chat adds nothing (no marker)."""
    done, fake = run(tmp_path, scenario(), prompt="Worker report: task 1.1 done, tests green.")
    assert (done.stdout, done.stderr, fake.calls()) == ("", "", [])


def test_github_unreachable_prints_one_stderr_line(tmp_path):
    """Scenario: while the code host cannot be reached: nothing on stdout, one stderr line, exit 0."""
    done, _ = run(tmp_path, {"fail": True})
    assert done.stdout == ""
    assert done.stderr.startswith("stage-feed: ")
    assert len(done.stderr.splitlines()) == 1


def test_bad_stdin_adds_nothing_and_exits_zero(tmp_path):
    """Bad stdin is no reason to fail a prompt (INV-5)."""
    done, fake = run(tmp_path, scenario(), stdin="not json")
    assert done.stdout == ""
    assert done.stderr.startswith("stage-feed: ")
    assert fake.calls() == []


def test_only_a_link_after_the_marker_names_the_pull_request(tmp_path):
    """#599: a `Link:` quoted before the event is no part of it."""
    quoted = f"See Link: https://github.com/{SLUG}/pull/11\n"
    done, fake = run(tmp_path, scenario(), prompt=quoted + event())
    assert "from PR #540:" in done.stdout
    assert not [c for c in fake.calls() if "11" in c]


def test_a_link_only_before_the_marker_adds_nothing(tmp_path):
    prompt = f"Link: https://github.com/{SLUG}/pull/540\n[Orca event: GitHub · pr merged]\n"
    done, fake = run(tmp_path, scenario(), prompt=prompt)
    assert (done.stdout, done.stderr, fake.calls()) == ("", "", [])


def test_a_pull_request_that_is_not_merged_costs_one_read(tmp_path):
    """#599: the state is read first."""
    _, fake = run(tmp_path, scenario(state="OPEN"))
    assert [c[:2] for c in fake.calls()] == [["pr", "view"]]


def test_a_told_hand_over_reads_each_file_once(tmp_path):
    """A merged pull request: tasks.md and the note once at the head and once on the base branch (#1090)."""
    _, fake = run(tmp_path, scenario())
    calls = [tuple(c) for c in fake.calls()]
    assert len(calls) == len(set(calls)) == 9


def test_a_pull_request_with_two_changes_is_one_stderr_line(tmp_path):
    scn = scenario()
    scn["files"].append({"filename": "openspec/changes/other/tasks.md", "status": "modified"})
    done, _ = run(tmp_path, scn)
    assert done.stdout == ""
    assert "2 change folders" in done.stderr
    assert len(done.stderr.splitlines()) == 1


def test_a_file_list_of_several_pages_is_read_whole(tmp_path):
    """The change folder on a later page still counts."""
    scn = {**scenario(), "pages": True}
    scn["files"].insert(0, {"filename": "skills/x/SKILL.md", "status": "modified"})
    done, _ = run(tmp_path, scn)
    assert "OPEN-TEXT" in done.stdout
    assert done.stderr == ""


def test_a_very_long_line_is_cut_and_the_problems_stay(tmp_path):
    """#599: 60 lines alone do not bound the text."""
    note = NOTE.replace("OPEN-TEXT", "x" * 50_000)
    done, _ = run(tmp_path, scenario(note=note, last_commit_files=["a.py"]))
    assert len(done.stdout) < 9_000
    assert "last non-merge commit changes" in done.stdout
    assert "No stage may start" in done.stdout


def test_a_cut_is_said_and_a_whole_note_has_no_such_line(tmp_path):
    """A blocker past the cut must not vanish in silence."""
    (tmp_path / "long").mkdir()
    long_note = NOTE.replace("Start on sonnet.", "x" * 9_000)
    cut, _ = run(tmp_path / "long", scenario(note=long_note))
    whole, _ = run(tmp_path, scenario())
    assert "(cut: read the note for the rest)" in cut.stdout
    assert "(cut" not in whole.stdout


def test_many_long_problems_stay_within_the_bound(tmp_path):
    blockers = "\n".join(f"stage {i} is not merged " + "x" * 900 for i in range(40))
    done, _ = run(tmp_path, scenario(note=NOTE.replace("OPEN-TEXT", blockers)))
    assert len(done.stdout) < 9_000
    assert done.stdout.count("Problem: ") == 40


def test_a_very_long_problem_line_is_cut(tmp_path):
    """A problem that quotes the note's own long line is bounded too."""
    note = NOTE.replace("OPEN-TEXT", "stage 1 is not merged " + "x" * 50_000)
    done, _ = run(tmp_path, scenario(note=note))
    assert len(done.stdout) < 9_000
    assert "Problem: Open holds a line" in done.stdout
    assert "No stage may start" in done.stdout


def test_the_merge_event_is_recognised_in_utf8_stdin(tmp_path):
    """The marker's `·` arrives as UTF-8 bytes; read in a Windows code page it is missed and the hook is silent."""
    data = json.dumps({"prompt": event()}, ensure_ascii=False).encode("utf-8")
    env = {
        "PATH": str(tmp_path),
        "SYSTEMROOT": environment().get("SYSTEMROOT", ""),
    }  # no gh: the event shows as its failure
    done = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "--repo", SLUG],
        input=data,
        capture_output=True,
        env=env,
        timeout=60,
    )
    assert done.returncode == 0, done.stderr
    assert done.stderr.decode().startswith("stage-feed: "), done.stderr
