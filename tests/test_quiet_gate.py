"""skills/epic-delivery/scripts/quiet-gate.sh: the verdict line, the failure excerpt, INV-2's sha and INV-4's line cap.

Each case runs the wrapper in a throwaway git repository, so the sha and the dirty marker are real.
"""

import pathlib
import re
import subprocess

import pytest

import stubs
from tests.config_resolver import environment

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "epic-delivery" / "scripts" / "quiet-gate.sh"


def _git(repo, *args):
    cmd = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / "a.txt").write_text("a")
    _git(tmp_path, "add", "a.txt")
    _git(tmp_path, "commit", "-q", "-m", "init")
    return tmp_path


def _run(repo, log, *cmd, timeout=None):
    env = {**environment(), "PATH": stubs.path_with()}
    env.pop("QUIET_GATE_TIMEOUT", None)
    if timeout is not None:
        env["QUIET_GATE_TIMEOUT"] = str(timeout)
    return subprocess.run(
        [stubs.BASH, str(SCRIPT), str(log), *cmd], cwd=repo, env=env, capture_output=True
    )


def _sha(repo):
    return _git(repo, "rev-parse", "--short=7", "HEAD")


def test_pass_prints_one_line_and_logs_everything(repo):
    log = repo / ".gates" / "s1.log"
    r = _run(repo, log, "bash", "-c", "echo hello; echo oops >&2")
    assert r.returncode == 0
    assert r.stdout.decode() == f"PASS bash -c echo hello; echo oops >&2 @{_sha(repo)} log:{log}\n"
    assert r.stderr == b""
    assert set(log.read_text().split()) == {"hello", "oops"}


def test_fail_mirrors_exit_code_and_lists_failure_lines(repo):
    log = repo / "g.log"
    script = "echo ok; echo 'FAILED test_x'; echo fine; echo 'AssertionError: no'; exit 3"
    r = _run(repo, log, "bash", "-c", script)
    assert r.returncode == 3
    lines = r.stdout.decode().splitlines()
    assert lines[0].startswith("FAIL bash -c ")
    assert lines[0].endswith(f"@{_sha(repo)} log:{log}")
    assert lines[1:] == ["FAILED test_x", "AssertionError: no"]


def test_fail_without_keyword_prints_last_20_lines(repo):
    r = _run(repo, repo / "g.log", "bash", "-c", "seq 1 100; exit 1")
    assert r.returncode == 1
    assert r.stdout.decode().splitlines()[1:] == [str(n) for n in range(81, 101)]


def test_fail_keeps_first_20_matches(repo):
    r = _run(
        repo, repo / "g.log", "bash", "-c", 'for i in $(seq 1 50); do echo "FAIL $i"; done; exit 1'
    )
    assert r.stdout.decode().splitlines()[1:] == [f"FAIL {n}" for n in range(1, 21)]


def test_dirty_tree_marks_the_sha(repo):
    (repo / "a.txt").write_text("changed")
    r = _run(repo, repo / "g.log", "true")
    assert f"@{_sha(repo)}+dirty " in r.stdout.decode()


def test_gates_dir_log_does_not_make_the_tree_dirty(repo):
    (repo / ".gitignore").write_text(".gates/\n")
    _git(repo, "add", ".gitignore")
    _git(repo, "commit", "-q", "-m", "ignore")
    r = _run(repo, repo / ".gates" / "g.log", "true")
    assert f"@{_sha(repo)} " in r.stdout.decode()


def test_timeout_is_a_fail_verdict(repo):
    r = _run(repo, repo / "g.log", "sleep", "30", timeout=1)
    assert r.returncode == 124
    first = r.stdout.decode().splitlines()[0]
    assert first.startswith("FAIL sleep 30 @")
    assert first.endswith("timeout")


def test_timeout_that_ignores_term_is_still_a_timeout(repo):
    r = _run(repo, repo / "g.log", "bash", "-c", "trap '' TERM; sleep 100", timeout=1)
    assert r.returncode in (124, 137)
    assert r.stdout.decode().splitlines()[0].endswith("timeout")


def test_log_is_overwritten(repo):
    log = repo / "g.log"
    _run(repo, log, "echo", "first")
    _run(repo, log, "echo", "second")
    assert log.read_text() == "second\n"


def test_missing_log_dir_is_created_and_verdict_prints(repo):
    log = repo / "deep" / "er" / "g.log"
    r = _run(repo, log, "true")
    assert r.stdout.decode().startswith("PASS true @")
    assert log.exists()


def test_usage_error(repo):
    r = subprocess.run([stubs.BASH, str(SCRIPT), "only-a-log"], cwd=repo, capture_output=True)
    assert r.returncode == 2


# INV-4: whatever the command prints, the caller sees at most 25 lines.
INV4_CASES = {
    "forty-thousand-lines": "seq 1 40000",
    "forty-thousand-failures": 'for i in $(seq 1 40000); do echo "FAILED $i"; done',
    "binary-bytes": "head -c 200000 /dev/urandom",
    "binary-with-keyword": "head -c 100000 /dev/urandom; echo FAILED; head -c 100000 /dev/urandom",
    "no-keyword-match": "yes 'all quiet here' | head -n 5000",
    "one-huge-line": "head -c 500000 /dev/zero | tr '\\0' x",
    "empty-output": "true",
    "stderr-only": "seq 1 30000 >&2",
}


@pytest.mark.parametrize("name", INV4_CASES)
@pytest.mark.parametrize("exit_code", [0, 1])
def test_inv4_output_stays_within_25_lines(repo, name, exit_code):
    log = repo / ".gates" / "g.log"
    r = _run(repo, log, "bash", "-c", f"{INV4_CASES[name]}; exit {exit_code}")
    assert r.returncode == exit_code
    assert len((r.stdout + r.stderr).split(b"\n")) - 1 <= 25
    assert re.match(rb"(PASS|FAIL) ", r.stdout)
    assert log.stat().st_size > 0 or name == "empty-output"


@pytest.mark.parametrize("exit_code", [0, 1])
@pytest.mark.parametrize("shape", ["multi-line", "5000-chars"])
def test_inv4_arguments_cannot_widen_the_verdict(repo, shape, exit_code):
    body = "echo a\n" * 40 if shape == "multi-line" else "echo " + "x" * 5000
    r = _run(repo, repo / ".gates" / "g.log", "bash", "-c", f"{body}\nexit {exit_code}")
    out = r.stdout.decode()
    assert len(out.split("\n")) - 1 <= 25
    # The log path is the test's tmp dir, not an argument; it is longer under pytest-xdist.
    assert len(out.splitlines()[0].split(" log:")[0]) <= 300
