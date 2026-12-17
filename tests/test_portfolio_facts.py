"""The portfolio-review fixture replays into a repository at commit f6274ee9 (epic-portfolio-review D-1)."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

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


def tree_digest(root):
    """One digest of every file under root, `.git` included."""
    digest = hashlib.sha256()
    for path in sorted(p for p in Path(root).rglob("*") if p.is_file()):
        digest.update(str(path.relative_to(root)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


# --- the entrypoint, end to end on the fixture (epic-portfolio-review D-2, INV-1, INV-2) ---

FACTS = Path(__file__).parent.parent / "skills/epic-portfolio-review/scripts/portfolio_facts.py"


def facts(*args, env=None):
    return subprocess.run([sys.executable, str(FACTS), *args], capture_output=True, text=True,
                          env={**os.environ, **(env or {})})


@pytest.fixture(scope="module")
def fixture_repo(tmp_path_factory):
    folder = tmp_path_factory.mktemp("facts")
    assert replay_into(folder).returncode == 0
    return folder / "repo"


def test_no_spine_exits_2(tmp_path):
    done = facts("--repo", str(tmp_path))
    assert done.returncode == 2 and "openspec/changes" in done.stderr and done.stdout == ""
    assert facts("--no-such-flag").returncode == 2


def test_two_runs_are_byte_equal(fixture_repo):
    for extra in ([], ["--json"]):
        one, two = facts("--repo", str(fixture_repo), *extra), facts("--repo", str(fixture_repo), *extra)
        assert one.returncode == 0 and one.stdout == two.stdout and one.stdout
    assert "# Portfolio facts" in facts("--repo", str(fixture_repo)).stdout
    ids = [c["id"] for c in json.loads(facts("--repo", str(fixture_repo), "--json").stdout)["changes"]]
    assert ids == sorted(ids) and "evidence-scope" in ids


def test_runs_are_read_only(fixture_repo):
    before = tree_digest(fixture_repo)
    facts("--repo", str(fixture_repo))
    facts("--repo", str(fixture_repo), "--json")
    assert tree_digest(fixture_repo) == before


def skipped(done):
    """The check ids and reasons under *Skipped* of a Markdown report."""
    block = done.stdout.split("## Skipped")[1].split("Trace lines")[0]
    return [line[2:] for line in block.splitlines() if line.startswith("- ")]


def test_a_copy_without_git_lists_its_skips_and_stays_read_only(fixture_repo, tmp_path):
    copy = tmp_path / "nogit"
    shutil.copytree(fixture_repo, copy, ignore=shutil.ignore_patterns(".git"))
    before = tree_digest(copy)
    done = facts("--repo", str(copy))
    assert done.returncode == 0 and tree_digest(copy) == before
    assert [s.split(":")[0] for s in skipped(done)] == ["PF-2", "PF-3", "PF-4", "PF-5"]
    assert "no git repository" in skipped(done)[1] and str(tmp_path) not in done.stdout
    assert "PF-1" in done.stdout and "PF-6" in done.stdout  # the checks that need no git still flag


def test_a_copy_without_a_roadmap_or_a_yaml_reader_lists_its_skips(fixture_repo, tmp_path):
    copy = tmp_path / "noroadmap"
    shutil.copytree(fixture_repo, copy)
    (copy / "openspec/roadmap.yaml").unlink()
    git(copy, "add", "-A")  # a tracked deletion is a change of the copy, not of the run
    before = tree_digest(copy)
    done = facts("--repo", str(copy))
    assert done.returncode == 0 and tree_digest(copy) == before
    assert "PF-5: no openspec/roadmap.yaml" in skipped(done)
    hidden = tmp_path / "hide"
    (hidden / "yaml").mkdir(parents=True)
    (hidden / "yaml/__init__.py").write_text("raise ImportError('hidden')\n")
    done = facts("--repo", str(fixture_repo), env={"PYTHONPATH": str(hidden)})
    assert done.returncode == 0 and any(s.startswith("PF-5: no yaml reader") for s in skipped(done))


def test_a_hidden_roadmap_package_lists_the_position_skip(fixture_repo, tmp_path):
    hidden = tmp_path / "hide"
    (hidden / "skillery_roadmap").mkdir(parents=True)
    (hidden / "skillery_roadmap/__init__.py").write_text("raise ImportError('hidden')\n")
    done = facts("--repo", str(fixture_repo), env={"PYTHONPATH": str(hidden)})
    assert done.returncode == 0 and any(s.startswith("position: skillery_roadmap") for s in skipped(done))


def test_a_dangling_symlink_repo_exits_1_without_a_traceback(tmp_path):
    folder = history_folder(tmp_path / "f", [COMMIT])
    (folder / "repo").symlink_to(tmp_path / "nowhere")
    done = run_replay(folder, folder)
    assert done.returncode == 1 and "Traceback" not in done.stderr and done.stderr
    assert not (folder / "repo.head").exists()
