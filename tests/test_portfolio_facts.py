"""The portfolio-review fixture replays into a repository at commit f6274ee9 (epic-portfolio-review D-1)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

INPUT = Path(__file__).parent / "scenarios/meaningfy-building/epic-portfolio-review/review-f6274ee9/input"


def git(repo, *args):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True,
                          env={"GIT_OPTIONAL_LOCKS": "0", "PATH": "/usr/bin:/bin"})
    return done.stdout.strip()


def replay_into(folder):
    """Copy the fixture into `folder`, run replay.py there and return the finished process."""
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("replay.py", "history.json"):
        shutil.copy(INPUT / name, folder / name)
    return subprocess.run([sys.executable, str(folder / "replay.py")], cwd=folder, capture_output=True, text=True)


def test_replay_builds_the_history(tmp_path):
    done = replay_into(tmp_path)
    assert done.returncode == 0, done.stderr
    history = json.loads((tmp_path / "history.json").read_text(encoding="utf-8"))["commits"]
    repo = tmp_path / "repo"
    assert int(git(repo, "rev-list", "--count", "HEAD")) == len(history)
    assert git(repo, "log", "--format=%aI", "--reverse").splitlines() == [c["date"] for c in history]
    assert (repo / "openspec/changes/control-clean/proposal.md").is_file()
    assert git(repo, "status", "--porcelain") == ""
    assert (tmp_path / "repo.head").read_text() == git(repo, "rev-parse", "HEAD") + "\n"


def test_replay_is_reproducible(tmp_path):
    assert replay_into(tmp_path / "a").returncode == 0
    assert replay_into(tmp_path / "b").returncode == 0
    assert (tmp_path / "a/repo.head").read_text() == (tmp_path / "b/repo.head").read_text()


def test_replay_refuses_an_existing_repo(tmp_path):
    (tmp_path / "repo").mkdir()
    for name in ("replay.py", "history.json"):
        shutil.copy(INPUT / name, tmp_path / name)
    done = subprocess.run([sys.executable, str(tmp_path / "replay.py")], cwd=tmp_path, capture_output=True, text=True)
    assert done.returncode == 1 and done.stderr
    assert sorted(p.name for p in tmp_path.iterdir()) == ["history.json", "replay.py", "repo"]
    assert list((tmp_path / "repo").iterdir()) == []


# --- adversary cases (tester, stage 1) ---

def history_folder(folder, commits):
    """A folder holding replay.py and a history.json of the given commits."""
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(INPUT / "replay.py", folder / "replay.py")
    (folder / "history.json").write_text(json.dumps({"commits": commits}), encoding="utf-8")
    return folder


COMMIT = {"date": "2026-06-01T00:00:00+01:00", "message": "m", "files": {"a.txt": "a"}}


def run_replay(folder, cwd):
    return subprocess.run([sys.executable, str(folder / "replay.py")], cwd=cwd, capture_output=True, text=True)


def test_replay_run_from_another_cwd_writes_beside_the_script(tmp_path):
    folder, elsewhere = tmp_path / "f", tmp_path / "elsewhere"
    elsewhere.mkdir()
    history_folder(folder, [COMMIT])
    assert run_replay(folder, elsewhere).returncode == 0
    assert (folder / "repo/a.txt").is_file() and (folder / "repo.head").is_file()
    assert list(elsewhere.iterdir()) == []


def test_replay_without_history_fails_and_creates_nothing(tmp_path):
    folder = history_folder(tmp_path / "f", [COMMIT])
    (folder / "history.json").unlink()
    assert run_replay(folder, folder).returncode != 0
    assert sorted(p.name for p in folder.iterdir()) == ["replay.py"]


def test_replay_overwrites_a_stale_repo_head_when_repo_is_absent(tmp_path):
    folder = history_folder(tmp_path / "f", [COMMIT])
    (folder / "repo.head").write_text("stale\n")
    assert run_replay(folder, folder).returncode == 0
    assert (folder / "repo.head").read_text() == git(folder / "repo", "rev-parse", "HEAD") + "\n"


def test_replay_of_an_empty_commit_list_fails_without_a_repo_head(tmp_path):
    folder = history_folder(tmp_path / "f", [])
    assert run_replay(folder, folder).returncode != 0
    assert not (folder / "repo.head").exists()


def test_a_files_path_cannot_escape_repo(tmp_path):
    """Finding when red: replay.py writes `../` paths outside repo/ (trusted file, but unchecked)."""
    folder = history_folder(tmp_path / "f", [{**COMMIT, "files": {"../escaped.txt": "x"}}])
    run_replay(folder, folder)
    assert not (folder / "escaped.txt").exists()


# --- fixer pass 1 (review findings) ---

def head_of(folder, env=None):
    done = subprocess.run([sys.executable, str(folder / "replay.py")], cwd=folder, capture_output=True, text=True, env=env)
    assert done.returncode == 0, done.stderr
    return (folder / "repo.head").read_text()


def test_replay_hashes_ignore_the_callers_git_configuration(tmp_path):
    clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    config = tmp_path / "gitconfig"
    config.write_text("[core]\n\tautocrlf = true\n[commit]\n\tgpgsign = true\n[user]\n\tname = other\n")
    dirty = {**clean, "GIT_CONFIG_GLOBAL": str(config), "GIT_AUTHOR_NAME": "other", "GIT_COMMITTER_EMAIL": "o@o"}
    one = head_of(history_folder(tmp_path / "a", [{**COMMIT, "files": {"a.txt": "a\nb\n"}}]), clean)
    two = head_of(history_folder(tmp_path / "b", [{**COMMIT, "files": {"a.txt": "a\nb\n"}}]), dirty)
    assert one == two


def test_an_escaping_path_exits_1_and_writes_nothing(tmp_path):
    for name, bad in (("rel", "../escaped.txt"), ("abs", "/tmp/escaped-by-replay.txt")):
        folder = history_folder(tmp_path / name, [COMMIT, {**COMMIT, "files": {bad: "x"}}])
        done = run_replay(folder, folder)
        assert done.returncode == 1 and done.stderr
        assert sorted(p.name for p in folder.iterdir()) == ["history.json", "replay.py"]


def test_a_dangling_symlink_repo_exits_1_without_a_traceback(tmp_path):
    folder = history_folder(tmp_path / "f", [COMMIT])
    (folder / "repo").symlink_to(tmp_path / "nowhere")
    done = run_replay(folder, folder)
    assert done.returncode == 1 and "Traceback" not in done.stderr and done.stderr
    assert not (folder / "repo.head").exists()
