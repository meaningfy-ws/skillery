"""The scaffold's generate-models and check-models targets (artefact-governance D-3, INV-3).

Each test runs the targets in a fresh product scaffold, with a stub `uv` whose generators print the
schema's text, so no LinkML run is needed.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.config_resolver import environment

ROOT = Path(__file__).resolve().parents[1]
SCAFFOLD = ROOT / "skills/project-setup/scripts/scaffold.sh"
SCHEMA = "architecture/model/schema.yaml"
GENERATED = "architecture/model/generated"
FILES = ("model.py", "schema.json", "owl.ttl", "shacl.ttl")

# `uv run <generator> [flags] <schema>`: print the schema, fail on one that says BROKEN.
UV_STUB = """#!/bin/sh
for last; do :; done
grep -q BROKEN "$last" && exit 1
cat "$last"
"""

PROJECT_GENERATOR = """
define model-extra
mkdir -p "$(1)/neo4j" && cp $(MODEL_SCHEMA) "$(1)/neo4j/constraints.cypher"
endef
"""

pytestmark = pytest.mark.skipif(
    not (shutil.which("make") and shutil.which("bash")), reason="needs make and bash"
)


@pytest.fixture(scope="module")
def scaffold(tmp_path_factory) -> Path:
    target = tmp_path_factory.mktemp("models") / "repo"
    subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "-a",
            "product",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(target),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return target


@pytest.fixture
def project(scaffold, tmp_path) -> Path:
    repo = tmp_path / "repo"
    shutil.copytree(scaffold, repo)
    stubs = tmp_path / "bin"
    stubs.mkdir()
    (stubs / "uv").write_text(UV_STUB, encoding="utf-8")
    (stubs / "uv").chmod(0o755)
    return repo


@pytest.fixture
def generated(project) -> Path:
    """A project whose generated files are fresh."""
    assert _make(project, "generate-models").returncode == 0
    assert _make(project, "check-models").returncode == 0
    return project


def _make(repo: Path, target: str) -> subprocess.CompletedProcess:
    env = {**environment(), "PATH": f"{repo.parent / 'bin'}{os.pathsep}{environment()['PATH']}"}
    return subprocess.run(
        ["make", "--no-print-directory", target], cwd=repo, env=env, capture_output=True, text=True
    )


def _append(path: Path, text: str) -> None:
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


def _snapshot(repo: Path) -> dict[str, str]:
    folder = repo / GENERATED
    return {
        p.relative_to(folder).as_posix(): p.read_text(encoding="utf-8")
        for p in folder.rglob("*")
        if p.is_file()
    }


def _assert_stale(repo: Path, name: str) -> None:
    result = _make(repo, "check-models")
    assert result.returncode != 0
    assert name in result.stdout
    assert "make generate-models" in result.stdout


def test_extra_file(generated):
    (generated / GENERATED / "extra.py").write_text("x = 1\n", encoding="utf-8")
    _assert_stale(generated, "extra.py")


def test_edited_schema(generated):
    _append(generated / SCHEMA, "# changed\n")
    _assert_stale(generated, "model.py")


def test_edited_file(generated):
    _append(generated / GENERATED / "model.py", "# by hand\n")
    _assert_stale(generated, "model.py")


def test_removed_file(generated):
    (generated / GENERATED / "owl.ttl").unlink()
    _assert_stale(generated, "owl.ttl")


def test_failed_run_keeps_files(generated):
    before = _snapshot(generated)
    assert sorted(before) == sorted(FILES)
    _append(generated / SCHEMA, "# BROKEN\n")
    assert _make(generated, "generate-models").returncode != 0
    assert _make(generated, "check-models").returncode != 0
    assert _snapshot(generated) == before


@pytest.mark.parametrize(
    ("schema", "folder", "generate_passes", "check_passes"),
    [
        (False, False, False, True),
        (False, True, False, False),
        (True, False, True, True),
        (True, True, True, True),
    ],
    ids=["nothing", "folder only", "schema only", "both"],
)
def test_states_without_files(project, schema, folder, generate_passes, check_passes):
    """One case per row of D-3's table; check-models runs first, on the untouched state."""
    if folder:
        assert _make(project, "generate-models").returncode == 0
    if not schema:
        (project / SCHEMA).unlink()

    check = _make(project, "check-models")
    assert (check.returncode == 0) is check_passes, check.stdout + check.stderr
    if not schema:
        assert SCHEMA in check.stdout
    if check_passes and not (schema and folder):
        assert len(check.stdout.splitlines()) == 1
        assert (project / GENERATED).exists() is folder

    generate = _make(project, "generate-models")
    assert (generate.returncode == 0) is generate_passes, generate.stdout + generate.stderr
    if not generate_passes:
        assert SCHEMA in generate.stdout
        assert "Error 2" in generate.stderr


def test_project_generator_joins(project):
    _append(project / "Makefile", PROJECT_GENERATOR)
    assert _make(project, "generate-models").returncode == 0
    assert (project / GENERATED / "neo4j/constraints.cypher").is_file()
    assert _make(project, "check-models").returncode == 0
    _append(project / GENERATED / "neo4j/constraints.cypher", "// by hand\n")
    _assert_stale(project, "constraints.cypher")
