"""The changed-code mutation run (mutation-on-changed-code D-2), on a scaffolded Critical skeleton."""

import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCAFFOLD = ROOT / "skills/project-setup/scripts/scaffold.sh"

# The base and head files of the change's fixture: the counts below depend on this exact text.
BASE_PRICING = """def total(price: int, qty: int) -> int:
    return price * qty


def discount(amount: int) -> int:
    return amount
"""
BASE_TEST = """from sample.domain.pricing import discount, total


def test_total() -> None:
    assert total(2, 1) == 2


def test_discount() -> None:
    assert isinstance(discount(120), int)
"""
HEAD_PRICING = """def total(price: int, qty: int) -> int:
    return price * qty


def discount(amount: int) -> int:
    if amount > 100:
        return amount - 10
    return amount


def fee(amount: int) -> int:
    return amount + 5
"""
HEAD_TEST = """from sample.domain.pricing import discount, fee, total


def test_total() -> None:
    assert total(2, 1) == 2


def test_discount() -> None:
    assert isinstance(discount(120), int)


def test_fee() -> None:
    assert fee(10) == 15
"""
# A second layer: a condition written over three lines, all changed, and a test that asserts too little.
RULES = """def allowed(age: int, score: int) -> bool:
    if (
        age > 17
        and score > 50
        and age < 99
    ):
        return True
    return False
"""
RULES_TEST = """from sample.adapters.rules import allowed


def test_allowed() -> None:
    assert isinstance(allowed(20, 60), bool)
"""
LINE = re.compile(r"(?P<file>[^:]+):(?P<line>\d+): survivor: .+ -> .+")


def git(repo: Path, *args: str) -> str:
    cmd = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null", *args]
    return subprocess.run(cmd, cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


def write(repo: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def commit(repo: Path, files: dict[str, str], message: str) -> None:
    write(repo, files)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", message)


@pytest.fixture(scope="module")
def skeleton(tmp_path_factory):
    target = tmp_path_factory.mktemp("skeleton")
    subprocess.run(
        ["bash", str(SCAFFOLD), "-p", "sample", "-n", "Sample", "--assurance", "critical",
         "--no-lock", "--no-docs", "--no-infra", "--skip-existing", "--target", str(target)],
        capture_output=True, text=True, check=True,
    )
    return target


@pytest.fixture
def project(skeleton, tmp_path):
    """A repository with the base files on ``develop``, checked out on a branch with no change yet."""
    repo = tmp_path / "project"
    shutil.copytree(skeleton, repo)
    git(repo, "init", "-q", "-b", "develop")
    commit(repo, {
        "sample/domain/__init__.py": "",
        "sample/domain/pricing.py": BASE_PRICING,
        "tests/unit/domain/__init__.py": "",
        "tests/unit/domain/test_pricing.py": BASE_TEST,
    }, "base")
    git(repo, "switch", "-qc", "feature")
    return repo


def head(repo: Path) -> None:
    commit(repo, {"sample/domain/pricing.py": HEAD_PRICING, "tests/unit/domain/test_pricing.py": HEAD_TEST}, "head")


def run(repo: Path, base: str = "develop", to: str = "HEAD", first_on_path: Path | None = None):
    folders = [str(first_on_path)] if first_on_path else []
    folders += [str(Path(sys.executable).parent), os.environ["PATH"]]
    return subprocess.run(
        [sys.executable, "-m", "tests.mutate_changed", base, to], cwd=repo,
        env={**os.environ, "PATH": os.pathsep.join(folders)}, capture_output=True, text=True, timeout=300,
    )


def stub_fermut(folder: Path, body: str) -> Path:
    folder.mkdir()
    stub = folder / "fermut"
    stub.write_text(f"#!{sys.executable}\nimport json, sys\nfrom pathlib import Path\n{body}")
    stub.chmod(stub.stat().st_mode | stat.S_IXUSR)
    return folder


def added_lines(repo: Path, base: str) -> set[tuple[str, int]]:
    mb = git(repo, "merge-base", "HEAD", base)
    lines, name = set(), ""
    for text in git(repo, "diff", "-U0", mb, "HEAD").splitlines():
        if text.startswith("+++ "):
            name = text[6:]
        elif hunk := re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", text):
            start, count = int(hunk[1]), int(hunk[2] or 1)
            lines |= {(name, number) for number in range(start, start + count)}
    return lines


def where(stdout: str) -> list[tuple[str, int]]:
    matches = [LINE.fullmatch(text) for text in stdout.splitlines()]
    assert all(matches), stdout
    return [(match["file"], int(match["line"])) for match in matches]


def test_scaffold_renders_the_runner(skeleton):
    assert "<<" not in (skeleton / "tests/mutate_changed.py").read_text()


def test_prints_exactly_the_survivors_on_the_changed_lines(project):  # M-1
    head(project)
    result = run(project)
    assert result.returncode == 0, result.stderr
    found = where(result.stdout)
    assert len(found) == 13 and found == sorted(found)
    assert set(found) == {("sample/domain/pricing.py", 6), ("sample/domain/pricing.py", 7)}
    assert "sample/domain/pricing.py:6: survivor: > -> >=" in result.stdout.splitlines()
    assert result.stderr == "mutation: 1 changed files, 5 killed, 13 survived, 0 undecided; untested: none\n"


def test_every_survivor_is_one_line_on_an_added_line_in_each_layer(project):  # M-2
    head(project)
    commit(project, {
        "sample/adapters/rules.py": RULES,
        "tests/unit/adapters/__init__.py": "",
        "tests/unit/adapters/test_rules.py": RULES_TEST,
    }, "second layer")
    result = run(project)
    assert result.returncode == 0, result.stderr
    found = where(result.stdout)
    assert set(found) <= added_lines(project, "develop")
    assert {file for file, _ in found} == {"sample/adapters/rules.py", "sample/domain/pricing.py"}
    assert f" {len(found)} survived," in result.stderr and "2 changed files" in result.stderr
    assert any(" and score > 50 and " in text for text in result.stdout.splitlines()), result.stdout


def test_passes_the_gate_profile_and_the_merge_base(project, tmp_path):  # M-11
    head(project)
    log = tmp_path / "args.json"
    stub = stub_fermut(tmp_path / "bin", (
        f"Path({str(log)!r}).write_text(json.dumps(sys.argv[1:]))\n"
        "report = Path(sys.argv[sys.argv.index('--json') + 1])\n"
        "summary = {'killed': 1, 'survived': 0, 'timed_out': 0, 'errored': 0}\n"
        "report.write_text(json.dumps({'summary': summary, 'outcomes': []}))\n"
    ))
    result = run(project, first_on_path=stub)
    assert result.returncode == 0, result.stderr
    args = log.read_text()
    assert '"--pytest-arg=--hypothesis-profile=gate"' in args
    assert '"--diff-only", "%s"' % git(project, "merge-base", "HEAD", "develop") in args
    assert '"sample/domain", "--tests", "tests/unit/domain"' in args
