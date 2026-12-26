"""The CI lane's list of checks (artefact-governance D-7, INV-6)."""

from __future__ import annotations

import csv
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "skills/project-setup/assets/templates"
SCRIPT = TEMPLATES / "quality/artefact_checks.py"
TIERS = ROOT / "skills/assurance-profile/assets/tiers.tsv"
SCAFFOLD = ROOT / "skills/project-setup/scripts/scaffold.sh"
REGISTRY = "architecture/modules/architecture/examples/artefacts.csv"

_spec = importlib.util.spec_from_file_location("artefact_checks", SCRIPT)
artefact_checks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(artefact_checks)

# make target -> tier id, the `make` rows of the real tier registry
IDS = {
    row[2]: row[0]
    for row in (line.split("\t") for line in TIERS.read_text(encoding="utf-8").splitlines())
    if len(row) > 3 and row[1] == "make"
}


def write_registry(root: Path, cells: list[str]) -> Path:
    path = root / REGISTRY
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "checks"])
        writer.writerows([f"row-{number}", cell] for number, cell in enumerate(cells))
    return path


def run(registry: Path, *targets: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(registry), str(TIERS), *targets],
        capture_output=True,
        text=True,
        check=False,
    )


@given(
    checks=st.lists(st.sampled_from([*IDS, "my-own-check"]), unique=True),
    cited=st.lists(st.lists(st.sampled_from(sorted(IDS.values())), unique=True)),
)
def test_lane_is_the_intersection(checks, cited):
    ids = {identifier for cell in cited for identifier in cell}
    with tempfile.TemporaryDirectory() as tmp:
        registry = write_registry(Path(tmp), [" ".join(cell) for cell in cited])
        lane = artefact_checks.lane(registry, TIERS, checks)
    assert lane == [target for target in checks if IDS.get(target) in ids]


def test_lane_is_printed_on_one_line(tmp_path):
    done = run(
        write_registry(tmp_path, ["specs records", ""]), "lint", "check-records", "check-specs"
    )
    assert (done.returncode, done.stdout) == (0, "check-records check-specs\n")


def test_unknown_id_exits_2(tmp_path):
    done = run(write_registry(tmp_path, ["records recrod"]), "check-records")
    assert done.returncode == 2
    assert done.stdout == ""
    assert "recrod" in done.stderr
    assert len(done.stderr.splitlines()) == 1


def test_folder_without_registry_exits_2(tmp_path):
    (tmp_path / "architecture").mkdir()
    done = run(tmp_path / REGISTRY, "check-records")
    assert done.returncode == 2
    assert done.stdout == ""
    assert "artefacts.csv" in done.stderr
    assert len(done.stderr.splitlines()) == 1


def test_no_folder_prints_nothing(tmp_path):
    done = run(tmp_path / REGISTRY, "check-records")
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_script_is_installed(tmp_path):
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
            str(tmp_path),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert (tmp_path / "scripts/quality/artefact_checks.py").read_bytes() == SCRIPT.read_bytes()
