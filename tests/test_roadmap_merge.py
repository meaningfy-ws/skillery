"""INV-4 (branch-discipline): after a local merge the roadmap pages equal the generator's output.

Real git in a temporary repository. The driver and the hook are installed by hand (task 6.2 owns the
setup script). The generator is a stub `tools/roadmap/__main__.py` in the temporary repository that
renders both pages from `inputs/*.txt`; the real generator needs the whole repository.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "meaningfy-git-workflow" / "scripts"
MD = "docs/development/roadmap.md"
HTML = "docs/development/roadmap.html"

STUB = '''\
import pathlib
import sys

texts = [p.read_text() for p in sorted(pathlib.Path("inputs").glob("*.txt"))]
if any("FAIL" in t for t in texts):
    sys.stderr.write("generator error: boom\\n")
    raise SystemExit(1)
body = "".join(texts)
pathlib.Path("docs/development").mkdir(parents=True, exist_ok=True)
pathlib.Path("docs/development/roadmap.md").write_text("md:" + body)
pathlib.Path("docs/development/roadmap.html").write_text("html:" + body)
'''


HOOK_SCRIPT = "skills/meaningfy-git-workflow/scripts/roadmap-merge-hook.sh"
HOOKS = ("pre-merge-commit", "post-merge", "pre-commit")
MARKER = "# skillery: roadmap merge hook"


def hook_wrapper(name: str) -> str:
    """The installed hook text (D-25); task 6.2's setup script writes the same text."""
    return (
        "#!/bin/sh\n"
        f"{MARKER}\n"
        f'script="$(git rev-parse --show-toplevel)/{HOOK_SCRIPT}"\n'
        '[ -x "$script" ] || exit 0\n'
        f'exec "$script" {name} "$@"\n'
    )


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {result.stdout}{result.stderr}")
    return result


def regenerate(repo: Path) -> None:
    subprocess.run(["python3", "-m", "tools.roadmap"], cwd=repo, check=True)


def write(repo: Path, rel: str, text: str) -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def commit_all(repo: Path, message: str) -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def regenerated_commit(repo: Path, rel: str, text: str, message: str) -> None:
    write(repo, rel, text)
    regenerate(repo)
    commit_all(repo, message)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "develop")
    git(root, "config", "user.email", "t@example.org")
    git(root, "config", "user.name", "t")
    git(root, "config", "commit.gpgsign", "false")
    git(root, "config", "merge.roadmap.name", "keep the current roadmap pages")
    git(root, "config", "merge.roadmap.driver", f"sh {SCRIPTS / 'roadmap-merge-driver.sh'} %O %A %B")
    write(root, ".gitattributes", f"{MD} merge=roadmap\n{HTML} merge=roadmap\n")
    write(root, "tools/roadmap/__main__.py", STUB)
    script = root / HOOK_SCRIPT
    script.parent.mkdir(parents=True)
    shutil.copy(SCRIPTS / "roadmap-merge-hook.sh", script)
    script.chmod(0o755)
    for name in HOOKS:
        hook = root / ".git" / "hooks" / name
        hook.write_text(hook_wrapper(name))
        hook.chmod(0o755)
    write(root, "inputs/a.txt", "a\n")
    write(root, "shared.txt", "base\n")
    regenerate(root)
    commit_all(root, "base")
    return root


def assert_fresh(repo: Path) -> None:
    """The pages held by HEAD equal the generator's output on the merged inputs."""
    committed = {rel: git(repo, "show", f"HEAD:{rel}").stdout for rel in (MD, HTML)}
    regenerate(repo)
    assert {rel: (repo / rel).read_text() for rel in (MD, HTML)} == committed


def parents(repo: Path) -> int:
    return len(git(repo, "rev-list", "--parents", "-n1", "HEAD").stdout.split()) - 1


def test_merge_of_two_regenerated_branches_has_no_conflict_and_fresh_pages(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "feature/y")
    regenerated_commit(repo, "inputs/c.txt", "c\n", "feature input")
    git(repo, "checkout", "-q", "develop")
    regenerated_commit(repo, "inputs/b.txt", "b\n", "develop input")
    git(repo, "checkout", "-q", "feature/y")

    git(repo, "merge", "--no-edit", "develop")

    assert parents(repo) == 2
    assert git(repo, "status", "--porcelain").stdout == ""
    assert (repo / MD).read_text() == "md:a\nb\nc\n"
    assert_fresh(repo)


def test_fast_forward_is_left_alone(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "feature/y")
    git(repo, "checkout", "-q", "develop")
    regenerated_commit(repo, "inputs/b.txt", "b\n", "develop input")
    tip = git(repo, "rev-parse", "HEAD").stdout
    git(repo, "checkout", "-q", "feature/y")

    git(repo, "merge", "--no-edit", "develop")

    assert git(repo, "rev-parse", "HEAD").stdout == tip
    assert parents(repo) == 1


def test_hand_resolved_merge_regenerates_on_the_concluding_commit(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "feature/y")
    write(repo, "shared.txt", "feature\n")
    regenerated_commit(repo, "inputs/c.txt", "c\n", "feature change")
    git(repo, "checkout", "-q", "develop")
    write(repo, "shared.txt", "develop\n")
    regenerated_commit(repo, "inputs/b.txt", "b\n", "develop change")
    git(repo, "checkout", "-q", "feature/y")

    assert git(repo, "merge", "--no-edit", "develop", check=False).returncode != 0
    write(repo, "shared.txt", "resolved\n")
    git(repo, "add", "shared.txt")
    git(repo, "commit", "-q", "--no-edit")

    assert parents(repo) == 2
    assert (repo / MD).read_text() == "md:a\nb\nc\n"
    assert git(repo, "status", "--porcelain").stdout == ""
    assert_fresh(repo)


def test_rebase_leaves_the_pages_stale_which_a_regeneration_shows(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "feature/y")
    write(repo, "inputs/c.txt", "c\n")
    commit_all(repo, "feature input, pages not regenerated")
    git(repo, "checkout", "-q", "develop")
    regenerated_commit(repo, "inputs/b.txt", "b\n", "develop input")
    git(repo, "checkout", "-q", "feature/y")

    git(repo, "rebase", "-q", "develop")

    stale = (repo / MD).read_text()
    regenerate(repo)
    assert (repo / MD).read_text() != stale


def test_generator_failure_aborts_the_merge_commit(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "feature/y")
    regenerated_commit(repo, "inputs/c.txt", "c\n", "feature input")
    git(repo, "checkout", "-q", "develop")
    write(repo, "inputs/b.txt", "FAIL\n")
    commit_all(repo, "develop input that breaks the generator")
    git(repo, "checkout", "-q", "feature/y")
    before = git(repo, "rev-parse", "HEAD").stdout

    result = git(repo, "merge", "--no-edit", "develop", check=False)

    assert result.returncode != 0
    assert "generator error: boom" in result.stdout + result.stderr
    assert git(repo, "rev-parse", "HEAD").stdout == before
