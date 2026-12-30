"""The changed-code mutation run (mutation-on-changed-code D-2), on a scaffolded Critical skeleton."""

import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

from tests.config_resolver import environment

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
    cmd = [
        "git",
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t",
        "-c",
        "core.hooksPath=/dev/null",
        *args,
    ]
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
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "sample",
            "-n",
            "Sample",
            "--assurance",
            "critical",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--skip-existing",
            "--target",
            str(target),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return target


@pytest.fixture
def project(skeleton, tmp_path):
    """A repository with the base files on ``develop``, checked out on a branch with no change yet."""
    repo = tmp_path / "project"
    shutil.copytree(skeleton, repo)
    git(repo, "init", "-q", "-b", "develop")
    commit(
        repo,
        {
            "sample/domain/__init__.py": "",
            "sample/domain/pricing.py": BASE_PRICING,
            "tests/unit/domain/__init__.py": "",
            "tests/unit/domain/test_pricing.py": BASE_TEST,
        },
        "base",
    )
    git(repo, "switch", "-qc", "feature")
    return repo


def head(repo: Path) -> None:
    commit(
        repo,
        {"sample/domain/pricing.py": HEAD_PRICING, "tests/unit/domain/test_pricing.py": HEAD_TEST},
        "head",
    )


def run(repo: Path, base: str = "develop", to: str = "HEAD", first_on_path: Path | None = None):
    folders = [str(first_on_path)] if first_on_path else []
    folders += [str(Path(sys.executable).parent), environment()["PATH"]]
    return subprocess.run(
        [sys.executable, "-m", "tests.mutate_changed", base, to],
        cwd=repo,
        env={**environment(), "PATH": os.pathsep.join(folders)},
        capture_output=True,
        text=True,
        timeout=300,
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
    assert len(found) == 13
    assert found == sorted(found)
    assert set(found) == {("sample/domain/pricing.py", 6), ("sample/domain/pricing.py", 7)}
    assert "sample/domain/pricing.py:6: survivor: > -> >=" in result.stdout.splitlines()
    assert (
        result.stderr
        == "mutation: 1 changed files, 5 killed, 13 survived, 0 undecided; untested: none\n"
    )


def test_every_survivor_is_one_line_on_an_added_line_in_each_layer(project):  # M-2
    head(project)
    commit(
        project,
        {
            "sample/adapters/rules.py": RULES,
            "tests/unit/adapters/__init__.py": "",
            "tests/unit/adapters/test_rules.py": RULES_TEST,
        },
        "second layer",
    )
    result = run(project)
    assert result.returncode == 0, result.stderr
    found = where(result.stdout)
    assert set(found) <= added_lines(project, "develop")
    assert {file for file, _ in found} == {"sample/adapters/rules.py", "sample/domain/pricing.py"}
    assert f" {len(found)} survived," in result.stderr
    assert "2 changed files" in result.stderr
    assert any(" and score > 50 and " in text for text in result.stdout.splitlines()), result.stdout


def assert_failed(result, reason: str) -> None:
    assert (result.returncode, result.stdout) == (2, ""), result.stderr
    assert result.stderr.startswith("mutation not run: "), result.stderr
    assert result.stderr.count("\n") == 1, result.stderr
    assert reason in result.stderr


def test_nothing_changed(project):  # M-3
    result = run(project)
    assert (result.returncode, result.stdout) == (0, ""), result.stderr
    assert (
        result.stderr
        == "mutation: 0 changed files, 0 killed, 0 survived, 0 undecided; untested: none\n"
    )


def test_a_comment_only_change_has_nothing_to_mutate(project):  # M-13
    commit(project, {"sample/domain/pricing.py": BASE_PRICING + "# a note\n"}, "note")
    result = run(project)
    assert (result.returncode, result.stdout) == (0, ""), result.stderr
    assert (
        result.stderr
        == "mutation: 1 changed files, 0 killed, 0 survived, 0 undecided; untested: none\n"
    )


def test_names_the_files_no_unit_folder_covers(project):  # M-7
    commit(
        project,
        {"sample/settings.py": "LIMIT = 1\n", "sample/services/orders.py": "COUNT = 1\n"},
        "gaps",
    )
    result = run(project)
    assert (result.returncode, result.stdout) == (0, ""), result.stderr
    assert result.stderr.endswith("untested: sample/services/orders.py, sample/settings.py\n"), (
        result.stderr
    )


def test_a_red_layer_is_a_failure_even_after_another_layer_has_survivors(project):  # M-4
    head(project)
    commit(
        project,
        {
            "sample/adapters/rules.py": RULES,
            "tests/unit/adapters/__init__.py": "",
            "tests/unit/adapters/test_rules.py": RULES_TEST,
            "tests/unit/domain/test_red.py": "def test_red() -> None:\n    assert False\n",
        },
        "red domain",
    )
    assert_failed(run(project), "domain: Error: baseline test suite is not green")


def test_without_fermut_is_a_failure(project, tmp_path):  # M-8
    head(project)
    folder = tmp_path / "only-git"
    folder.mkdir()
    (folder / "git").symlink_to(shutil.which("git"))
    result = subprocess.run(
        [sys.executable, "-m", "tests.mutate_changed", "develop", "HEAD"],
        cwd=project,
        env={**environment(), "PATH": str(folder)},
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert_failed(result, "domain: ")


@pytest.mark.parametrize(
    "body", ["sys.exit(101)\n", "sys.exit(0)\n"], ids=["exit-101", "no-report"]
)
def test_a_broken_fermut_is_a_failure(project, tmp_path, body):  # M-8
    head(project)
    assert_failed(run(project, first_on_path=stub_fermut(tmp_path / "bin", body)), "domain: ")


SUMMARY = {"killed": 0, "survived": 1, "timed_out": 0, "errored": 0}
MUTANT = {"file": "sample/domain/pricing.py", "line": 6, "original": ">", "replacement": ">="}


@pytest.mark.parametrize(
    "report",
    [
        {"summary": {"killed": 0}, "outcomes": []},
        {"summary": {**SUMMARY, "killed": None}, "outcomes": []},
        {"summary": SUMMARY, "outcomes": [{"status": "survived"}]},
        {
            "summary": SUMMARY,
            "outcomes": [{"status": "survived", "mutant": {"file": "sample/domain/pricing.py"}}],
        },
        {
            "summary": SUMMARY,
            "outcomes": [{"status": "survived", "mutant": {**MUTANT, "file": "/elsewhere/x.py"}}],
        },
        {"summary": SUMMARY, "outcomes": 3},
        [],
    ],
    ids=[
        "summary-key",
        "no-count",
        "no-mutant",
        "mutant-key",
        "outside-the-repo",
        "outcomes-no-list",
        "no-object",
    ],
)
def test_a_report_of_another_shape_is_a_failure(project, tmp_path, report):  # 844
    head(project)
    stub = stub_fermut(
        tmp_path / "bin",
        (f"Path(sys.argv[sys.argv.index('--json') + 1]).write_text({json.dumps(report)!r})\n"),
    )
    assert_failed(run(project, first_on_path=stub), "domain: no readable fermut report")


def test_a_layer_folder_without_a_test_file_is_untested(project):  # 844
    head(project)
    commit(
        project,
        {"sample/adapters/rules.py": RULES, "tests/unit/adapters/__init__.py": ""},
        "no test yet",
    )
    result = run(project)
    assert result.returncode == 0, result.stderr
    assert len(where(result.stdout)) == 13
    assert result.stderr.endswith("untested: sample/adapters/rules.py\n"), result.stderr


@pytest.mark.parametrize("place", ["base", "to"])
def test_a_ref_that_looks_like_an_option_writes_no_file(project, tmp_path, place):  # 844
    head(project)
    kept = tmp_path / "kept.txt"
    kept.write_text("kept\n")
    assert_failed(run(project, **{place: f"--output={kept}"}), "")
    assert kept.read_text() == "kept\n"


def test_mutants_that_all_time_out_are_undecided(project, tmp_path):  # M-8
    head(project)
    slow = "import time\n\n\ndef test_slow() -> None:\n    time.sleep(2)\n"
    # Named to run first, so no mutant is killed before the time limit.
    commit(project, {"tests/unit/domain/test_a_slow.py": slow}, "slow")
    real = shutil.which("fermut", path=str(Path(sys.executable).parent)) or shutil.which("fermut")
    stub = stub_fermut(
        tmp_path / "bin",
        f"import os\nos.execv({real!r}, [{real!r}, *sys.argv[1:], '--timeout', '1'])\n",
    )
    result = run(project, first_on_path=stub)
    assert (result.returncode, result.stdout) == (0, ""), result.stderr
    assert "0 killed, 0 survived, 18 undecided" in result.stderr


@pytest.mark.parametrize(
    ("name", "committed"),
    [
        ("sample/domain/pricing.py", False),
        ("sample/domain/new.py", False),
        ("sample/domain/pricing.py", True),
    ],
    ids=["edited", "added", "committed-after-head"],
)
def test_source_that_differs_from_the_head_is_a_failure(project, name, committed):  # M-12
    head(project)
    end = git(project, "rev-parse", "HEAD")
    if committed:
        commit(project, {name: BASE_PRICING}, "after the range")
    else:
        write(project, {name: BASE_PRICING})
    assert_failed(run(project, to=end), name)


def test_an_unknown_base_is_a_failure(project):
    assert_failed(run(project, base="no-such-branch"), "no-such-branch")


def snapshot(repo: Path) -> tuple[str, dict[str, bytes]]:
    """The status and the content of every tracked file."""
    files = git(repo, "ls-files").splitlines()
    return git(repo, "status", "--porcelain"), {name: (repo / name).read_bytes() for name in files}


@pytest.mark.parametrize(
    "sig", [None, signal.SIGINT, signal.SIGKILL], ids=["run", "sigint", "sigkill"]
)
def test_a_run_leaves_the_tree_as_found(project, tmp_path, sig):  # M-5
    head(project)
    log = tmp_path / "runs.log"
    slow = (
        "import time\n\n\ndef test_slow() -> None:\n"
        f"    with open({str(log)!r}, 'a') as runs:\n        runs.write('run\\n')\n"
        "    time.sleep(1)\n"
    )
    commit(
        project,
        {
            "sample/adapters/rules.py": RULES,
            "tests/unit/adapters/__init__.py": "",
            "tests/unit/adapters/test_a_slow.py": slow,
            "tests/unit/adapters/test_rules.py": RULES_TEST,
        },
        "two layers",
    )
    before = snapshot(project)
    if sig is None:
        result = run(project)
        assert result.returncode == 0, result.stderr
    else:
        folders = os.pathsep.join([str(Path(sys.executable).parent), environment()["PATH"]])
        process = subprocess.Popen(
            [sys.executable, "-m", "tests.mutate_changed", "develop", "HEAD"],
            cwd=project,
            env={**environment(), "PATH": folders},
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        # The first line is the run without a mutant; the second is the first mutant.
        deadline = time.monotonic() + 60
        while not log.exists() or len(log.read_text().splitlines()) < 2:
            assert process.poll() is None, "no mutant ran"
            assert time.monotonic() < deadline, "no mutant ran"
            time.sleep(0.05)
        os.killpg(process.pid, sig)
        assert process.wait(timeout=60) != 0
    assert snapshot(project) == before


def clean_env() -> dict[str, str]:
    """The environment without this run's own make flags and virtual environment."""
    drop = {"MAKEFLAGS", "MFLAGS", "MAKELEVEL", "VIRTUAL_ENV"}
    return {name: value for name, value in environment().items() if name not in drop}


def make(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["make", *args], cwd=repo, env=clean_env(), capture_output=True, text=True, timeout=600
    )


def test_the_makefile_base_is_origin_develop_where_it_exists(project):  # 1094
    assert "check_test_integrity.py 'develop'\n" in make(project, "-n", "check-integrity").stdout
    git(project, "update-ref", "refs/remotes/origin/develop", "develop")
    result = make(project, "-n", "check-integrity")
    assert "check_test_integrity.py 'origin/develop'\n" in result.stdout, result.stderr


@pytest.mark.parametrize("base", ["--settings", "develop --settings"])
def test_an_option_in_base_does_not_narrow_the_integrity_check(project, base):  # 1151
    commit(project, {"tests/unit/domain/test_pricing.py": "x = 1\n"}, "drop the tests")
    result = make(project, "check-integrity", f"BASE={base}")
    assert result.returncode == 2, result.stdout
    assert f"BASE names a branch or commit, not an option: {base}" in result.stderr


@pytest.mark.parametrize(
    ("base", "code"),
    [
        ('"--settings"', 2),
        ("'--settings'", 2),
        ("\\--settings", 2),
        ("develop;true", 2),
        ('develop "--settings"', 1),
        ("", 1),
        (" develop ", 1),
    ],
)
def test_the_shell_does_not_read_the_base_of_the_integrity_check(project, base, code):
    commit(project, {"tests/unit/domain/test_pricing.py": "x = 1\n"}, "drop the tests")
    result = make(project, "check-integrity", f"BASE={base}")
    assert result.returncode == 2, result.stdout
    assert f"check-integrity] Error {code}\n" in result.stderr


@pytest.mark.mutation  # on demand, not in `make validate`: `pytest -m mutation tests/test_mutate_changed.py`
@pytest.mark.skipif(shutil.which("uv") is None, reason="uv required")
def test_the_make_target_prints_the_survivors_and_keeps_the_lock(project):  # M-6
    subprocess.run(
        ["uv", "sync", "--all-groups", "--quiet"],
        cwd=project,
        env=clean_env(),
        check=True,
        timeout=600,
    )
    head(project)
    lock = (project / "uv.lock").read_bytes()
    start = time.monotonic()
    result = make(project, "mutate-changed", "BASE=develop")
    assert time.monotonic() - start < 120
    assert result.returncode == 0, result.stderr
    found = where(result.stdout)
    assert len(found) == 13
    assert {line for _, line in found} == {6, 7}
    assert (
        "mutation: 1 changed files, 5 killed, 13 survived, 0 undecided; untested: none"
        in result.stderr
    )
    assert (project / "uv.lock").read_bytes() == lock


def test_the_make_target_passes_both_refs(skeleton):  # M-9
    result = make(skeleton, "-n", "mutate-changed", "BASE=one", "HEAD=a;b")
    assert "python -m tests.mutate_changed 'one' 'a;b'" in result.stdout, result.stderr


@pytest.mark.parametrize("ref", ["BASE", "HEAD"])
def test_a_quote_in_a_ref_does_not_reach_the_shell(skeleton, ref):  # 844
    result = make(skeleton, "-n", "mutate-changed", "BASE=one", "HEAD=two", f"{ref}=x';id;'")
    line = next(row for row in result.stdout.splitlines() if "tests.mutate_changed" in row)
    assert "x';id;'" in shlex.split(line)


def test_the_fermut_pin_is_the_same_in_its_three_homes():  # M-9
    pins = {
        "Makefile.tmpl": (
            ROOT / "skills/project-setup/assets/templates/root/Makefile.tmpl",
            r"^FERMUT_VERSION\s*=\s*(\S+)$",
        ),
        "requirements": (ROOT / "requirements-quality.txt", r"^fermut==(\S+)$"),
        "workflow": (ROOT / ".github/workflows/validate.yml", r"pip install .*\bfermut==(\S+)"),
    }
    found = {
        name: re.findall(pattern, path.read_text(), re.M) for name, (path, pattern) in pins.items()
    }
    assert all(len(version) == 1 for version in found.values()), found
    assert len({version[0] for version in found.values()}) == 1, found


# S-3: neither optional target is in any gate, in any tier.
OPTIONAL_TARGETS = ("mutate-changed", "beartype-tests")


def gated(repo: Path) -> list[str]:
    """The optional targets that a gate list, a gate target or a CI file of ``repo`` names."""
    makefile = (repo / "Makefile").read_text()
    blocks = re.findall(
        r"^(?:CHECKS =|ADVISORY =|check-all:|check-quality:|ci-[\w-]+:).*(?:\n\t.*)*",
        makefile,
        re.M,
    )
    assert len(blocks) >= 5, blocks
    blocks += [path.read_text() for path in (repo / ".github").rglob("*") if path.is_file()]
    return [name for name in OPTIONAL_TARGETS if any(name in block for block in blocks)]


def critical_tier(repo: Path, tier: str, tiers: Path | None = None) -> Path:
    env = {**environment(), "ASSURANCE_TIERS": str(tiers)} if tiers else None
    for again in ("--skip-existing", "--force"):
        subprocess.run(
            [
                "bash",
                str(SCAFFOLD),
                "-p",
                "sample",
                "-n",
                "Sample",
                "--assurance",
                tier,
                "--no-lock",
                "--no-docs",
                "--no-infra",
                "--target",
                str(repo),
                again,
            ],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
    return repo


@pytest.mark.parametrize("tier", ["script", "standard", "critical"])
def test_no_gate_runs_the_optional_targets(tmp_path, tier):  # S-3
    repo = critical_tier(tmp_path, tier)
    assert (repo / ".github").is_dir() == (tier != "script")
    assert gated(repo) == []


def test_the_gate_check_fails_when_the_registry_makes_mutation_a_gate(tmp_path):  # S-3
    registry = (ROOT / "skills/assurance-profile/assets/tiers.tsv").read_text()
    changed = registry.replace("mutation\ttester\t-\t", "mutation\tmake\tmutate-changed\t")
    assert changed != registry
    (tmp_path / "tiers.tsv").write_text(changed)
    repo = critical_tier(tmp_path / "repo", "critical", tmp_path / "tiers.tsv")
    assert gated(repo) == ["mutate-changed"]


@pytest.mark.mutation  # on demand, not in `make validate`: `pytest -m mutation tests/test_mutate_changed.py`
@pytest.mark.skipif(shutil.which("uv") is None, reason="uv required")
def test_the_beartype_target_fails_on_a_wrong_return_type(project):  # M-10
    subprocess.run(
        ["uv", "sync", "--all-groups", "--quiet"],
        cwd=project,
        env=clean_env(),
        check=True,
        timeout=600,
    )
    result = make(project, "beartype-tests")
    assert result.returncode == 0, result.stdout + result.stderr
    write(
        project,
        {
            "sample/domain/labels.py": "def count() -> int:\n    return '6'\n",
            "tests/unit/domain/test_labels.py": (
                "from sample.domain.labels import count\n\n\ndef test_count() -> None:\n    assert count()\n"
            ),
        },
    )
    result = make(project, "beartype-tests")
    assert result.returncode != 0, result.stdout
    assert "BeartypeCallHintReturnViolation" in result.stdout, result.stdout


def test_the_tester_brief_offers_the_beartype_step():  # M-10
    text = (ROOT / "skills/epic-delivery/references/team-and-briefs.md").read_text()
    section = text.split("\n## Adversarial tester\n")[1].split("\n## ")[0]
    lines = [line for line in section.splitlines() if "make beartype-tests" in line]
    assert len(lines) == 1, lines
    assert len(lines[0]) <= 200, lines
    for rule in ("Optional", "Critical", "violation", "test", "one report line", "never blocks"):
        assert rule in lines[0], rule


def test_passes_the_gate_profile_and_the_merge_base(project, tmp_path):  # M-11
    head(project)
    log = tmp_path / "args.json"
    stub = stub_fermut(
        tmp_path / "bin",
        (
            f"Path({str(log)!r}).write_text(json.dumps(sys.argv[1:]))\n"
            "report = Path(sys.argv[sys.argv.index('--json') + 1])\n"
            "summary = {'killed': 1, 'survived': 0, 'timed_out': 0, 'errored': 0}\n"
            "report.write_text(json.dumps({'summary': summary, 'outcomes': []}))\n"
        ),
    )
    result = run(project, first_on_path=stub)
    assert result.returncode == 0, result.stderr
    args = log.read_text()
    assert '"--pytest-arg=--hypothesis-profile=gate"' in args
    assert '"--diff-only", "{}"'.format(git(project, "merge-base", "HEAD", "develop")) in args
    assert '"sample/domain", "--tests", "tests/unit/domain"' in args
