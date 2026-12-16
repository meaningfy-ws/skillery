"""`stage-feed.py`: the UserPromptSubmit hook that tells a coordinator its stage's hand-over (D-1, D-2).

Scenario names are those of `tests/features/stage-automation.feature`: "The coordinator is told the
hand-over at its first prompt", "A worker's report later in the chat adds nothing". The script runs as
a subprocess with a recording fake `gh` alone on PATH; INV-3 (reads only) and INV-5 (exit 0 always).
"""

import json
import subprocess
import sys
from pathlib import Path

import gh_fake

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
    return f"[Orca event: GitHub · pr merged]\nTitle: x\nLink: https://github.com/{repo}/pull/{pr}\n"


def scenario(state="MERGED", note=NOTE, plan=False, **kw) -> dict:
    s = gh_fake.stage_scenario(CHANGE, SHA, note, TASKS, DESIGN, **kw)
    s["pr"]["state"] = state
    if plan:
        for f in s["files"]:
            f["status"] = "added"
    if note is None:
        del s["contents"][f"{BASE}/handover.md"]
    return s


def run(tmp_path, scn, prompt=None, stdin=None, args=None):
    fake = gh_fake.install(tmp_path, scn)
    data = stdin if stdin is not None else json.dumps({"prompt": event() if prompt is None else prompt})
    done = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *(args or ["--repo", SLUG])],
        input=data,
        capture_output=True,
        text=True,
        env=fake.env(),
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
    assert "OPEN-TEXT" in done.stdout and "task 2.1" in done.stdout and f"Deliver stage 2 of {BASE}" in done.stdout
    assert "STAGE-ONE-DONE-TEXT" not in done.stdout and "no stage may start" not in done.stdout
    assert done.stderr == "" and len(lines) <= 60


def test_invalid_handover_says_no_stage_may_start(tmp_path):
    """Scenario: merged stage PR with an invalid hand-over: the sections and that no stage may start."""
    done, _ = run(tmp_path, scenario(last_commit_files=["skills/x/SKILL.md"]))
    assert "OPEN-TEXT" in done.stdout
    assert "head commit changes" in done.stdout and "No stage may start" in done.stdout


def test_missing_handover_says_so(tmp_path):
    """Scenario: merged stage PR with no hand-over: it is missing and no stage may start."""
    done, _ = run(tmp_path, scenario(note=None))
    assert "missing hand-over note" in done.stdout and "No stage may start" in done.stdout


def test_long_note_is_capped_at_sixty_lines(tmp_path):
    """Scenario: first prompt, valid hand-over: the told text is at most 60 lines, problems kept."""
    long_note = NOTE.replace("OPEN-TEXT", "\n".join(f"line {i}" for i in range(200)))
    done, _ = run(tmp_path, scenario(note=long_note, last_commit_files=["x"]))
    lines = done.stdout.splitlines()
    assert len(lines) == 60 and lines[-1].startswith("No stage may start")


def test_plan_pr_adds_nothing(tmp_path):
    """Scenario: merged plan pull request: nothing."""
    done, _ = run(tmp_path, scenario(plan=True))
    assert (done.stdout, done.stderr) == ("", "")


def test_open_stage_pr_adds_nothing(tmp_path):
    """Scenario: a stage PR that is not merged: nothing."""
    done, _ = run(tmp_path, scenario(state="OPEN"))
    assert done.stdout == ""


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
    assert done.stderr.startswith("stage-feed: ") and len(done.stderr.splitlines()) == 1


def test_bad_stdin_adds_nothing_and_exits_zero(tmp_path):
    """Bad stdin is no reason to fail a prompt (INV-5)."""
    done, fake = run(tmp_path, scenario(), stdin="not json")
    assert done.stdout == "" and done.stderr.startswith("stage-feed: ") and fake.calls() == []
