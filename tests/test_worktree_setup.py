"""Task 6.2 (branch-discipline BD 4.2): worktree-setup.sh prepares a fresh worktree.

Real git in a temporary main checkout with one linked worktree. The user's global git config is
ignored so a `core.hooksPath` of the machine never leaks in.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.config_resolver import environment

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "skills"
    / "meaningfy-git-workflow"
    / "scripts"
    / "worktree-setup.sh"
)
MARKER = "# skillery: roadmap merge hook"
HOOKS = ("pre-merge-commit", "post-merge", "pre-commit")
HOOK_SCRIPT = "skills/meaningfy-git-workflow/scripts/roadmap-merge-hook.sh"
DRIVER = "skills/meaningfy-git-workflow/scripts/roadmap-merge-driver.sh"


def env() -> dict:
    return {**environment(), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=env())
    assert result.returncode == 0, f"git {' '.join(args)}: {result.stdout}{result.stderr}"
    return result.stdout.strip()


def setup(worktree: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["sh", str(SCRIPT)], cwd=worktree, capture_output=True, text=True, env=env()
    )


@pytest.fixture
def checkout(tmp_path):
    main = tmp_path / "main"
    main.mkdir()
    git(main, "init", "-q", "-b", "develop")
    git(main, "config", "user.email", "t@example.org")
    git(main, "config", "user.name", "t")
    (main / "README").write_text("x\n")
    git(main, "add", "README")
    git(main, "commit", "-q", "-m", "init")
    wt = tmp_path / "wt"
    git(main, "worktree", "add", "-q", "-b", "feature/x", str(wt))
    return main, wt


def with_venv(main: Path) -> None:
    (main / ".venv").mkdir()
    (main / "node_modules").mkdir()


def hooks_dir(main: Path) -> Path:
    return main / ".git" / "hooks"


def test_a_new_worktree_is_linked_and_configured(checkout):
    main, wt = checkout
    with_venv(main)
    result = setup(wt)
    assert result.returncode == 0, result.stderr
    assert (wt / ".venv").is_symlink()
    assert (wt / ".venv").resolve() == (main / ".venv").resolve()
    assert (wt / "node_modules").resolve() == (main / "node_modules").resolve()
    driver = git(wt, "config", "--get", "merge.roadmap.driver")
    assert DRIVER in driver
    assert driver.endswith("%O %A %B")
    for name in HOOKS:
        hook = hooks_dir(main) / name
        text = hook.read_text()
        assert MARKER in text
        assert f'exec "$script" {name} "$@"' in text
        assert HOOK_SCRIPT in text
        assert os.access(hook, os.X_OK)


def test_a_second_run_changes_nothing(checkout):
    main, wt = checkout
    with_venv(main)
    assert setup(wt).returncode == 0
    watched = [hooks_dir(main) / n for n in HOOKS] + [wt / ".venv", wt / "node_modules"]
    before = {
        p: (p.lstat().st_mtime_ns, os.readlink(p) if p.is_symlink() else p.read_text())
        for p in watched
    }
    config_before = (main / ".git" / "config").read_text()
    again = setup(wt)
    assert again.returncode == 0, again.stderr
    after = {
        p: (p.lstat().st_mtime_ns, os.readlink(p) if p.is_symlink() else p.read_text())
        for p in watched
    }
    assert after == before
    assert (main / ".git" / "config").read_text() == config_before


def test_no_main_venv_stops_with_exit_one(checkout):
    main, wt = checkout
    result = setup(wt)
    assert result.returncode == 1
    assert "make install" in result.stderr
    assert not (wt / ".venv").exists()
    assert not (wt / "node_modules").exists()
    assert not (hooks_dir(main) / "post-merge").exists()


def test_a_foreign_hook_is_left_untouched(checkout):
    main, wt = checkout
    with_venv(main)
    hooks_dir(main).mkdir(exist_ok=True)
    foreign = hooks_dir(main) / "pre-commit"
    foreign.write_text("#!/bin/sh\necho mine\n")
    result = setup(wt)
    assert result.returncode == 0, result.stderr
    assert foreign.read_text() == "#!/bin/sh\necho mine\n"
    assert f'{HOOK_SCRIPT}" pre-commit' in result.stdout
    assert MARKER in (hooks_dir(main) / "post-merge").read_text()


def test_an_existing_real_directory_is_not_replaced(checkout):
    main, wt = checkout
    with_venv(main)
    (wt / "node_modules").mkdir()
    (wt / "node_modules" / "keep").write_text("k")
    assert setup(wt).returncode == 0
    assert not (wt / "node_modules").is_symlink()
    assert (wt / "node_modules" / "keep").read_text() == "k"


def test_run_in_the_main_checkout_links_nothing(checkout):
    main, _ = checkout
    with_venv(main)
    result = subprocess.run(
        ["sh", str(SCRIPT)], cwd=main, capture_output=True, text=True, env=env()
    )
    assert result.returncode == 0, result.stderr
    assert not (main / ".venv").is_symlink()
    assert MARKER in (hooks_dir(main) / "pre-merge-commit").read_text()


def test_a_configured_hooks_path_is_honoured(checkout):
    main, wt = checkout
    with_venv(main)
    git(main, "config", "core.hooksPath", ".githooks")
    assert setup(wt).returncode == 0
    assert MARKER in (wt / ".githooks" / "post-merge").read_text()
    assert not (hooks_dir(main) / "post-merge").exists()


# --- task 6.3: the Makefile target, the merge attributes and the three roadmap scenarios -----------

REPO = Path(__file__).resolve().parent.parent
HTML = "docs/development/roadmap.html"
STUB = """\
import pathlib
import sys

texts = [p.read_text() for p in sorted(pathlib.Path("inputs").glob("*.txt"))]
if any("FAIL" in t for t in texts):
    sys.stderr.write("generator error: boom\\n")
    raise SystemExit(1)
body = "".join(texts)
pathlib.Path("docs/development").mkdir(parents=True, exist_ok=True)
pathlib.Path("docs/development/roadmap.html").write_text("html:" + body)
"""


def put(repo: Path, rel: str, text: str) -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def commit(repo: Path, message: str, regenerate: bool = False) -> None:
    if regenerate:
        subprocess.run(["python3", "-m", "tools.roadmap"], cwd=repo, check=True)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def merge(repo: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "merge", "--no-edit", "develop"],
        cwd=repo,
        capture_output=True,
        text=True,
        env=env(),
    )


@pytest.fixture
def roadmap_repo(tmp_path):
    """A main checkout with the real attributes and scripts and a stub generator; setup not yet run."""
    root = tmp_path / "rr"
    root.mkdir()
    git(root, "init", "-q", "-b", "develop")
    for key, value in (
        ("user.email", "t@example.org"),
        ("user.name", "t"),
        ("commit.gpgsign", "false"),
    ):
        git(root, "config", key, value)
    shutil.copy(REPO / ".gitattributes", root / ".gitattributes")
    scripts = root / "skills" / "meaningfy-git-workflow" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("roadmap-merge-driver.sh", "roadmap-merge-hook.sh"):
        shutil.copy(SCRIPT.parent / name, scripts / name)
        (scripts / name).chmod(0o755)
    put(root, "tools/roadmap/__main__.py", STUB)
    put(root, "inputs/a.txt", "a\n")
    commit(root, "base", regenerate=True)
    (root / ".venv").mkdir()
    return root


def diverge(repo: Path, develop_input: str = "b\n") -> None:
    git(repo, "checkout", "-q", "-b", "feature/y")
    put(repo, "inputs/c.txt", "c\n")
    commit(repo, "feature input", regenerate=True)
    git(repo, "checkout", "-q", "develop")
    put(repo, "inputs/b.txt", develop_input)
    commit(repo, "develop input", regenerate="FAIL" not in develop_input)
    git(repo, "checkout", "-q", "feature/y")


def test_the_attributes_name_the_page():
    lines = (REPO / ".gitattributes").read_text().splitlines()
    assert f"{HTML} merge=roadmap" in lines


def test_make_worktree_setup_runs_the_script():
    out = subprocess.run(["make", "-n", "worktree-setup"], cwd=REPO, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert "skills/meaningfy-git-workflow/scripts/worktree-setup.sh" in out.stdout


def test_setup_gives_a_fresh_worktree_what_make_roadmap_needs(checkout):
    main, wt = checkout
    with_venv(main)
    (main / ".venv" / "bin").mkdir()
    (main / ".venv" / "bin" / "activate").write_text("")
    assert setup(wt).returncode == 0
    assert (wt / ".venv" / "bin" / "activate").exists()
    assert git(wt, "config", "--get", "merge.roadmap.driver")


def test_two_epics_change_the_roadmap_and_the_merge_is_clean(roadmap_repo):
    repo = roadmap_repo
    assert setup(repo).returncode == 0
    diverge(repo)
    result = merge(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert git(repo, "status", "--porcelain") == ""
    assert (repo / HTML).read_text() == "html:a\nb\nc\n"
    assert len(git(repo, "rev-list", "--parents", "-n1", "HEAD").split()) == 3


def test_the_generator_fails_and_no_merge_commit_is_made(roadmap_repo):
    repo = roadmap_repo
    assert setup(repo).returncode == 0
    diverge(repo, develop_input="FAIL\n")
    before = git(repo, "rev-parse", "HEAD")
    result = merge(repo)
    assert result.returncode != 0
    assert "generator error: boom" in result.stdout + result.stderr
    assert git(repo, "rev-parse", "HEAD") == before


def test_the_driver_is_not_installed_and_the_merge_conflicts(roadmap_repo):
    repo = roadmap_repo
    diverge(repo)
    result = merge(repo)
    assert result.returncode != 0
    assert "CONFLICT" in result.stdout
