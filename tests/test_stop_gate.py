"""`stop-gate.py`: the Stop hook that holds the session that merged a stage once (hook-driven-sessions).

The script runs as a `python3 -I` subprocess with the recording fake `gh` (`tests/gh_fake.py`) alone on
PATH and the home folder pointed at a test folder, so the marker is isolated. Scenario names are those of
`tests/features/stage-automation.feature`: "The session that merges a stage is held once", "The gate never
holds a session twice", "The gate decides nothing it cannot name", "No hook starts or changes a session".
Proofs: INV-1 (what blocks), INV-3 (reads only), INV-4 (at most one block per marker), INV-5 (no decision
it cannot name, never a raise), D-4 (the marker is the only write).
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

import gh_fake
import stubs

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "skills/epic-delivery/scripts/stop-gate.py"

CHANGE = "demo-change"
BASE = f"openspec/changes/{CHANGE}"
SHA = "a1b2c3d4e5f6"
SLUG = "meaningfy-ws/skillery"
TASKS = "# Tasks\n\n- [ ] 1.1 first\n- [x] 1.2 second\n- [ ] 2.1 third\n"
DESIGN = "# Design\n\n- **D-1 one.** a\n- **D-2 two.** b\n"
MERGE = "skills/epic-delivery/scripts/merge-ready.sh"
FORBIDDEN = {"-X", "--method", "-f", "-F", "--field", "--raw-field", "--input"}
PROP = settings(max_examples=20, deadline=None, suppress_health_check=list(HealthCheck))


def note(next_task="1.2", decided="D-1, D-2") -> str:
    return (
        f"# Hand-over: {CHANGE}, after stage 1\n\n"
        "## Done\nStage 1, PR #5.\n\n"
        f"## Decided since the PLAN\n{decided} (design.md).\n\n"
        "## Open\nnone\n\n"
        f"## Next\nStage 2, task {next_task}. Read first: design.md D-1.\n\n"
        f"## Prompt\nStart on sonnet. Deliver stage 2 of {BASE} from handover.md.\n"
    )


def stage(**kw) -> dict:
    return gh_fake.stage_scenario(CHANGE, SHA, kw.pop("note", note()), TASKS, DESIGN, **kw)


def bash_line(command: str) -> str:
    item = {"type": "tool_use", "name": "Bash", "input": {"command": command}}
    return json.dumps(
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "ok"}, item]}}
    )


def write_transcript(path: Path, commands: list[str], junk: list[str] = ()) -> Path:
    path.write_text("\n".join([*junk, *(bash_line(c) for c in commands)]) + "\n")
    return path


class Gate:
    """One session's gate runs against one fake `gh` and one isolated home folder."""

    def __init__(
        self, root: Path, scenario: dict, commands=(f"{MERGE} ci 540",), session="sess-1", junk=()
    ):
        self.root = root
        self.home = root / "home"
        self.state = self.home / ".local/state"  # not made: a new account has none
        self.fake = gh_fake.install(root, scenario)
        self.session = session
        self.transcript = write_transcript(root / "transcript.jsonl", list(commands), list(junk))
        self.marker_dir = self.state / "skillery-stage-gate"

    def marker(self, session=None) -> Path:
        return self.marker_dir / (session or self.session)

    def stop(self, active=False, stdin=None, args=("--repo", SLUG)):
        payload = (
            stdin
            if stdin is not None
            else json.dumps(
                {
                    "session_id": self.session,
                    "transcript_path": str(self.transcript),
                    "stop_hook_active": active,
                }
            )
        )
        env = {**self.fake.env(), "HOME": str(self.home), "USERPROFILE": str(self.home)}
        done = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), *args],
            input=payload,
            capture_output=True,
            text=True,
            env=env,
            timeout=120,
        )
        assert done.returncode == 0, done.stderr  # INV-5: exit 0 always
        return json.loads(done.stdout) if done.stdout.strip() else {}

    def reads_only(self) -> bool:
        calls = self.fake.calls()
        return all(
            c[0] in ("pr", "api") and not FORBIDDEN & set(c) and (c[0] != "pr" or c[1] == "view")
            for c in calls
        )


def load_gate():
    spec = importlib.util.spec_from_file_location("stop_gate_script", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def root(tmp_path):
    return tmp_path


def test_valid_hand_over_ends(root):
    """Scenario: held once / last commit is a valid hand-over and nothing else: the session ends."""
    gate = Gate(root, stage())
    assert gate.stop() == {}
    assert not gate.marker().exists()
    assert gate.reads_only()


def test_code_after_the_note_blocks_naming_the_files(root):
    """Scenario: held once / a code change after the hand-over: blocked once, the files named."""
    gate = Gate(root, stage(last_commit_files=["skills/x/SKILL.md"]))
    out = gate.stop()
    assert out["decision"] == "block"
    assert "skills/x/SKILL.md" in out["reason"]
    assert f"{BASE}/handover.md" in out["reason"]
    assert gate.marker().is_file()


def test_missing_note_blocks_naming_it(root):
    """Scenario: held once / no hand-over: blocked once, the missing note named."""
    scenario = stage()
    del scenario["contents"][f"{BASE}/handover.md"]
    out = Gate(root, scenario).stop()
    assert out["decision"] == "block"
    assert "missing hand-over note" in out["reason"]


def test_every_problem_is_named(root):
    """Scenario: held once / a hand-over that fails its check: each problem named, plus the last commit."""
    gate = Gate(root, stage(note=note(next_task="9.9", decided="D-7"), last_commit_files=["a.py"]))
    reason = gate.stop()["reason"]
    for fragment in ("Next names no existing task", "D-7 is in neither design.md", "a.py"):
        assert fragment in reason


def test_local_gates_mode_reads_the_number(root):
    """The `local-gates <n> <sha> <id>` form arms the gate with its number, the last call wins."""
    scenario = stage(last_commit_files=["a.py"])
    commands = [f"{MERGE} ci 11", f"cd x && {MERGE} local-gates 540 deadbeef some-id"]
    assert Gate(root, scenario, commands).stop()["decision"] == "block"


def test_the_last_merge_call_wins(root):
    """The last `merge-ready.sh` call names the pull request: a later non-number call decides nothing."""
    gate = Gate(root, stage(last_commit_files=["a.py"]), [f"{MERGE} ci 540", f"{MERGE} ci abc"])
    assert gate.stop() == {}
    assert gate.fake.calls() == []


def test_no_merge_check_ends_freely(root):
    """Scenario: A session that never merged a stage ends freely: no gh call, no marker."""
    gate = Gate(root, stage(last_commit_files=["a.py"]), commands=["ls", "git status"])
    assert gate.stop() == {}
    assert gate.fake.calls() == []
    assert not gate.marker_dir.exists()


def test_plan_pr_ends_freely(root):
    """Scenario: A plan merged through the merge check ends freely."""
    scenario = stage()
    scenario["files"] = [
        {"filename": f"{BASE}/{n}", "status": "added"} for n in ("tasks.md", "design.md")
    ]
    gate = Gate(root, scenario)
    assert gate.stop() == {}
    assert not gate.marker().exists()


def test_second_stop_in_same_turn_is_told_not_held(root):
    """Scenario Outline: never twice / in the same turn: stop_hook_active true, remaining problems shown."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    assert gate.stop()["decision"] == "block"
    out = gate.stop(active=True)
    assert "decision" not in out
    assert "a.py" in out["systemMessage"]


def test_second_stop_in_a_later_turn_is_told_not_held(root):
    """Scenario Outline: never twice / in a later turn: the marker alone prevents the block."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    assert gate.stop()["decision"] == "block"
    out = gate.stop(active=False)
    assert "decision" not in out
    assert "a.py" in out["systemMessage"]


def test_active_flag_on_first_stop_does_not_block_or_mark(root):
    """INV-4: a Stop already inside a stop-hook continuation is never blocked and leaves no marker."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    out = gate.stop(active=True)
    assert "decision" not in out
    assert "systemMessage" in out
    assert not gate.marker().exists()


def test_no_transcript_decides_nothing(root):
    """Scenario: the conversation record cannot be read: silent, no gh call (INV-5)."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    payload = json.dumps(
        {
            "session_id": "s",
            "transcript_path": str(root / "absent.jsonl"),
            "stop_hook_active": False,
        }
    )
    assert gate.stop(stdin=payload) == {}
    assert gate.fake.calls() == []
    payload = json.dumps({"session_id": "s", "stop_hook_active": False})
    assert gate.stop(stdin=payload) == {}


@pytest.mark.parametrize(
    "command", [f"{MERGE} ci", f"{MERGE} ci abc", f"{MERGE} ci 5x", f"{MERGE} local-gates -1 x y"]
)
def test_bad_pr_number_decides_nothing(root, command):
    """Scenario: the merge check names no pull request number: silent, no gh call (INV-5)."""
    gate = Gate(root, stage(last_commit_files=["a.py"]), [command])
    assert gate.stop() == {}
    assert gate.fake.calls() == []


@pytest.mark.parametrize(
    "command",
    [
        f"echo '{MERGE} ci 540'",
        f"echo {MERGE} ci 540",
        f'grep -rn "{MERGE} ci 540" docs',
        'git commit -m "docs: say when merge-ready.sh ci 540 is run"',
        "git commit -m 'fix: hold (merge-ready.sh ci 540)'",
        "cd x && gh pr comment 9 -b 'ran `merge-ready.sh ci 540`'",
    ],
)
def test_a_command_that_only_mentions_the_merge_check_does_not_arm(root, command):
    """#599: the script must be the command that runs, not a word of another one."""
    gate = Gate(root, stage(last_commit_files=["a.py"]), [command])
    assert gate.stop() == {}
    assert gate.fake.calls() == []


@pytest.mark.parametrize(
    "command",
    [
        f'sha=$({MERGE} ci 540) && gh pr merge 540 --match-head-commit "$sha" --merge',
        f'sha="$({MERGE} ci 540)"',
        f"bash {MERGE} ci 540",
        f"RUN_WAIT=1 {MERGE} ci 540",
        f"git fetch\n  {MERGE} ci 540",
        f"if ! {MERGE} ci 540; then echo no; fi",
        f'"/a folder/{MERGE}" ci 540',
        f'"$ROOT"/{MERGE} ci 540',
        f"$(git rev-parse --show-toplevel)/{MERGE} ci 540",
        f"timeout --signal KILL 600 env A=1 {MERGE} ci 540",
        f'bash -lc "{MERGE} local-gates 540 a b"',
        f"RUN=$(date +%s) rtk bypass /bin/bash {MERGE} ci 540",
        f"echo $({MERGE} ci 540)",
        f"git fetch; {MERGE} ci 540",
    ],
    ids=[
        "captured",
        "captured in quotes",
        "bash",
        "variable",
        "new line",
        "if not",
        "quoted path",
        "quoted root",
        "computed root",
        "wrappers",
        "bash -c",
        "computed variable",
        "echo of a run",
        "after git",
    ],
)
def test_every_form_that_runs_the_merge_check_arms(root, command):
    gate = Gate(root, stage(last_commit_files=["a.py"]), [command])
    assert gate.stop()["decision"] == "block"


def test_malformed_transcript_lines_are_skipped(root):
    """INV-5: malformed JSON lines are skipped, the merge call after them still arms the gate."""
    gate = Gate(
        root, stage(last_commit_files=["a.py"]), junk=["{not json", "[1,2", '{"message": 3}', ""]
    )
    assert gate.stop()["decision"] == "block"


def test_huge_transcript_line_is_bounded(root):
    """Security: a multi-megabyte line is skipped, the gate still reads the later merge call."""
    gate = Gate(
        root, stage(last_commit_files=["a.py"]), junk=["x" * 6_000_000 + " merge-ready.sh ci 1"]
    )
    assert gate.stop()["decision"] == "block"
    assert any("/pulls/540/" in " ".join(c) for c in gate.fake.calls())


def test_gh_failure_is_told_never_blocked(root):
    """Scenario: the code host cannot be reached: no block, a systemMessage saying so (INV-5)."""
    gate = Gate(root, {"fail": True})
    out = gate.stop()
    assert "decision" not in out
    assert "GitHub" in out["systemMessage"]
    assert not gate.marker().exists()


def test_two_change_folders_do_not_block(root):
    """INV-5: a pull request touching two changes cannot be read: told, never blocked."""
    scenario = stage()
    scenario["files"] = [
        {"filename": f"openspec/changes/{c}/tasks.md", "status": "modified"} for c in ("one", "two")
    ]
    out = Gate(root, scenario).stop()
    assert "decision" not in out
    assert "GitHub" in out["systemMessage"]


@pytest.mark.parametrize("stdin", ["", "not json", "[]", "null", '"text"'])
def test_unreadable_stdin_is_told_never_blocked(root, stdin):
    """INV-5: bad stdin gives a systemMessage that the gate could not decide, exit 0, no block."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    out = gate.stop(stdin=stdin)
    assert "decision" not in out
    assert "could not decide" in out["systemMessage"]
    assert gate.fake.calls() == []


@pytest.mark.parametrize("args", [(), ("--repo",), ("--other", SLUG), ("--repo", SLUG, "extra")])
def test_bad_arguments_are_told_never_blocked(root, args):
    """INV-5: a missing or odd --repo is a could-not-decide message, never an exit code or a block."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    out = gate.stop(args=args)
    assert "decision" not in out
    assert "could not decide" in out["systemMessage"]


@pytest.mark.parametrize("session", ["../escape", "a/b", "..", ".", "", "x" * 300, "a\0b", "a\\b"])
def test_unsafe_session_id_writes_nothing_and_never_blocks(root, session):
    """Security: a session id that is not a safe filename is refused: no block, no write outside the marker dir."""
    gate = Gate(root, stage(last_commit_files=["a.py"]), session="safe")
    payload = json.dumps(
        {"session_id": session, "transcript_path": str(gate.transcript), "stop_hook_active": False}
    )
    out = gate.stop(stdin=payload)
    assert "decision" not in out
    assert "could not decide" in out["systemMessage"]
    assert not gate.state.exists()
    assert not (root / "escape").exists()


def test_symlinked_marker_dir_is_not_followed(root):
    """Security: a marker dir that is a symlink is not trusted: no block, nothing written through it."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    target = root / "elsewhere"
    target.mkdir()
    gate.state.mkdir(parents=True)
    stubs.link_folder(gate.marker_dir, target)
    out = gate.stop()
    assert "decision" not in out
    assert "systemMessage" in out
    assert list(target.iterdir()) == []


def test_symlinked_marker_is_not_followed(root):
    """Security: a marker that is a dangling symlink is not written through."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    gate.marker_dir.mkdir(mode=0o700, parents=True)
    victim = root / "victim"
    stubs.link_folder(gate.marker(), victim)
    gate.stop()
    assert os.path.lexists(gate.marker())
    assert not victim.exists()


def test_the_marker_is_the_only_write(root):
    """D-4: after a block, the only new file is the marker, in the user's state folder and not in the
    temporary directory, where a cleaner ends "once per session" (#1090); hooks start no session (INV-3)."""
    gate = Gate(root, stage(last_commit_files=["a.py"]))
    gate.stop()
    created = sorted(p.relative_to(gate.state).as_posix() for p in gate.state.rglob("*"))
    assert created == [gate.marker_dir.name, f"{gate.marker_dir.name}/{gate.session}"]
    assert gate.reads_only()


def test_a_note_fixed_after_the_merge_ends(root):
    """#1090: the merged head never changes; the note corrected on the base branch clears the gate."""
    scenario = stage(note=note(decided="D-7"))
    scenario["pr"]["state"] = "MERGED"
    scenario["base_contents"] = {**scenario["contents"], f"{BASE}/handover.md": note()}
    assert Gate(root, scenario).stop() == {}


# INV-1: one property over PR kind x note x content x last commit.
@PROP
@given(
    kind=st.sampled_from(["stage", "plan", "archive-move"]),
    has_note=st.booleans(),
    valid=st.booleans(),
    last_is_note_only=st.booleans(),
)
def test_inv1_blocks_iff_stage_with_problems(kind, has_note, valid, last_is_note_only):
    """INV-1: the first Stop blocks iff the PR is a stage PR and its hand-over has problems."""
    scenario = stage(
        note=note() if valid else note(decided="D-7"),
        last_commit_files=None if last_is_note_only else ["skills/x/SKILL.md"],
    )
    if not has_note:
        del scenario["contents"][f"{BASE}/handover.md"]
    if kind == "plan":
        scenario["files"] = [
            {"filename": f"{BASE}/{n}", "status": "added"} for n in ("tasks.md", "design.md")
        ]
    if kind == "archive-move":
        scenario["files"] = [
            {"filename": f"{BASE}/{n}", "status": "removed"} for n in ("tasks.md", "design.md")
        ]
        del scenario["contents"][f"{BASE}/tasks.md"]
    with tempfile.TemporaryDirectory() as td:
        gate = Gate(Path(td), scenario)
        out = gate.stop()
        problems = not has_note or not valid or not last_is_note_only
        assert (out.get("decision") == "block") == (kind == "stage" and problems)
        if out.get("decision") == "block":
            reason = out["reason"]
            assert ("missing hand-over note" in reason) == (not has_note)
            assert ("D-7 is in neither design.md" in reason) == (has_note and not valid)
            assert ("skills/x/SKILL.md" in reason) == (has_note and not last_is_note_only)
        assert gate.reads_only()


# INV-4: one property over event sequences of one session.
@PROP
@given(
    events=st.lists(
        st.sampled_from(["stop", "stop-active", "delete-marker"]), min_size=1, max_size=5
    )
)
def test_inv4_blocks_at_most_one_plus_marker_deletions(events):
    """INV-4: blocks per session <= 1 + marker deletions, for any Stop sequence, flag either way."""
    with tempfile.TemporaryDirectory() as td:
        gate = Gate(Path(td), stage(last_commit_files=["a.py"]))
        blocks = deletions = 0
        for event in events:
            if event == "delete-marker":
                if gate.marker().exists():
                    gate.marker().unlink()
                    deletions += 1
                continue
            marked = gate.marker().exists()
            out = gate.stop(active=event == "stop-active")
            blocked = out.get("decision") == "block"
            assert blocked == (not marked and event == "stop")
            if not blocked:
                assert "a.py" in out["systemMessage"]
            blocks += blocked
        assert blocks <= 1 + deletions
        assert gate.reads_only()


# --- Windows: no getuid; the folder must be owned by the user's SID ----

windows = pytest.mark.skipif(os.name != "nt", reason="the Windows owner check")


@pytest.fixture
def private_state(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    state = tmp_path / ".local/state"
    state.mkdir(parents=True)
    return state


@windows
def test_windows_marker_folder_is_owned_by_the_user(private_state):
    gate = load_gate()
    path = gate.marker_path("s1", create=True)
    assert path == private_state / "skillery-stage-gate" / "s1"
    assert path.parent.is_dir()
    assert gate.write_marker("s1") and gate.has_marker("s1")


@windows
def test_windows_folder_of_another_owner_is_not_trusted(private_state):
    gate = load_gate()
    assert gate.owned_by_user(private_state)
    assert not gate.owned_by_user(Path(os.environ["SystemRoot"]))  # TrustedInstaller's


@windows
def test_windows_junction_marker_folder_is_not_followed(private_state):
    gate = load_gate()
    target = private_state / "elsewhere"
    target.mkdir()
    stubs.link_folder(private_state / "skillery-stage-gate", target)
    assert gate.marker_path("s1", create=True) is None
    assert not gate.write_marker("s1") and list(target.iterdir()) == []
