"""Adversarial tests of stage 2 (`roadmap-lead`, INV-4): `worktree_claim.py`, `census.py`, `stage-feed.py`.

Each test attacks one invariant or one input from outside (a claim file, an environment variable, a
branch or folder name from git). A test marked `xfail(strict=True, reason="F-n")` proves a defect: it
fails today and must pass once the defect is fixed (strict: an unexpected pass fails the suite).
Temporary repositories only; the standard library and Hypothesis.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import stubs
from tests.config_resolver import environment

# A `claim` that is a symlink to a file: on Windows only a privileged account or Developer Mode makes one.
file_symlinks = pytest.mark.skipif(
    not stubs.can_symlink_files(), reason="this Windows account may not create a symlink to a file"
)

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "skills/meaningfy-git-workflow/scripts"
CENSUS = SCRIPTS / "census.py"
CLAIM = SCRIPTS / "worktree_claim.py"
sys.path.insert(0, str(SCRIPTS))

import census  # noqa: E402
import worktree_claim as wc  # noqa: E402
from branch_state import RepoState, Worktree, parse_worktrees  # noqa: E402


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True
    ).stdout


def init_repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    git(path, "config", "user.email", "t@t")
    git(path, "config", "user.name", "t")
    (path / "a.txt").write_text("a")
    git(path, "add", ".")
    git(path, "commit", "-qm", "init")
    return path


@pytest.fixture
def wt(tmp_path):
    return init_repo(tmp_path / "repo")


@pytest.fixture
def dead_pid():
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


@pytest.fixture
def live_pids():
    procs = [
        subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"]) for _ in range(6)
    ]
    yield [p.pid for p in procs]
    for p in procs:
        p.terminate()
        p.wait()


def claim_cli(wt: Path, *args: str, pid=None, env_extra=None, cwd=None):
    env = {**environment()}
    env.pop("ORCA_HOOK_AGENT_PID", None)
    env.pop("WORKTREE_CLAIM_PID", None)
    if pid is not None:
        env["WORKTREE_CLAIM_PID"] = str(pid)
    env.update(env_extra or {})
    return subprocess.run(
        [sys.executable, str(CLAIM), "--worktree", str(wt), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
        cwd=cwd,
    )


def claim_path(wt: Path) -> Path:
    return Path(git(wt, "rev-parse", "--absolute-git-dir").strip()) / "claim"


def good(**over) -> dict:
    return {
        "kind": "build",
        "holder": "h",
        "pid": None,
        "host": wc.socket.gethostname(),
        "time": 0.0,
        **over,
    }


def put_claim(wt: Path, data) -> Path:
    path = claim_path(wt)
    path.write_text(data if isinstance(data, str) else json.dumps(data))
    return path


def no_traceback(r) -> bool:
    return "Traceback" not in r.stderr


# --- claim-file parsing: garbage reads as live, holder unknown, never a crash -------------------------

GARBAGE = [
    "",
    "{",
    "[]",
    "null",
    "7",
    '"s"',
    "{}",
    '{"kind": "build"}',
    "\x00\x00",
    "{" * 5000,
    "[" * 5000,
]


@pytest.mark.parametrize("text", GARBAGE)
def test_garbage_claim_reads_live_unknown_and_refuses_take(wt, live_pids, text):
    put_claim(wt, text)
    claim = wc.read_claim(wt)
    assert claim is not None
    assert claim.holder == wc.UNKNOWN
    r = claim_cli(wt, "take", "build", pid=live_pids[0])
    assert r.returncode == 1
    assert no_traceback(r)
    assert wc.UNKNOWN in r.stderr
    assert put_claim(wt, text).read_text() == text  # refused: nothing was rewritten


@pytest.mark.parametrize(
    "over",
    [
        {"pid": "abc"},
        {"pid": [1]},
        {"pid": {}},
        {"pid": "1e5x"},
        {"time": "soon"},
        {"time": [0]},
        {"kind": None, "holder": None},
        {"host": {"a": 1}},
    ],
)
def test_wrong_typed_fields_read_as_something_without_crash(wt, live_pids, over):
    put_claim(wt, good(**over))
    r = claim_cli(wt, "take", "build", pid=live_pids[0])
    assert no_traceback(r)
    assert r.returncode in (0, 1)
    assert claim_cli(wt, "show", "--json").returncode == 0


def test_truncated_claim_file_is_unknown_not_free(wt, live_pids):
    claim_cli(wt, "take", "build", "--holder", "h", pid=live_pids[0])
    path = claim_path(wt)
    path.write_text(path.read_text()[:-12])
    assert wc.read_claim(wt).holder == wc.UNKNOWN
    assert claim_cli(wt, "take", "build", pid=live_pids[1]).returncode == 1


@pytest.mark.xfail(
    not stubs.WINDOWS,
    strict=True,
    reason="F-1 claim file with bytes that are not UTF-8 raises UnicodeDecodeError out of _parse",
)
def test_claim_file_with_invalid_utf8_reads_unknown(wt, live_pids):
    claim_path(wt).write_bytes(b'{"kind": "build", "holder": "\xff\xfe"}')
    r = claim_cli(wt, "take", "build", pid=live_pids[0])
    assert r.returncode == 1
    assert no_traceback(r)


@pytest.mark.xfail(
    strict=True,
    reason="F-2 pid 1e999 (json float inf) raises OverflowError out of _parse, uncaught, exit 1 looks like a refusal",
)
@pytest.mark.parametrize("raw", ["1e999", "-1e999"])
def test_pid_infinity_reads_unknown_not_a_crash(wt, live_pids, raw):
    claim_path(wt).write_text('{"kind":"build","holder":"h","pid":%s,"host":"x","time":0}' % raw)
    assert wc.read_claim(wt) is not None
    r = claim_cli(wt, "take", "build", pid=live_pids[0])
    assert no_traceback(r)
    assert r.returncode in (1, 2)


@pytest.mark.xfail(
    not stubs.WINDOWS,
    strict=True,
    reason="F-2 a huge or negative pid reaches os.kill: OverflowError out of pid_alive",
)
@pytest.mark.parametrize("pid", [2**31, 2**70, -(2**70)])
def test_pid_alive_of_out_of_range_pid_is_false(pid):
    assert wc.pid_alive(pid) is False


@pytest.mark.xfail(
    not stubs.WINDOWS,
    strict=True,
    reason="F-2 a same-host claim with a huge pid crashes take (OverflowError in pid_alive)",
)
def test_take_over_claim_with_huge_pid_does_not_crash(wt, live_pids):
    put_claim(wt, good(pid=10**30))
    r = claim_cli(wt, "take", "build", pid=live_pids[0])
    assert no_traceback(r)
    assert r.returncode in (0, 1)


@pytest.mark.parametrize("pid", [0, -1, -5, 1])
def test_pid_zero_negative_or_init_never_lets_a_takeover_through_by_crash(wt, live_pids, pid):
    put_claim(wt, good(pid=pid))
    r = claim_cli(wt, "take", "build", pid=live_pids[0])
    assert no_traceback(r)
    assert r.returncode in (0, 1)
    assert claim_cli(wt, "show").returncode == 0


@pytest.mark.xfail(
    strict=True,
    reason="F-3 a claim time of 1e999 or NaN makes `show` raise OverflowError or ValueError",
)
@pytest.mark.parametrize("raw", ["1e999", "-1e999", "NaN"])
def test_show_survives_non_finite_time(wt, raw):
    claim_path(wt).write_text('{"kind":"build","holder":"h","pid":null,"host":"x","time":%s}' % raw)
    r = claim_cli(wt, "show")
    assert r.returncode == 0
    assert no_traceback(r)


# --- symlinks, directories, the worktree removed ------------------------------------------------------


@file_symlinks
def test_symlinked_claim_to_garbage_is_unknown_and_force_release_removes_only_the_link(
    wt, tmp_path
):
    target = tmp_path / "elsewhere.txt"
    target.write_text("keep me")
    claim_path(wt).symlink_to(target)
    assert wc.read_claim(wt).holder == wc.UNKNOWN
    assert claim_cli(wt, "release", "--force").returncode == 0
    assert target.read_text() == "keep me"
    assert not claim_path(wt).is_symlink()


@file_symlinks
def test_take_over_a_dangling_symlink_does_not_write_through_it(wt, tmp_path, live_pids):
    target = tmp_path / "outside" / "victim"
    claim_path(wt).symlink_to(target)
    assert claim_cli(wt, "take", "build", pid=live_pids[0]).returncode == 0
    assert not target.exists()
    assert not target.parent.exists()
    assert wc.read_claim(wt).pid == live_pids[0]


@pytest.mark.xfail(
    strict=True,
    reason="F-4 a claim that is a directory: `release --force` raises IsADirectoryError, exit 1 looks like a refusal",
)
def test_claim_that_is_a_directory_is_released_or_refused_cleanly(wt):
    claim_path(wt).mkdir()
    r = claim_cli(wt, "release", "--force")
    assert no_traceback(r)
    assert r.returncode in (0, 2)


def test_removed_worktree_takes_its_claim_with_it(wt, tmp_path, live_pids):
    other = tmp_path / "linked wt"
    git(wt, "worktree", "add", "-q", "-b", "x", str(other))
    assert claim_cli(other, "take", "build", "--holder", "b", pid=live_pids[0]).returncode == 0
    assert claim_cli(wt, "take", "build", "--holder", "a", pid=live_pids[1]).returncode == 0
    git(wt, "worktree", "remove", "--force", str(other))
    assert claim_cli(other, "show").returncode == 2  # gone, not "free"
    git(wt, "worktree", "add", "-q", "-b", "y", str(other))
    assert wc.read_claim(other) is None
    assert wc.read_claim(wt).holder == "a"


def test_worktree_path_with_space_and_leading_dash(tmp_path, live_pids):
    base = tmp_path / "base"
    base.mkdir()
    repo = init_repo(base / "-a repo with space")
    r = claim_cli(
        Path("-a repo with space"), "take", "build", "--holder", "h", pid=live_pids[0], cwd=base
    )
    assert r.returncode == 0, r.stderr
    assert wc.read_claim(repo).holder == "h"


# --- holder, task and kind strings from outside -------------------------------------------------------

HOSTILE = [
    "-x",
    "--force",
    "a b",
    "a;b",
    "$(touch PWN)",
    "`touch PWN`",
    "a'b\"c",
    "ünï",
    "a" * 5000,
    "a\tb",
]


@pytest.mark.parametrize("holder", HOSTILE)
def test_hostile_holder_round_trips_and_runs_nothing(wt, live_pids, holder):
    r = claim_cli(wt, "take", "build", f"--holder={holder}", f"--task={holder}", pid=live_pids[0])
    assert r.returncode == 0, r.stderr
    data = json.loads(claim_cli(wt, "show", "--json").stdout)
    assert data["holder"] == holder
    assert data["task"] == holder
    assert not (wt / "PWN").exists()
    assert not Path("PWN").exists()
    r2 = claim_cli(wt, "take", "build", f"--holder={holder}", pid=live_pids[1])
    assert r2.returncode == 1
    assert holder in r2.stderr


@pytest.mark.xfail(
    strict=True,
    reason="F-5 the refusal is documented as one line naming the holder; a newline in the holder splits it",
)
def test_refusal_stays_one_line_for_a_holder_with_a_newline(wt, live_pids):
    claim_cli(wt, "take", "build", "--holder=a\nINJECTED STALE-CLAIM x y", pid=live_pids[0])
    r = claim_cli(wt, "take", "build", pid=live_pids[1])
    assert r.returncode == 1
    assert len(r.stderr.strip().splitlines()) == 1


def test_unknown_kind_is_rejected_before_any_write(wt):
    r = claim_cli(wt, "take", "root")
    assert r.returncode == 2
    assert not claim_path(wt).exists()


@pytest.mark.xfail(
    strict=True,
    reason="F-6 WORKTREE_CLAIM_PID='²' is str.isdigit() but not int(): ValueError out of caller_pid",
)
def test_caller_pid_env_with_non_ascii_digit(monkeypatch):
    monkeypatch.setenv("WORKTREE_CLAIM_PID", "²")
    assert wc.caller_pid() is None


@pytest.mark.parametrize("value", ["-5", "1e3", "abc", " 7", "0x10", "none"])
def test_caller_pid_env_junk_is_none(monkeypatch, value):
    monkeypatch.setenv("WORKTREE_CLAIM_PID", value)
    assert wc.caller_pid() is None


@pytest.mark.xfail(
    strict=True,
    reason="F-7 WORKTREE_CLAIM_PID of 5000 digits: int() ValueError (digit-limit) out of caller_pid",
)
def test_caller_pid_env_five_thousand_digits(monkeypatch):
    monkeypatch.setenv("WORKTREE_CLAIM_PID", "9" * 5000)
    assert wc.caller_pid() is None or isinstance(wc.caller_pid(), int)


# --- release by a non-holder, shared holder strings, claims with no pid -------------------------------


@pytest.mark.parametrize("kind", ["plan", "stage"])
def test_release_with_a_shared_holder_string_does_not_delete_another_live_sessions_claim(
    wt, live_pids, kind
):
    assert claim_cli(wt, "take", kind, "--holder", "bot", pid=live_pids[0]).returncode == 0
    r = claim_cli(wt, "release", "--holder", "bot", pid=live_pids[1])
    assert r.returncode == 1
    assert wc.read_claim(wt).pid == live_pids[0]


def test_release_by_holder_string_of_a_dead_session_is_allowed(wt, dead_pid, live_pids):
    claim_cli(wt, "take", "build", "--holder", "bot", pid=dead_pid)
    assert claim_cli(wt, "release", "--holder", "bot", pid=live_pids[1]).returncode == 0


def test_release_without_pid_or_holder_is_refused_for_others(wt, live_pids):
    claim_cli(wt, "take", "build", "--holder", "h", pid=live_pids[0])
    r = claim_cli(wt, "release", env_extra={"WORKTREE_CLAIM_PID": "none"})
    assert r.returncode == 1
    assert wc.read_claim(wt) is not None


def test_release_when_free_is_a_noop(wt):
    r = claim_cli(wt, "release")
    assert r.returncode == 0
    assert "no claim" in r.stdout


def test_claim_taken_with_no_pid_blocks_every_other_session_until_released(wt, live_pids, dead_pid):
    assert (
        claim_cli(
            wt, "take", "build", "--holder", "np", env_extra={"WORKTREE_CLAIM_PID": "none"}
        ).returncode
        == 0
    )
    assert wc.read_claim(wt).pid is None
    for pid in (live_pids[0], dead_pid):
        assert claim_cli(wt, "take", "build", pid=pid).returncode == 1


@pytest.mark.xfail(
    strict=True,
    reason="F-9 a claim taken with no pid cannot be released by its own taker: `release` needs a pid or --holder, take defaults the holder",
)
def test_session_with_no_pid_releases_its_own_claim(wt):
    env = {"WORKTREE_CLAIM_PID": "none"}
    assert claim_cli(wt, "take", "build", env_extra=env).returncode == 0
    assert claim_cli(wt, "release", env_extra=env).returncode == 0
    assert wc.read_claim(wt) is None


@pytest.mark.xfail(
    strict=True,
    reason="F-9 a no-pid session cannot re-take its own claim: 'own' needs a caller pid, so a resumed no-pid session is refused",
)
def test_no_pid_session_retakes_its_own_claim(wt):
    env = {"WORKTREE_CLAIM_PID": "none"}
    assert claim_cli(wt, "take", "build", "--holder", "np", env_extra=env).returncode == 0
    assert claim_cli(wt, "take", "build", "--holder", "np", env_extra=env).returncode == 0


# --- concurrency --------------------------------------------------------------------------------------


def test_six_concurrent_takes_exactly_one_wins_and_the_file_is_whole(wt, live_pids):
    procs = [
        subprocess.Popen(
            [
                sys.executable,
                str(CLAIM),
                "--worktree",
                str(wt),
                "take",
                "build",
                "--holder",
                f"h{i}",
            ],
            env={**environment(), "WORKTREE_CLAIM_PID": str(pid)},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for i, pid in enumerate(live_pids)
    ]
    outs = [p.communicate(timeout=60) for p in procs]
    codes = sorted(p.returncode for p in procs)
    assert codes == [0, 1, 1, 1, 1, 1], outs
    claim = wc.read_claim(wt)
    assert claim.holder != wc.UNKNOWN
    assert claim.pid in live_pids
    assert [p.name for p in claim_path(wt).parent.glob("claim.*.tmp")] == []


def test_concurrent_takes_over_a_dead_claim_one_winner(wt, dead_pid, live_pids):
    claim_cli(wt, "take", "plan", "--holder", "bot", pid=dead_pid)
    procs = [
        subprocess.Popen(
            [sys.executable, str(CLAIM), "--worktree", str(wt), "take", "plan", "--holder", "bot"],
            env={**environment(), "WORKTREE_CLAIM_PID": str(pid)},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for pid in live_pids[:4]
    ]
    for p in procs:
        p.communicate(timeout=60)
    assert sorted(p.returncode for p in procs) == [0, 1, 1, 1]


def test_take_and_release_race_never_leaves_a_corrupt_file(wt, live_pids):
    claim_cli(wt, "take", "build", "--holder", "h0", pid=live_pids[0])
    procs = []
    for i in range(1, 5):
        cmd = ["release", "--force"] if i % 2 else ["take", "build", "--holder", f"h{i}"]
        procs.append(
            subprocess.Popen(
                [sys.executable, str(CLAIM), "--worktree", str(wt), *cmd],
                env={**environment(), "WORKTREE_CLAIM_PID": str(live_pids[i])},
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
        )
    for p in procs:
        _, err = p.communicate(timeout=60)
        assert "Traceback" not in err
    claim = wc.read_claim(wt)
    assert claim is None or claim.holder != wc.UNKNOWN


def test_lock_not_granted_raises_claim_error_and_leaves_the_claim(wt, live_pids):
    claim_cli(wt, "take", "build", "--holder", "h", pid=live_pids[0])
    gdir = claim_path(wt).parent
    with wc.locked(gdir):
        with pytest.raises(wc.ClaimError):
            with wc.locked(gdir, timeout=0.2):
                pass  # pragma: no cover
    assert wc.read_claim(wt).holder == "h"


# --- INV-4 decision rule with an absent caller pid ----------------------------------------------------


@given(
    kind=st.sampled_from(wc.KINDS),
    existing_kind=st.sampled_from(wc.KINDS),
    holder=st.sampled_from(["a", "b"]),
    existing_holder=st.sampled_from(["a", "b"]),
    pid=st.sampled_from([None, 100, 200]),
    caller=st.sampled_from([None, 100, 300]),
    host=st.sampled_from(["h", "x"]),
    is_dirty=st.booleans(),
    alive_set=st.sets(st.sampled_from([100, 200, 300])),
)
@settings(max_examples=400, deadline=None)
def test_inv4_no_two_live_claims_and_strict_kinds_over_dirty(
    kind, existing_kind, holder, existing_holder, pid, caller, host, is_dirty, alive_set
):
    existing = wc.Claim(existing_kind, existing_holder, pid, host, 0.0)
    ok, _ = wc.decide(
        existing,
        caller_pid=caller,
        holder=holder,
        kind=kind,
        host="h",
        dirty=is_dirty,
        alive=lambda p: p in alive_set,
    )
    live = host != "h" or pid is None or pid in alive_set
    own = caller is not None and pid == caller
    if ok and not own:
        assert not live  # a take over a live claim is only ever by its own pid
    if (
        ok
        and not own
        and not live
        and is_dirty
        and (kind in wc.STRICT_KINDS or existing_kind in wc.STRICT_KINDS)
    ):
        raise AssertionError("a strict kind took a dead claim over a dirty tree")
    if caller is None:
        assert not ok or not live  # no caller pid is never "own"


# --- census: claims read from git directories ---------------------------------------------------------


def census_state(paths):
    return RepoState(
        worktrees=[Worktree(p, None, i == 0) for i, p in enumerate(paths)],
        local_branches={"develop"},
        dirty={p: True for p in paths},
    )


def test_read_claims_skips_a_removed_worktree(tmp_path):
    s = census_state([str(tmp_path / "gone")])
    assert census.read_claims(s) == {}


@pytest.mark.xfail(
    strict=True,
    reason="F-2 census.read_claims catches ClaimError only: a claim with pid 1e999 (OverflowError) aborts the whole census",
)
def test_census_survives_a_claim_with_infinite_pid(wt):
    claim_path(wt).write_text('{"kind":"build","holder":"h","pid":1e999,"host":"x","time":0}')
    r = subprocess.run(
        [sys.executable, str(CENSUS), "--repo", str(wt), "--summary"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert no_traceback(r)
    assert r.returncode in (0, 2)


@pytest.mark.xfail(
    not stubs.WINDOWS,
    strict=True,
    reason="F-1 census.read_claims: an invalid-UTF-8 claim file aborts the whole census with UnicodeDecodeError",
)
def test_census_survives_a_claim_with_invalid_utf8(wt):
    claim_path(wt).write_bytes(b"\xff\xfe\x00")
    r = subprocess.run(
        [sys.executable, str(CENSUS), "--repo", str(wt), "--summary"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert no_traceback(r)
    assert r.returncode in (0, 2)


@pytest.mark.xfail(
    strict=True,
    reason="F-3 claimed_lines: a claim time of +/-inf or NaN raises OverflowError or ValueError in `--claims`",
)
@pytest.mark.parametrize("t", [float("inf"), float("-inf"), float("nan")])
def test_claimed_lines_with_non_finite_time(t):
    census.claimed_lines({"/p": wc.Claim("build", "h", None, "h", t)}, now=1000.0)


def test_claimed_lines_clamps_a_future_claim_to_zero_age():
    assert census.claimed_lines({"/p": wc.Claim("build", "h", None, "h", 5000.0)}, now=1000.0) == [
        "CLAIMED /p build 0s"
    ]


@given(st.text(max_size=20), st.text(max_size=20))
@settings(max_examples=100, deadline=None)
def test_stale_claim_finding_only_for_dead_dirty_claims(holder, kind):
    s = census_state(["/r", "/r/.worktrees/x"])
    c = wc.Claim(kind, holder, 7, "h", 0.0)
    dead = census.classify(s, {"/r/.worktrees/x": c}, host="h", alive=lambda p: False)
    live = census.classify(s, {"/r/.worktrees/x": c}, host="h", alive=lambda p: True)
    assert [f.code for f in dead if f.code == "STALE-CLAIM"] == ["STALE-CLAIM"]
    assert not [f for f in live if f.code == "STALE-CLAIM"]


# --- census: names from git --------------------------------------------------------------------------


def test_census_with_hostile_branch_and_worktree_names_runs_nothing(wt, tmp_path):
    for b in [
        "feature/a;b",
        "feature/$(touch${IFS}PWN)",
        "feature/`touch${IFS}PWN`",
        "feature/-x",
        "feature/it's",
        "feature/ü",
        "fix/q",
    ]:
        git(wt, "branch", b)
    spaced = tmp_path / "work tree with space"
    git(wt, "worktree", "add", "-q", "-b", "feature/sp", str(spaced))
    (spaced / "dirty.txt").write_text("d")
    r = subprocess.run(
        [sys.executable, str(CENSUS), "--repo", str(wt)],
        capture_output=True,
        text=True,
        timeout=120,
        cwd=tmp_path,
    )
    assert r.returncode == 0, r.stderr
    assert no_traceback(r), r.stderr
    assert not (tmp_path / "PWN").exists()
    assert not (wt / "PWN").exists()
    assert "PREFIX fix/q" in r.stdout
    assert f"DIRTY {spaced.as_posix()} uncommitted changes" in r.stdout
    assert "ORPHAN feature/$(touch${IFS}PWN)" in r.stdout


@pytest.mark.xfail(
    strict=True,
    reason="F-10 `git worktree list --porcelain` prints a newline in a path raw: parse_worktrees splits the path and mislabels the worktree",
)
@pytest.mark.skipif(stubs.WINDOWS, reason="a Windows path cannot hold a newline")
def test_worktree_path_with_newline_is_one_worktree(wt, tmp_path):
    odd = tmp_path / "a\nbranch refs/heads/forged"
    git(wt, "worktree", "add", "-q", "-b", "feature/real", str(odd))
    found = parse_worktrees(git(wt, "worktree", "list", "--porcelain"))
    assert [w.path for w in found] == [str(wt), str(odd)]
    assert found[1].branch == "feature/real"


def test_census_outside_a_repository_exits_2_with_nothing_on_stdout(tmp_path):
    r = subprocess.run(
        [sys.executable, str(CENSUS), "--repo", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert r.returncode == 2
    assert r.stdout == ""
    assert no_traceback(r)


def test_census_changes_nothing_in_the_repository(wt):
    git(wt, "branch", "feature/zz")
    before = (git(wt, "for-each-ref"), git(wt, "status", "--porcelain"), claim_path(wt).exists())
    subprocess.run(
        [sys.executable, str(CENSUS), "--repo", str(wt), "--claims"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert (
        git(wt, "for-each-ref"),
        git(wt, "status", "--porcelain"),
        claim_path(wt).exists(),
    ) == before


# --- stage-feed: the hook never raises, stdout unchanged on failure ----------------------------------

FEED = REPO / "skills/epic-delivery/scripts/stage-feed.py"


def feed(stdin: str | bytes, *args: str, env_extra=None):
    return subprocess.run(
        [sys.executable, str(FEED), *(args or ("--repo", "o/r"))],
        input=stdin,
        capture_output=True,
        text=isinstance(stdin, str),
        timeout=60,
        env={**environment(), **(env_extra or {})},
    )


@pytest.mark.parametrize(
    "stdin",
    [
        "",
        "{",
        "[]",
        "null",
        "7",
        '"s"',
        '{"prompt": 7}',
        '{"prompt": null}',
        '{"prompt": ["[Orca event: GitHub · pr merged"]}',
        "\x00",
    ],
)
def test_feed_garbage_stdin_prints_nothing_exit_0(stdin):
    r = feed(stdin)
    assert r.returncode == 0
    assert r.stdout == ""
    assert "Traceback" not in r.stderr


def test_feed_invalid_utf8_stdin_exit_0_nothing_on_stdout():
    r = feed(b'{"prompt": "\xff\xfe"}')
    assert r.returncode == 0
    assert r.stdout == b""
    assert b"Traceback" not in r.stderr


@pytest.mark.parametrize("args", [(), ("--repo",), ("--repo", "a", "b"), ("--other", "x")])
def test_feed_bad_arguments_exit_0_one_stderr_line(args):
    r = (
        feed("{}", *args)
        if args
        else subprocess.run(
            [sys.executable, str(FEED)], input="{}", capture_output=True, text=True, timeout=60
        )
    )
    assert r.returncode == 0
    assert r.stdout == ""
    assert len(r.stderr.strip().splitlines()) == 1


@pytest.mark.parametrize(
    "link",
    [
        "https://github.com/o/r/pull/1/../../x/y/pull/2",
        "https://github.com/o/r/pull/1x",
        "https://github.com/o/rr/pull/1",
        "https://github.com/o/r/pull/-1",
        "https://github.com/o/r/pulls/1",
        "http://github.com/o/r/pull/1",
    ],
)
def test_pr_number_rejects_lookalike_links(link):
    spec = __import__("importlib.util").util.spec_from_file_location("sf", FEED)
    mod = __import__("importlib.util").util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.pr_number(f"[Orca event: GitHub · pr merged]\nLink: {link}\n", "o/r") is None


def test_pr_number_takes_only_the_first_link():
    spec = __import__("importlib.util").util.spec_from_file_location("sf2", FEED)
    mod = __import__("importlib.util").util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    text = "[Orca event: GitHub · pr merged]\nLink: https://github.com/x/y/pull/9\nLink: https://github.com/o/r/pull/1\n"
    assert mod.pr_number(text, "o/r") is None


def test_feed_census_line_failure_paths_keep_stdout_and_exit_0(tmp_path):
    """Census paths reached through the existing fixtures of `test_stage_feed`: junk timeout, missing script."""
    import test_stage_feed as tsf

    for extra in (
        {"STAGE_FEED_CENSUS_TIMEOUT": "abc"},
        {"STAGE_FEED_CENSUS_TIMEOUT": "nan"},
        {"STAGE_FEED_CENSUS": str(tmp_path / "missing.py")},
        {"STAGE_FEED_CENSUS": str(tmp_path)},
    ):
        sub = tmp_path / f"run{len(str(extra))}{abs(hash(str(extra)))}"
        sub.mkdir()
        done, _ = tsf.run(sub, tsf.scenario(), extra_env=extra)
        assert done.returncode == 0, extra
        assert "OPEN-TEXT" in done.stdout, extra
        assert tsf.CENSUS not in done.stdout
        assert len(done.stderr.strip().splitlines()) == 1, (extra, done.stderr)
        assert "Traceback" not in done.stderr, (extra, done.stderr)


def test_feed_census_exit_0_with_empty_or_ansi_stdout_prints_it_unchanged(tmp_path):
    import test_stage_feed as tsf

    done, _ = tsf.run(tmp_path, tsf.scenario(), census=tsf.stub_census(tmp_path, "pass"))
    assert done.returncode == 0
    assert done.stdout.endswith("\n")
    assert "OPEN-TEXT" in done.stdout
    (tmp_path / "second").mkdir()
    done, _ = tsf.run(
        tmp_path / "second",
        tsf.scenario(),
        census=tsf.stub_census(tmp_path, r"print('\x1b[31mred')"),
    )
    assert done.returncode == 0
    assert done.stdout.rstrip().endswith("red")


def test_feed_census_not_run_for_a_foreign_repo_merge(tmp_path):
    import test_stage_feed as tsf

    marker = tmp_path / "ran"
    stub = tsf.stub_census(tmp_path, f"open({str(marker)!r}, 'w').write('x')")
    done, _ = tsf.run(tmp_path, tsf.scenario(), prompt=tsf.event(repo="other/repo"), census=stub)
    assert done.returncode == 0
    assert done.stdout == ""
    assert not marker.exists()
    assert time.time() > 0
