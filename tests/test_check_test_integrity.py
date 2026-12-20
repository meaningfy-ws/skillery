"""Tests of the integrity guard template (integrity-guard tasks 1.1 and 1.2): fixture git
repositories in tmp_path, the script run as `python3 S`, as TC-07."""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

SCRIPT = Path(__file__).resolve().parent.parent / "skills/project-setup/assets/templates/quality/check_test_integrity.py"
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]


def load():
    spec = importlib.util.spec_from_file_location("check_test_integrity", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(cwd, *args):
    subprocess.run([*GIT, *args], cwd=cwd, check=True, capture_output=True)


def commit(cwd, message, files=None, remove=()):
    for name, text in (files or {}).items():
        target = Path(cwd, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    for name in remove:
        Path(cwd, name).unlink()
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "--allow-empty", "-m", message)


def make_repo(tmp_path, files=None):
    git(tmp_path, "init", "-q", "-b", "develop")
    commit(tmp_path, "base", files or {"README.md": "x\n"})
    git(tmp_path, "checkout", "-q", "-b", "feature")
    return tmp_path


def run(cwd, *args):
    done = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True)
    return done.returncode, done.stdout.splitlines(), done.stderr


# --- 1.1 reader, lift and exits -----------------------------------------------------------------

def test_not_a_git_repository_exits_2(tmp_path):
    code, out, err = run(tmp_path)
    assert (code, out) == (2, [])
    assert "cannot read: not a git repository" in err


def test_unknown_base_exits_2_naming_it(tmp_path):
    make_repo(tmp_path)
    code, out, err = run(tmp_path, "nosuchbase")
    assert (code, out) == (2, [])
    assert "nosuchbase" in err


def test_no_merge_base_exits_2_naming_base(tmp_path):
    make_repo(tmp_path)
    git(tmp_path, "checkout", "-q", "--orphan", "other")
    commit(tmp_path, "unrelated", {"b.txt": "b\n"})
    code, out, err = run(tmp_path, "develop")
    assert (code, out) == (2, [])
    assert "develop" in err


def test_clean_tree_prints_nothing(tmp_path):
    make_repo(tmp_path)
    commit(tmp_path, "docs", {"README.md": "y\n", "tests/unit/test_a.py": "def test_a():\n    assert 1\n"})
    assert run(tmp_path, "develop") == (0, [], "")


def test_binary_file_outside_k4_k6_is_skipped(tmp_path):
    make_repo(tmp_path)
    Path(tmp_path, "blob.bin").write_bytes(b"\xff\xfe\x00")
    assert run(tmp_path, "develop") == (0, [], "")


def test_all_commits_since_merge_base_count(tmp_path):
    make_repo(tmp_path, {"features/a.feature": "Feature: a\n"})
    commit(tmp_path, "first", {"features/a.feature": "Feature: b\n"})
    commit(tmp_path, "second", {"features/c.feature": "Feature: c\n"})
    code, out, _ = run(tmp_path, "develop")
    assert code == 1
    assert [line.split(": ")[0] for line in out] == ["features/a.feature:1", "features/c.feature:1"]


def test_decision_line_in_a_commit_message_lifts(tmp_path):
    make_repo(tmp_path, {"features/a.feature": "Feature: a\n"})
    commit(tmp_path, "chore: D-3 features/a.feature merged", {"features/a.feature": "Feature: b\n"})
    assert run(tmp_path, "develop") == (
        0, ["features/a.feature:1: scenario or spec changed: lifted by D-3"], "")


def test_decision_in_open_change_log_lifts_but_archive_does_not(tmp_path):
    make_repo(tmp_path, {"features/a.feature": "Feature: a\n"})
    commit(tmp_path, "edit", {
        "features/a.feature": "Feature: b\n",
        "openspec/changes/archive/old/design.md": "D-9 features/a.feature\n"})
    assert run(tmp_path, "develop")[0] == 1
    Path(tmp_path, "openspec/changes/x/evidence").mkdir(parents=True)
    Path(tmp_path, "openspec/changes/x/evidence/decisions-log.md").write_text(
        "D-3 · features/a.feature: merged\n", encoding="utf-8")
    code, out, _ = run(tmp_path, "develop")
    assert (code, out[0]) == (0, "features/a.feature:1: scenario or spec changed: lifted by D-3")


def test_unlifted_finding_says_no_decision_line(tmp_path):
    make_repo(tmp_path, {"features/a.feature": "Feature: a\n"})
    commit(tmp_path, "edit", {"features/a.feature": "Feature: b\n"})
    assert run(tmp_path, "develop")[1] == [
        "features/a.feature:1: scenario or spec changed: no decision line names this path"]


PATHS = st.sampled_from(["tests/a.py", "tests/b.py", "x/c.feature"])


@settings(max_examples=60, deadline=None)
@given(paths=st.lists(PATHS, min_size=1, max_size=3, unique=True),
       lines=st.lists(st.tuples(st.sampled_from(["D-1", "DEC-2", "ADR-3", "none"]), PATHS | st.just("zzz")),
                      max_size=4))
def test_lift_is_per_path(paths, lines):
    """INV-4: a finding is lifted only by a line that holds a decision id and its own path."""
    module = load()
    texts = [f"{ident} {path}" for ident, path in lines]
    found = [(path, 1, "w") for path in paths]
    for (path, _line, _what), lifted in zip(found, module.lift(found, texts)):
        expected = next((ident for ident, p in lines if ident != "none" and p == path), None)
        assert lifted == expected


# --- 1.2 scenarios and gate configs (K4, K6 files) ------------------------------------------------

def test_untracked_feature_is_found(tmp_path):
    make_repo(tmp_path)
    Path(tmp_path, "new.feature").write_text("Feature: n\n", encoding="utf-8")
    assert run(tmp_path, "develop")[1] == ["new.feature:1: scenario or spec changed: no decision line names this path"]


@pytest.mark.parametrize("path", [
    "openspec/specs/x/spec.md", "openspec/changes/c/specs/x/spec.md", "tests/features/a.feature"])
def test_k4_paths_are_watched(tmp_path, path):
    make_repo(tmp_path, {path: "a\n"})
    commit(tmp_path, "edit", {path: "b\n"})
    assert run(tmp_path, "develop")[1][0].startswith(f"{path}:1: scenario or spec changed")


K6_FILES = ["mypy.ini", "ruff.toml", ".coveragerc", ".importlinter", "pytest.ini", ".semgrepignore",
            "conftest.py", "tests/unit/conftest.py", "scripts/quality/check_test_integrity.py",
            "scripts/quality/assurance-tiers.tsv"]


@pytest.mark.parametrize("path", K6_FILES)
@pytest.mark.parametrize("delete", [False, True])
@pytest.mark.parametrize("lifted", [False, True])
def test_k6_file_changed_or_deleted(tmp_path, path, delete, lifted):
    make_repo(tmp_path, {path: "a = 1\n"})
    message = f"edit D-4 {path}" if lifted else "edit"
    if delete:
        commit(tmp_path, message, remove=[path])
    else:
        commit(tmp_path, message, {path: "a = 2\n"})
    code, out, _ = run(tmp_path, "develop")
    tail = "lifted by D-4" if lifted else "no decision line names this path"
    assert (code, out) == (0 if lifted else 1, [f"{path}:1: gate config changed: {tail}"])


def test_unchanged_k6_file_is_clean(tmp_path):
    make_repo(tmp_path, {"ruff.toml": "a = 1\n"})
    commit(tmp_path, "other", {"README.md": "z\n"})
    assert run(tmp_path, "develop") == (0, [], "")
