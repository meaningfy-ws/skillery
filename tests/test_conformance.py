"""conformance-and-drift stage 1: the data files and the profile check (check_profile.py)."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "skills/assurance-profile/assets"


def _rows(path: Path) -> list[list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.split("\t") for line in lines if line.strip() and not line.startswith("#")]


def test_limits_rows_are_well_formed() -> None:
    ids = {r[0] for r in _rows(ASSETS / "tiers.tsv")}
    rows = _rows(ASSETS / "limits.tsv")
    assert rows
    for row in rows:
        assert len(row) == 5, row
        id_, file, section, key, floor = row
        assert id_ in ids, row
        assert file in ("mypy.ini", ".coveragerc", ".importlinter", "Makefile"), row
        assert (section == "-") == (file == "Makefile"), row
        assert key and floor, row


def test_profile_row_enforced_everywhere() -> None:
    (row,) = [r for r in _rows(ASSETS / "tiers.tsv") if r[0] == "profile"]
    assert row[1:6] == ["make", "check-profile", "enforced", "enforced", "enforced"]


# ---- the profile check: fixture projects, the script run as `python3 S ROOT` ----------------------

SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_profile.py"
TIER_COLUMN = {"script": 3, "standard": 4, "critical": 5}

MYPY = "[mypy]\nstrict = True\n"
COVERAGERC = "[run]\nbranch = True\n\n[report]\nfail_under = 80\n"
IMPORTLINTER = "[importlinter]\nroot_package = pkg\n\n[importlinter:contract:layers]\nname = Layers\ntype = layers\n"
MAKEFILE = (
    "COV_FLAGS = --cov=pkg \\\n            --cov-fail-under=80\n"
    "CHECKS = {checks}\n"
    "ADVISORY =\n"
    "\n"
    "check-all: ## gate\n"
    "\t@ $(MAKE) -k -O -j$(JOBS) {run}\n"
)


def _tier_checks(tier: str) -> list[str]:
    col = TIER_COLUMN[tier]
    return [r[2] for r in _rows(ASSETS / "tiers.tsv") if r[1] == "make" and r[col] == "enforced"]


def make_root(tmp_path: Path, tier: str = "standard", *, checks=None, overrides=(), run="$(CHECKS)",
              mypy=MYPY, coveragerc=COVERAGERC, importlinter=IMPORTLINTER, cov_flag="80") -> Path:
    """A clean fixture project of one tier; each keyword breaks one thing."""
    names = _tier_checks(tier) if checks is None else checks
    profile = f'archetype = "product"\ntier = "{tier}"\n'
    for check, level, decision in overrides:
        profile += f'\n[[override]]\ncheck = "{check}"\nlevel = "{level}"\nreason = "because"\n'
        profile += f'decision = "{decision}"\n' if decision else ""
    (tmp_path / "quality-profile.toml").write_text(profile, encoding="utf-8")
    quality = tmp_path / "scripts/quality"
    quality.mkdir(parents=True)
    (quality / "assurance-tiers.tsv").write_bytes((ASSETS / "tiers.tsv").read_bytes())
    (quality / "assurance-limits.tsv").write_bytes((ASSETS / "limits.tsv").read_bytes())
    makefile = MAKEFILE.format(checks=" ".join(names), run=run).replace("--cov-fail-under=80", f"--cov-fail-under={cov_flag}")
    (tmp_path / "Makefile").write_text(makefile, encoding="utf-8")
    for name, text in (("mypy.ini", mypy), (".coveragerc", coveragerc), (".importlinter", importlinter)):
        if text is not None:
            (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


def run_check(root: Path):
    import subprocess
    import sys
    return subprocess.run([sys.executable, str(SCRIPT), str(root)], capture_output=True, text=True)


def test_clean_fixture_passes(tmp_path) -> None:
    for tier in TIER_COLUMN:
        (tmp_path / tier).mkdir()
        done = run_check(make_root(tmp_path / tier, tier))
        assert (done.returncode, done.stdout) == (0, ""), (tier, done.stdout, done.stderr)


def test_removed_enforced_target_fails(tmp_path) -> None:
    names = [c for c in _tier_checks("standard") if c != "check-architecture"]
    done = run_check(make_root(tmp_path, checks=names))
    assert done.returncode == 1
    assert done.stdout == "Makefile:3: layers: check-architecture is enforced (standard) but not in CHECKS\n"


def test_advisory_and_tester_rows_never_fail(tmp_path) -> None:
    # script: semgrep is advisory; critical: mutation is an enforced tester row with no target
    for tier in ("script", "critical"):
        (tmp_path / tier).mkdir()
        done = run_check(make_root(tmp_path / tier, tier))
        assert (done.returncode, done.stdout) == (0, ""), (tier, done.stdout)


def test_override_moves_requirement(tmp_path) -> None:
    (tmp_path / "up").mkdir()
    (tmp_path / "down").mkdir()
    up = run_check(make_root(tmp_path / "up", overrides=[("port-contract-tests", "enforced", "")]))
    assert up.returncode == 1
    assert "port-contract-tests: check-port-contracts is enforced (override) but not in CHECKS" in up.stdout
    names = [c for c in _tier_checks("standard") if c != "check-architecture"]
    down = run_check(make_root(tmp_path / "down", checks=names, overrides=[("layers", "advisory", "DEC-4")]))
    assert (down.returncode, down.stdout) == (0, "")


def test_check_all_without_checks_fails(tmp_path) -> None:
    done = run_check(make_root(tmp_path, run="$(MAKE) lint"))
    assert done.returncode == 1
    assert done.stdout == "Makefile:6: profile: check-all does not run CHECKS\n"


def test_raised_override_passes(tmp_path) -> None:
    names = _tier_checks("script") + ["check-semgrep"]
    done = run_check(make_root(tmp_path, "script", checks=names, overrides=[("semgrep", "enforced", "")]))
    assert (done.returncode, done.stdout) == (0, "")


LOOSENED = {
    "mypy": ({"mypy": "[mypy]\nstrict = False\n"}, "mypy.ini:2: strict-types: strict is False, the floor is True"),
    "coveragerc": ({"coveragerc": COVERAGERC.replace("80", "70")},
                   ".coveragerc:5: tests: fail_under is 70, the floor is 80"),
    "makefile": ({"cov_flag": "70"}, "Makefile:2: tests: --cov-fail-under is 70, the floor is 80"),
    "importlinter": ({"importlinter": IMPORTLINTER.replace("type = layers", "type = forbidden")},
                     ".importlinter:6: layers: type is forbidden, the floor is layers"),
}


@pytest.mark.parametrize("row", LOOSENED)
def test_loosened_key_fails(tmp_path, row) -> None:
    changes, expected = LOOSENED[row]
    done = run_check(make_root(tmp_path, **changes))
    assert (done.returncode, done.stdout) == (1, expected + "\n")


def test_missing_key_fails(tmp_path) -> None:
    done = run_check(make_root(tmp_path, mypy="[mypy]\npretty = False\n"))
    assert (done.returncode, done.stdout) == (1, "mypy.ini:1: strict-types: strict is missing, the floor is True\n")


def test_absent_limit_target_is_a_missing_finding(tmp_path) -> None:
    done = run_check(make_root(tmp_path, mypy=None))
    assert (done.returncode, done.stdout) == (1, "mypy.ini:1: strict-types: strict is missing, the floor is True\n")


def test_tightened_key_passes(tmp_path) -> None:
    done = run_check(make_root(tmp_path, coveragerc=COVERAGERC.replace("80", "90"), cov_flag="90"))
    assert (done.returncode, done.stdout) == (0, "")


def test_limit_skipped_when_not_enforced(tmp_path) -> None:
    # script: layers is off and tests is advisory, so a loosened .importlinter and floor pass
    done = run_check(make_root(tmp_path, "script", cov_flag="10", coveragerc=COVERAGERC.replace("80", "10"),
                               importlinter=IMPORTLINTER.replace("type = layers", "type = forbidden")))
    assert (done.returncode, done.stdout) == (0, "")


def _break_profile(root, text=None):
    (root / "quality-profile.toml").write_text(text, encoding="utf-8") if text else (root / "quality-profile.toml").unlink()


def _break_file(name, text=None):
    def apply(root):
        path = root / name
        path.write_text(text, encoding="utf-8") if text is not None else path.unlink()
    return apply


UNREADABLE = {
    "profile-absent": (lambda root: _break_profile(root), "quality-profile.toml"),
    "profile-malformed": (lambda root: _break_profile(root, "tier = \n"), "quality-profile.toml"),
    "registry-absent": (_break_file("scripts/quality/assurance-tiers.tsv"), "assurance-tiers.tsv"),
    "registry-malformed": (_break_file("scripts/quality/assurance-tiers.tsv", "a\tb\n"), "assurance-tiers.tsv:1"),
    "limits-absent": (_break_file("scripts/quality/assurance-limits.tsv"), "assurance-limits.tsv"),
    "limits-malformed": (_break_file("scripts/quality/assurance-limits.tsv", "a\tb\n"), "assurance-limits.tsv:1"),
    "makefile-absent": (_break_file("Makefile"), "Makefile"),
    "unknown-override-id": (
        lambda root: _break_profile(root, 'archetype = "product"\ntier = "standard"\n\n[[override]]\n'
                                          'check = "nope"\nlevel = "enforced"\nreason = "r"\n'),
        "quality-profile.toml:4: nope"),
    "registry-bad-level": (
        _break_file("scripts/quality/assurance-tiers.tsv",
                    (ASSETS / "tiers.tsv").read_text(encoding="utf-8").replace(
                        "check-architecture\toff\tenforced", "check-architecture\toff\tstrict")),
        "assurance-tiers.tsv:"),
    "override-not-a-list": (
        lambda root: _break_profile(root, 'archetype = "product"\ntier = "standard"\n\n[override]\ncheck = "layers"\n'),
        "quality-profile.toml:"),
    "override-not-a-table": (
        lambda root: _break_profile(root, 'archetype = "product"\ntier = "standard"\noverride = [1]\n'),
        "quality-profile.toml:"),
    "limit-target-is-a-directory": (lambda root: (root / "mypy.ini").unlink() or (root / "mypy.ini").mkdir(),
                                    "mypy.ini"),
    "limit-target-not-utf8": (lambda root: (root / "mypy.ini").write_bytes(b"[mypy]\nstrict = \xff\xfe\n"), "mypy.ini"),
    "checks-with-reference": (_break_file("Makefile", "CHECKS = $(OTHER) lint\ncheck-all:\n\t@ $(CHECKS)\n"),
                              "cannot read CHECKS"),
}


@pytest.mark.parametrize("case", UNREADABLE)
def test_unreadable_inputs_exit_2(tmp_path, case) -> None:
    apply, expected = UNREADABLE[case]
    root = make_root(tmp_path)
    apply(root)
    done = run_check(root)
    assert done.returncode == 2, (done.stdout, done.stderr)
    assert done.stdout == ""
    assert expected in done.stderr
    assert len(done.stderr.splitlines()) == 1


def test_missing_tomllib_exits_2(tmp_path) -> None:
    import subprocess
    import sys
    root = make_root(tmp_path)
    code = f"import sys, runpy; sys.modules['tomllib'] = None; sys.argv = ['x', {str(root)!r}]; runpy.run_path({str(SCRIPT)!r}, run_name='__main__')"
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert (done.returncode, done.stderr.strip()) == (2, "needs Python 3.11")


def test_output_sorted_and_silent_when_clean(tmp_path) -> None:
    (tmp_path / "c").mkdir()
    (tmp_path / "d").mkdir()
    clean = run_check(make_root(tmp_path / "c"))
    assert (clean.returncode, clean.stdout, clean.stderr) == (0, "", "")
    names = [c for c in _tier_checks("standard") if c not in ("check-architecture", "lint")]
    done = run_check(make_root(tmp_path / "d", checks=names, mypy="[mypy]\nstrict = False\n", run="x"))
    lines = done.stdout.splitlines()
    assert done.returncode == 1 and len(lines) == 4 and lines == sorted(lines), lines


def test_unlogged_lowering_fails(tmp_path) -> None:
    done = run_check(make_root(tmp_path, overrides=[("layers", "advisory", "")]))
    assert done.returncode == 1
    assert done.stdout == "quality-profile.toml:4: layers: lowered without a decision id\n"
