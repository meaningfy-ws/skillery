"""conformance-and-drift stage 1: the data files and the profile check (check_profile.py)."""

from dataclasses import dataclass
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
        assert key, row
        assert floor, row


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


@dataclass(frozen=True)
class _RootOptions:
    checks: object = None
    overrides: tuple = ()
    run: str = "$(CHECKS)"
    mypy: str | None = MYPY
    coveragerc: str | None = COVERAGERC
    importlinter: str | None = IMPORTLINTER
    cov_flag: str = "80"


def make_root(tmp_path: Path, tier: str = "standard", **options) -> Path:
    """A clean fixture project of one tier; each keyword breaks one thing."""
    given = _RootOptions(**options)
    names = _tier_checks(tier) if given.checks is None else given.checks
    profile = f'archetype = "product"\ntier = "{tier}"\n'
    for check, level, decision in given.overrides:
        profile += f'\n[[override]]\ncheck = "{check}"\nlevel = "{level}"\nreason = "because"\n'
        profile += f'decision = "{decision}"\n' if decision else ""
    (tmp_path / "quality-profile.toml").write_text(profile, encoding="utf-8")
    quality = tmp_path / "scripts/quality"
    quality.mkdir(parents=True)
    (quality / "assurance-tiers.tsv").write_bytes((ASSETS / "tiers.tsv").read_bytes())
    (quality / "assurance-limits.tsv").write_bytes((ASSETS / "limits.tsv").read_bytes())
    makefile = MAKEFILE.format(checks=" ".join(names), run=given.run).replace(
        "--cov-fail-under=80", f"--cov-fail-under={given.cov_flag}"
    )
    (tmp_path / "Makefile").write_text(makefile, encoding="utf-8")
    for name, text in (
        ("mypy.ini", given.mypy),
        (".coveragerc", given.coveragerc),
        (".importlinter", given.importlinter),
    ):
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
    assert (
        done.stdout
        == "Makefile:3: layers: check-architecture is enforced (standard) but not in CHECKS\n"
    )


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
    assert (
        "port-contract-tests: check-port-contracts is enforced (override) but not in CHECKS"
        in up.stdout
    )
    names = [c for c in _tier_checks("standard") if c != "check-architecture"]
    down = run_check(
        make_root(tmp_path / "down", checks=names, overrides=[("layers", "advisory", "DEC-4")])
    )
    assert (down.returncode, down.stdout) == (0, "")


def test_check_all_without_checks_fails(tmp_path) -> None:
    done = run_check(make_root(tmp_path, run="$(MAKE) lint"))
    assert done.returncode == 1
    assert done.stdout == "Makefile:6: profile: check-all does not run CHECKS\n"


def test_raised_override_passes(tmp_path) -> None:
    names = _tier_checks("script") + ["check-semgrep"]
    done = run_check(
        make_root(tmp_path, "script", checks=names, overrides=[("semgrep", "enforced", "")])
    )
    assert (done.returncode, done.stdout) == (0, "")


LOOSENED = {
    "mypy": (
        {"mypy": "[mypy]\nstrict = False\n"},
        "mypy.ini:2: strict-types: strict is False, the floor is True",
    ),
    "coveragerc": (
        {"coveragerc": COVERAGERC.replace("80", "70")},
        ".coveragerc:5: tests: fail_under is 70, the floor is 80",
    ),
    "makefile": ({"cov_flag": "70"}, "Makefile:2: tests: --cov-fail-under is 70, the floor is 80"),
    "importlinter": (
        {"importlinter": IMPORTLINTER.replace("type = layers", "type = forbidden")},
        ".importlinter:6: layers: type is forbidden, the floor is layers",
    ),
}


@pytest.mark.parametrize("row", LOOSENED)
def test_loosened_key_fails(tmp_path, row) -> None:
    changes, expected = LOOSENED[row]
    done = run_check(make_root(tmp_path, **changes))
    assert (done.returncode, done.stdout) == (1, expected + "\n")


def test_missing_key_fails(tmp_path) -> None:
    done = run_check(make_root(tmp_path, mypy="[mypy]\npretty = False\n"))
    assert (done.returncode, done.stdout) == (
        1,
        "mypy.ini:1: strict-types: strict is missing, the floor is True\n",
    )


def test_absent_limit_target_is_a_missing_finding(tmp_path) -> None:
    done = run_check(make_root(tmp_path, mypy=None))
    assert (done.returncode, done.stdout) == (
        1,
        "mypy.ini:1: strict-types: strict is missing, the floor is True\n",
    )


def test_tightened_key_passes(tmp_path) -> None:
    done = run_check(make_root(tmp_path, coveragerc=COVERAGERC.replace("80", "90"), cov_flag="90"))
    assert (done.returncode, done.stdout) == (0, "")


def test_limit_skipped_when_not_enforced(tmp_path) -> None:
    # script: layers is off and tests is advisory, so a loosened .importlinter and floor pass
    done = run_check(
        make_root(
            tmp_path,
            "script",
            cov_flag="10",
            coveragerc=COVERAGERC.replace("80", "10"),
            importlinter=IMPORTLINTER.replace("type = layers", "type = forbidden"),
        )
    )
    assert (done.returncode, done.stdout) == (0, "")


def _break_profile(root, text=None):
    (root / "quality-profile.toml").write_text(text, encoding="utf-8") if text else (
        root / "quality-profile.toml"
    ).unlink()


def _break_file(name, text=None):
    def apply(root):
        path = root / name
        path.write_text(text, encoding="utf-8") if text is not None else path.unlink()

    return apply


UNREADABLE = {
    "no-tier-and-no-style-table": (
        lambda root: _break_profile(root),
        "scripts/quality/development-styles.tsv: missing, and no tier is written: re-run the scaffold",
    ),
    "profile-malformed": (lambda root: _break_profile(root, "tier = \n"), "quality-profile.toml"),
    "tier-not-a-name": (
        lambda root: _break_profile(root, "tier = [1]\n"),
        "quality-profile.toml:1: tier: not script, standard or critical",
    ),
    "new-and-old-file": (
        _break_file("skillery-conf.toml", 'tier = "standard"\n'),
        "quality-profile.toml and skillery-conf.toml both exist",
    ),
    "agents-is-a-directory": (lambda root: (root / "AGENTS.md").mkdir(), "AGENTS.md"),
    "registry-absent": (_break_file("scripts/quality/assurance-tiers.tsv"), "assurance-tiers.tsv"),
    "registry-malformed": (
        _break_file("scripts/quality/assurance-tiers.tsv", "a\tb\n"),
        "assurance-tiers.tsv:1",
    ),
    "limits-absent": (_break_file("scripts/quality/assurance-limits.tsv"), "assurance-limits.tsv"),
    "limits-malformed": (
        _break_file("scripts/quality/assurance-limits.tsv", "a\tb\n"),
        "assurance-limits.tsv:1",
    ),
    "makefile-absent": (_break_file("Makefile"), "Makefile"),
    "unknown-override-id": (
        lambda root: _break_profile(
            root,
            'archetype = "product"\ntier = "standard"\n\n[[override]]\n'
            'check = "nope"\nlevel = "enforced"\nreason = "r"\n',
        ),
        "quality-profile.toml:4: nope",
    ),
    "registry-bad-level": (
        _break_file(
            "scripts/quality/assurance-tiers.tsv",
            (ASSETS / "tiers.tsv")
            .read_text(encoding="utf-8")
            .replace("check-architecture\toff\tenforced", "check-architecture\toff\tstrict"),
        ),
        "assurance-tiers.tsv:",
    ),
    "override-not-a-list": (
        lambda root: _break_profile(
            root, 'archetype = "product"\ntier = "standard"\n\n[override]\ncheck = "layers"\n'
        ),
        "quality-profile.toml:",
    ),
    "override-not-a-table": (
        lambda root: _break_profile(
            root, 'archetype = "product"\ntier = "standard"\noverride = [1]\n'
        ),
        "quality-profile.toml:",
    ),
    "limit-target-is-a-directory": (
        lambda root: (root / "mypy.ini").unlink() or (root / "mypy.ini").mkdir(),
        "mypy.ini",
    ),
    "limit-target-not-utf8": (
        lambda root: (root / "mypy.ini").write_bytes(b"[mypy]\nstrict = \xff\xfe\n"),
        "mypy.ini",
    ),
    "checks-with-reference": (
        _break_file("Makefile", "CHECKS = $(OTHER) lint\ncheck-all:\n\t@ $(CHECKS)\n"),
        "cannot read CHECKS",
    ),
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
    done = run_check(
        make_root(tmp_path / "d", checks=names, mypy="[mypy]\nstrict = False\n", run="x")
    )
    lines = done.stdout.splitlines()
    assert done.returncode == 1, lines
    assert len(lines) == 4, lines
    assert lines == sorted(lines), lines


NO_ID = "layers: lowered without a decision id (DEC-n, D-n or ADR-n)\n"


@pytest.mark.parametrize("decision", ["", "yes", "DEC-n", "MFY-12", "dec-4"])
def test_unlogged_lowering_fails(tmp_path, decision) -> None:
    root = make_root(tmp_path, overrides=[("layers", "advisory", decision)])
    done = run_check(root)
    assert (done.returncode, done.stdout) == (1, f"quality-profile.toml:4: {NO_ID}")


@pytest.mark.parametrize("decision", ["DEC-4", "D-4", "ADR-0004", "see ADR-12"])
def test_lowering_with_a_decision_id_passes(tmp_path, decision) -> None:
    done = run_check(make_root(tmp_path, overrides=[("layers", "advisory", decision)]))
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


def _settings(root: Path, text: str | None = None, agents: str | None = None) -> Path:
    """The fixture with the style table, `text` as its one settings file and an AGENTS.md."""
    (root / "quality-profile.toml").unlink()
    styles = ROOT / "skills/development-style/assets/styles.tsv"
    (root / "scripts/quality/development-styles.tsv").write_bytes(styles.read_bytes())
    for name, content in (("skillery-conf.toml", text), ("AGENTS.md", agents)):
        if content is not None:
            (root / name).write_text(content, encoding="utf-8")
    return root


@pytest.mark.parametrize(
    "text, tier", [(None, "standard"), ('style = "low-code"\n', "script")], ids=["none", "low-code"]
)
def test_no_tier_written_is_the_default_of_the_style(tmp_path, text, tier) -> None:
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    clean = run_check(_settings(make_root(tmp_path / "a", tier), text))
    assert (clean.returncode, clean.stdout, clean.stderr) == (0, "", "")
    done = run_check(_settings(make_root(tmp_path / "b", tier, checks=["typecheck"]), text))
    assert f"lint is enforced ({tier}) but not in CHECKS" in done.stdout


def test_override_in_the_new_file_keeps_its_line(tmp_path) -> None:
    text = '# settings\n\n[[override]]\ncheck = "layers"\nlevel = "advisory"\n'
    done = run_check(_settings(make_root(tmp_path), text))
    assert (done.returncode, done.stdout) == (
        1,
        f"skillery-conf.toml:3: {NO_ID}",
    )


TIER_LINE = "# Agents\n\n- **Assurance tier:** {} (`skillery-conf.toml`); levels\n"
AGENTS_TIER = {
    "same": ("critical", 'tier = "critical"\n', TIER_LINE.format("critical"), ""),
    "file-lost": (
        "standard",
        None,
        TIER_LINE.format("critical"),
        "AGENTS.md:3: tier: names critical, the settings give standard\n",
    ),
    "none-under-critical": (
        "critical",
        'tier = "critical"\n',
        "# Agents\n",
        "AGENTS.md:1: tier: names none, the settings give critical\n",
    ),
    "none-at-the-default": ("standard", None, "# Agents\n", ""),
    "none-at-the-default-of-the-style": ("script", 'style = "low-code"\n', "# Agents\n", ""),
    "no-agents-file": ("critical", 'tier = "critical"\n', None, ""),
}


@pytest.mark.parametrize("case", AGENTS_TIER)
def test_agents_names_the_tier_of_the_settings(tmp_path, case) -> None:
    tier, text, agents, expected = AGENTS_TIER[case]
    done = run_check(_settings(make_root(tmp_path, tier), text, agents))
    assert (done.returncode, done.stdout, done.stderr) == (int(bool(expected)), expected, "")


def test_no_style_table_skips_the_missing_tier_line(tmp_path) -> None:
    root = _settings(make_root(tmp_path, "critical"), 'tier = "critical"\n', "# Agents\n")
    (root / "scripts/quality/development-styles.tsv").unlink()
    done = run_check(root)
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


def test_the_modules_are_imported_from_the_folder_of_the_check(tmp_path) -> None:
    import subprocess
    import sys

    root = make_root(tmp_path)
    copy = root / "scripts/quality/check_profile.py"
    copy.write_bytes(SCRIPT.read_bytes())
    command = [sys.executable, str(copy), str(root)]
    for name in ("skillery_conf.py", "check_test_integrity.py"):
        without = subprocess.run(command, capture_output=True, text=True)
        needs = f"needs {name} beside it\n"
        assert (without.returncode, without.stdout, without.stderr) == (2, "", needs)
        copy.with_name(name).write_bytes(SCRIPT.with_name(name).read_bytes())
    done = subprocess.run(command, capture_output=True, text=True)
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert not list(root.rglob("__pycache__"))


# ---- the setup check (stage 2): a fixture repository against a hand-made manifest -----------------

SETUP_SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_setup.py"
PROFILE_COPY = "scripts/quality/check_profile.py"
READER_COPY = "scripts/quality/skillery_conf.py"
REGISTRY = "scripts/quality/assurance-tiers.tsv"
CRITICAL_FILES = ["Makefile", "AGENTS.md", "extra.txt"]


@dataclass(frozen=True)
class _SetupOptions:
    quality: str = "v4.6.0"
    template: str = "3.1.0"
    openspec: str | None = "2.4.2"
    profile: bool = True
    script_bytes: bytes | None = None


def make_setup(tmp_path: Path, **options) -> tuple[Path, Path]:
    """A current repository (the clean profile fixture plus pins, AGENTS.md and the profile script)
    and the manifest that describes it. Returns (root, manifest)."""
    import hashlib
    import json

    given = _SetupOptions(**options)
    (tmp_path / "repo").mkdir()
    root = make_root(tmp_path / "repo")
    with (root / "Makefile").open("a", encoding="utf-8") as handle:
        handle.write(f"QUALITY_VERSION   = {given.quality}\n")
        if given.openspec is not None:
            handle.write(f"OPENSPEC_VERSION = {given.openspec}\n")
    (root / "AGENTS.md").write_text(
        f"# Agents\n<!-- meaningfy-template-version: {given.template} -->\n", encoding="utf-8"
    )
    script = SCRIPT.read_bytes()
    (root / PROFILE_COPY).write_bytes(script if given.script_bytes is None else given.script_bytes)
    for name in ("skillery_conf.py", "check_test_integrity.py"):
        (root / "scripts/quality" / name).write_bytes(SCRIPT.with_name(name).read_bytes())
    styles = ROOT / "skills/development-style/assets/styles.tsv"
    (root / "scripts/quality/development-styles.tsv").write_bytes(styles.read_bytes())
    files = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    files.remove("quality-profile.toml")  # the manifest lists no settings file
    manifest = {
        "version": "4.6.0",
        "quality_version": "v4.6.0",
        "template_version": "3.1.0",
        "openspec_version": "2.4.2",
        "files": {"product/standard": files, "product/critical": CRITICAL_FILES},
        "scripts": {PROFILE_COPY: hashlib.sha256(script).hexdigest()},
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    if not given.profile:
        (root / "quality-profile.toml").unlink()
    return root, path


def run_setup(manifest: Path, root: Path, *flags: str):
    import subprocess
    import sys

    return subprocess.run(
        [sys.executable, str(SETUP_SCRIPT), str(manifest), str(root), *flags],
        capture_output=True,
        text=True,
    )


def test_model_left_behind(tmp_path) -> None:  # DEC-9
    import shutil
    import subprocess

    if shutil.which("bash") is None:
        pytest.skip("bash required to run scaffold.sh")
    root = tmp_path / "p"
    subprocess.run(
        [
            "bash",
            str(ROOT / "skills/project-setup/scripts/scaffold.sh"),
            "-p",
            "orders",
            "-n",
            "Order Processing",
            "-a",
            "product",
            "--assurance",
            "standard",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(root),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    manifest = ROOT / "quality/setup-manifest.json"

    def missing() -> list[str]:
        done = run_setup(manifest, root)
        assert done.returncode in (0, 1), done.stderr
        return [
            line for line in done.stdout.splitlines() if ": files: " in line and "model" in line
        ]

    assert missing() == []
    (root / "architecture/model").rename(root / "model")
    assert missing() == [
        "architecture/model/.gitkeep:1: files: missing",
        "architecture/model/schema.yaml:1: files: missing",
    ]


def test_current_repo_is_silent(tmp_path) -> None:  # INV-4
    root, manifest = make_setup(tmp_path)
    done = run_setup(manifest, root)
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


def test_older_repo_one_line_each(tmp_path) -> None:  # INV-4
    root, manifest = make_setup(
        tmp_path, quality="v4.5.0", template="3.0.0", script_bytes=b"# edited\n"
    )
    (root / ".importlinter").unlink()
    done = run_setup(manifest, root)
    assert done.returncode == 1
    assert done.stdout.splitlines() == sorted(
        [
            ".importlinter:1: files: missing",
            "AGENTS.md:2: versions: template 3.0.0 is behind 3.1.0",
            "Makefile:8: versions: QUALITY_VERSION v4.5.0 is behind v4.6.0",
            "scripts/quality/check_profile.py:1: versions: differs from 4.6.0",
        ]
    )


def test_no_settings_file_is_in_order(tmp_path) -> None:
    root, manifest = make_setup(tmp_path, profile=False)
    (root / "AGENTS.md").unlink()
    done = run_setup(manifest, root)
    assert done.returncode == 1
    assert done.stdout.splitlines() == ["AGENTS.md:1: files: missing"]


def _setup_with(tmp_path: Path, name: str, text: str | None) -> tuple[Path, Path]:
    """The fixture with `text` in the one settings file `name` (none for None), and a manifest whose
    every key lists one absent file named after it: the finding shows the key in use."""
    root, manifest = make_setup(tmp_path, profile=False)
    if text is not None:
        (root / name).write_text(text, encoding="utf-8")
    keys = [f"{a}/{t}" for a in ("product", "library") for t in TIER_COLUMN]
    _edit_manifest(manifest, lambda d: d.update(files={key: [f"of/{key}"] for key in keys}))
    return root, manifest


@pytest.mark.parametrize(
    "name, text, key",
    [
        pytest.param("skillery-conf.toml", None, "product/standard", id="no-file"),
        pytest.param(
            "skillery-conf.toml", 'archetype = "library"\n', "library/standard", id="library"
        ),
        pytest.param(
            "skillery-conf.toml", 'style = "low-code"\n', "product/script", id="tier-of-the-style"
        ),
        pytest.param(
            "quality-profile.toml",
            'archetype = "library"\ntier = "critical"\n',
            "library/critical",
            id="old-file",
        ),
    ],
)
def test_the_key_comes_from_the_settings(tmp_path, name, text, key) -> None:
    root, manifest = _setup_with(tmp_path, name, text)
    done = run_setup(manifest, root)
    assert f"of/{key}:1: files: missing" in done.stdout.splitlines()
    assert done.stdout.count(": files: ") == 1


@pytest.mark.parametrize("name", ["skillery-conf.toml", "quality-profile.toml"])
@pytest.mark.parametrize("archetype", ['"service"', '""', "[1]", '"a\\nb"'])
def test_an_unknown_archetype_never_reads_as_product(tmp_path, name, archetype) -> None:
    root, manifest = _setup_with(tmp_path, name, f'archetype = {archetype}\ntier = "standard"\n')
    done = run_setup(manifest, root)
    _exits_2_in_one_line(done)
    assert done.stdout == ""
    assert done.stderr.startswith(f"{name}:1: manifest: has no key ")


def test_no_registry_is_one_missing_file(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    _edit_manifest(manifest, lambda d: d["files"]["product/critical"].append(REGISTRY))
    _edit_manifest(manifest, lambda d: d["files"].update({"doc-only": ["Makefile"]}))
    for name in (REGISTRY, "AGENTS.md", ".importlinter"):
        (root / name).unlink()
    done = run_setup(manifest, root)
    # the files every code key lists are required: AGENTS.md, not .importlinter or extra.txt
    expected = f"AGENTS.md:1: files: missing\n{REGISTRY}:1: files: missing\n"
    assert (done.returncode, done.stdout, done.stderr) == (1, expected, "")


@pytest.mark.parametrize("flags", [(), ("--rubric",)], ids=["plain", "rubric"])
def test_unreadable_settings_exit_2_in_one_line(tmp_path, flags) -> None:
    root, manifest = make_setup(tmp_path)
    (root / "skillery-conf.toml").write_text('tier = "standard"\n', encoding="utf-8")
    done = run_setup(manifest, root, *flags)
    _exits_2_in_one_line(done)
    assert done.stdout == ""
    assert "quality-profile.toml and skillery-conf.toml both exist" in done.stderr


@pytest.mark.parametrize("flags", [(), ("--rubric",)], ids=["plain", "rubric"])
def test_the_setup_check_needs_the_reader_beside_it(tmp_path, flags) -> None:
    import subprocess
    import sys

    root, manifest = make_setup(tmp_path)
    (root / "scripts/quality/setup-rubric.tsv").write_bytes(RUBRIC.read_bytes())
    (root / READER_COPY).unlink()
    copy = root / "scripts/quality/check_setup.py"
    copy.write_bytes(SETUP_SCRIPT.read_bytes())
    command = [sys.executable, str(copy), str(manifest), str(root), *flags]
    done = subprocess.run(command, capture_output=True, text=True)
    needs = "needs skillery_conf.py beside it\n"
    assert (done.returncode, done.stdout, done.stderr) == (2, "", needs)
    outside = run_setup(manifest, root, *flags)  # the check has its reader, the repository has none
    assert (outside.returncode, outside.stderr) == (2, needs)


@pytest.mark.parametrize("flags", [(), ("--rubric",)], ids=["plain", "rubric"])
def test_the_setup_check_names_the_guard_the_profile_check_needs(tmp_path, flags) -> None:
    import subprocess
    import sys

    root, manifest = make_setup(tmp_path)
    (root / "scripts/quality/setup-rubric.tsv").write_bytes(RUBRIC.read_bytes())
    (root / "scripts/quality/check_test_integrity.py").unlink()
    copy = root / "scripts/quality/check_setup.py"  # the template's folder has the guard
    copy.write_bytes(SETUP_SCRIPT.read_bytes())
    command = [sys.executable, str(copy), str(manifest), str(root), *flags]
    done = subprocess.run(command, capture_output=True, text=True)
    assert done.returncode == 2
    assert "needs check_test_integrity.py beside it\n" in done.stderr
    assert "Traceback" not in done.stderr


def test_the_rubric_takes_the_levels_of_the_new_file(tmp_path) -> None:
    root, manifest = make_setup(tmp_path, profile=False)
    (root / "scripts/quality/setup-rubric.tsv").write_bytes(RUBRIC.read_bytes())
    text = '[[override]]\ncheck = "strict-types"\nlevel = "advisory"\ndecision = "DEC-4"\n'
    (root / "skillery-conf.toml").write_text(text, encoding="utf-8")
    done = run_setup(manifest, root, "--rubric")
    level = {r[0]: r[TIER_COLUMN["standard"]] for r in _rows(ASSETS / "tiers.tsv")}
    lines = done.stdout.splitlines()
    assert "rubric: type-strictness: advisory, 0 findings" in lines
    assert f"rubric: test-integrity: {level['integrity-guard']}, 0 findings" in lines


def _doc_only(tmp_path: Path) -> Path:
    import shutil
    import subprocess

    if shutil.which("bash") is None:
        pytest.skip("bash required to run scaffold.sh")
    root = tmp_path / "docs"
    subprocess.run(
        [
            "bash",
            str(ROOT / "skills/project-setup/scripts/scaffold.sh"),
            "-p",
            "orders",
            "-n",
            "Order Processing",
            "-a",
            "doc-only",
            "--conduct-contact",
            "a@orders.example",
            "--no-lock",
            "--target",
            str(root),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    return root


def test_fresh_doc_only_scaffold_is_silent(tmp_path) -> None:  # 935: the script the scaffold ships
    import subprocess
    import sys

    root = _doc_only(tmp_path)
    done = subprocess.run(
        [
            sys.executable,
            "scripts/quality/check_setup.py",
            str(ROOT / "quality/setup-manifest.json"),
        ],
        cwd=root,
        capture_output=True,
        text=True,
    )
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


def test_doc_only_drift_is_reported(tmp_path) -> None:  # 935
    root = _doc_only(tmp_path)
    (root / "scripts/quality/project_specs.py").unlink()
    (root / "scripts/quality/check_style.py").write_text("# edited\n", encoding="utf-8")
    done = run_setup(ROOT / "quality/setup-manifest.json", root)
    assert done.returncode == 1
    lines = done.stdout.splitlines()
    assert len(lines) == 2, lines
    assert lines[0].startswith("scripts/quality/check_style.py:1: versions: differs from ")
    assert lines[1] == "scripts/quality/project_specs.py:1: files: missing"


def test_pin_ahead_is_quiet(tmp_path) -> None:
    root, manifest = make_setup(tmp_path, quality="v4.10.0", template="3.2.0")
    done = run_setup(manifest, root)
    assert (done.returncode, done.stdout) == (0, "")


@pytest.mark.parametrize(
    "have, want, late",
    [
        ("2.4", "2.4.0", False),
        ("2.4.0", "2.4", False),
        ("2", "2.0.0", False),
        ("2.4", "2.4.1", True),
    ],
)
def test_a_short_version_equals_its_long_form(tmp_path, have, want, late) -> None:  # 814
    root, manifest = make_setup(tmp_path, openspec=have)
    _edit_manifest(manifest, lambda d: d.update(openspec_version=want))
    done = run_setup(manifest, root)
    assert (done.returncode, "OPENSPEC_VERSION" in done.stdout) == (int(late), late), done.stdout


def test_an_unknown_flag_exits_2_with_the_usage(tmp_path) -> None:  # 814
    root, manifest = make_setup(tmp_path)
    done = run_setup(manifest, root, "--fam")
    assert (done.returncode, done.stdout) == (2, "")
    assert "--fam" in done.stderr
    assert "[--fan] [--rubric]" in done.stderr


def test_a_crash_of_the_profile_check_is_not_a_finding(tmp_path) -> None:  # 814
    root, manifest = make_setup(tmp_path, script_bytes=b"raise RuntimeError('broken')\n")
    _edit_manifest(manifest, lambda d: d.update(scripts={}))
    done = run_setup(manifest, root)
    assert (done.returncode, done.stdout) == (2, "")
    assert (
        done.stderr.splitlines()[-1]
        == "scripts/quality/check_profile.py:1: profile: did not run to its end"
    )


def test_the_rubric_leaves_no_bytecode_in_the_repository(tmp_path) -> None:  # 814
    root, manifest = make_setup(tmp_path)
    (root / "scripts/quality/setup-rubric.tsv").write_bytes(RUBRIC.read_bytes())
    assert run_setup(manifest, root, "--rubric").returncode == 0
    assert not list(root.rglob("__pycache__"))


def test_bad_pin_is_a_finding(tmp_path) -> None:
    root, manifest = make_setup(tmp_path, quality="latest")
    done = run_setup(manifest, root)
    assert done.returncode == 1
    assert done.stdout == "Makefile:8: versions: QUALITY_VERSION latest is not a version\n"


def _edit_manifest(path: Path, change) -> None:
    import json

    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data), encoding="utf-8")


def _exits_2_in_one_line(done) -> None:
    assert done.returncode == 2, (done.stdout, done.stderr)
    assert "Traceback" not in done.stderr
    assert len(done.stderr.strip().splitlines()) == 1, done.stderr


@pytest.mark.parametrize(
    "name",
    [
        "dotdot-file",
        "absolute-file",
        "dotdot-script",
        "absolute-script",
        "symlink-script",
        "symlink-file",
    ],
)
def test_path_escape_exits_2(tmp_path, name) -> None:
    import os

    (tmp_path / "work").mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("secret", encoding="utf-8")
    root, manifest = make_setup(tmp_path / "work")
    os.symlink(outside, root / "link")
    key = "product/standard"
    cases = {
        "dotdot-file": lambda d: d["files"][key].append("../../outside.txt"),
        "absolute-file": lambda d: d["files"][key].append(str(outside)),
        "dotdot-script": lambda d: d["scripts"].update({"../../outside.txt": "0" * 64}),
        "absolute-script": lambda d: d["scripts"].update({str(outside): "0" * 64}),
        "symlink-script": lambda d: d["scripts"].update({"link": "0" * 64}),
        "symlink-file": lambda d: d["files"][key].append("link"),
    }
    _edit_manifest(manifest, cases[name])
    done = run_setup(manifest, root)
    _exits_2_in_one_line(done)
    assert done.stdout == "", done.stderr
    assert "outside" in done.stderr, done.stderr


def test_package_name_escape_exits_2(tmp_path) -> None:
    (tmp_path / "elsewhere/sub").mkdir(parents=True)
    (tmp_path / "elsewhere/sub/__init__.py").write_text("", encoding="utf-8")
    root, manifest = make_setup(tmp_path)
    with (root / "Makefile").open("a", encoding="utf-8") as handle:
        handle.write("PACKAGE_NAME = ../elsewhere\n")
    done = run_setup(manifest, root, "--fan")
    _exits_2_in_one_line(done)
    assert "fan:" not in done.stdout


def _bad_shape_cases():
    key = "product/standard"
    return {
        "files-int": lambda d: d["files"].update({key: 5}),
        "files-null": lambda d: d["files"].update({key: None}),
        "files-mixed": lambda d: d["files"].update({key: [1, None]}),
        "scripts-int-value": lambda d: d["scripts"].update({PROFILE_COPY: 5}),
        "pin-int": lambda d: d.update(quality_version=5),
        "pin-null": lambda d: d.update(openspec_version=None),
        "pin-list": lambda d: d.update(template_version=["3"]),
        "pin-5000-digits": lambda d: d.update(quality_version="1." + "9" * 5000),
        "pin-superscript": lambda d: d.update(quality_version="\u00b2"),
        "version-int": lambda d: d.update(version=4),
    }


@pytest.mark.parametrize("name", list(_bad_shape_cases()))
def test_manifest_shape_exits_2(tmp_path, name) -> None:
    root, manifest = make_setup(tmp_path)
    _edit_manifest(manifest, _bad_shape_cases()[name])
    _exits_2_in_one_line(run_setup(manifest, root))


def test_deeply_nested_manifest_exits_2(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    manifest.write_text("[" * 100000 + "]" * 100000, encoding="utf-8")
    _exits_2_in_one_line(run_setup(manifest, root))


def test_long_or_unicode_repo_pin_is_a_finding(tmp_path) -> None:
    for pin in ("1." + "9" * 5000, "\u00b2"):
        (tmp_path / "x").mkdir(exist_ok=True)
        root, manifest = make_setup(tmp_path / "x", quality=pin)
        done = run_setup(manifest, root)
        assert done.returncode == 1
        assert "QUALITY_VERSION" in done.stdout
        assert "is not a version" in done.stdout
        assert "Traceback" not in done.stderr
        import shutil

        shutil.rmtree(tmp_path / "x")


def test_broken_profile_script_under_rubric_exits_2(tmp_path) -> None:
    root, manifest = make_setup(tmp_path, script_bytes=b"def (\n")
    (root / "scripts/quality/setup-rubric.tsv").write_bytes(RUBRIC.read_bytes())
    done = run_setup(manifest, root, "--rubric")
    assert done.returncode == 2
    last = done.stderr.strip().splitlines()[-1]
    assert "rubric" in last
    assert "Traceback" not in last


def test_unreadable_script_is_a_finding(tmp_path) -> None:
    import os

    if os.geteuid() == 0:
        pytest.skip("root reads anything")
    root, manifest = make_setup(tmp_path)
    locked = root / "scripts/quality/tools.sha256"
    locked.write_text("x", encoding="utf-8")
    _edit_manifest(
        manifest, lambda d: d["scripts"].update({"scripts/quality/tools.sha256": "0" * 64})
    )
    locked.chmod(0)
    try:
        done = run_setup(manifest, root)
    finally:
        locked.chmod(0o644)
    assert "Traceback" not in done.stderr
    assert done.returncode == 1
    assert "scripts/quality/tools.sha256:1: versions: cannot read" in done.stdout.splitlines()


def test_empty_manifest_for_the_profile_key_exits_2(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    _edit_manifest(
        manifest,
        lambda d: d.update(
            files={"product/standard": []},
            scripts={},
            version="0",
            quality_version="0",
            template_version="0",
            openspec_version="0",
        ),
    )
    done = run_setup(manifest, root)
    _exits_2_in_one_line(done)
    assert done.stdout == ""


def test_openspec_pin_has_one_value() -> None:  # INV-6
    import json
    import re

    source = (ROOT / "openspec/openspec-version.txt").read_text(encoding="utf-8").strip()
    scaffold = re.search(
        r'^OPENSPEC_PIN="([^"]+)"',
        (ROOT / "skills/project-setup/scripts/scaffold.sh").read_text(encoding="utf-8"),
        re.M,
    ).group(1)
    template = re.search(
        r"^OPENSPEC_VERSION\s*=\s*(\S+)",
        (ROOT / "skills/project-setup/assets/templates/root/Makefile.tmpl").read_text(
            encoding="utf-8"
        ),
        re.M,
    ).group(1)
    manifest = json.loads((ROOT / "quality/setup-manifest.json").read_text(encoding="utf-8"))[
        "openspec_version"
    ]
    assert {source, scaffold, template, manifest} == {source}, (
        source,
        scaffold,
        template,
        manifest,
    )


@pytest.mark.parametrize(
    "pin, expected",
    [
        pytest.param(
            "1.4.1", "Makefile:9: versions: OPENSPEC_VERSION 1.4.1 is behind 2.4.2\n", id="behind"
        ),
        pytest.param("2.5.0", "", id="ahead"),
        pytest.param(None, "Makefile:1: versions: OPENSPEC_VERSION missing\n", id="missing"),
    ],
)
def test_openspec_pin_line(tmp_path, pin, expected) -> None:
    root, manifest = make_setup(tmp_path, openspec=pin)
    done = run_setup(manifest, root)
    assert (done.returncode, done.stdout) == (1 if expected else 0, expected)


def test_bad_manifest_exits_2(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    manifest.write_text("{not json", encoding="utf-8")
    done = run_setup(manifest, root)
    assert done.returncode == 2
    assert done.stdout == ""
    assert "manifest" in done.stderr
    manifest.write_text('{"version": "1"}', encoding="utf-8")
    assert run_setup(manifest, root).returncode == 2


def _drop_target(root: Path, target: str) -> None:
    makefile = root / "Makefile"
    makefile.write_text(
        makefile.read_text(encoding="utf-8").replace(f" {target}", "", 1), encoding="utf-8"
    )


def test_profile_lines_repeated_once(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    _drop_target(root, "check-architecture")
    own = run_check(root).stdout
    done = run_setup(manifest, root)
    assert own
    assert done.returncode == 1
    assert done.stdout == own


def _package(root: Path, files: dict[str, str]) -> None:
    """Add PACKAGE_NAME = pkg to the Makefile and the given pkg/ files."""
    with (root / "Makefile").open("a", encoding="utf-8") as handle:
        handle.write("PACKAGE_NAME = pkg\n")
    for name, text in files.items():
        path = root / "pkg" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


THREE = {
    "__init__.py": "",
    "a/__init__.py": "from pkg.b import x\nimport pkg.a.inner\nimport os\n",
    "a/deep/__init__.py": "",
    "a/deep/m.py": "from ...c import z\nfrom .. import inner\n",
    "b/__init__.py": "from ..c import y\nfrom pkg import b\n",
    "c/__init__.py": "import requests\n",
}


@pytest.mark.parametrize(
    "files, expected",
    [
        pytest.param(
            THREE,
            ["fan: pkg/a: in 0, out 2", "fan: pkg/b: in 1, out 1", "fan: pkg/c: in 2, out 0"],
            id="three-subpackages-and-a-relative-import",
        ),
    ],
)
def test_fan_counts_components(tmp_path, files, expected) -> None:
    root, manifest = make_setup(tmp_path)
    _package(root, files)
    done = run_setup(manifest, root, "--fan")
    assert (done.returncode, done.stdout.splitlines()) == (0, expected)


def test_fan_never_changes_exit(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    _package(root, THREE)
    assert run_setup(manifest, root, "--fan").returncode == 0
    (root / ".importlinter").unlink()
    plain, fan = run_setup(manifest, root), run_setup(manifest, root, "--fan")
    assert plain.returncode == fan.returncode == 1
    assert fan.stdout.startswith(plain.stdout)
    assert "fan: pkg/a: in 0, out 2" in fan.stdout


def test_fan_without_subpackages(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    _package(root, {"__init__.py": "", "main.py": "import os\n"})
    done = run_setup(manifest, root, "--fan")
    assert (done.returncode, done.stdout) == (0, "fan: no subpackages\n")
    (root / "Makefile").write_text("CHECKS =\ncheck-all:\n\t$(CHECKS)\n", encoding="utf-8")
    nameless = run_setup(manifest, root, "--fan")
    assert nameless.stdout.splitlines()[-1].startswith("fan: ")
    assert "PACKAGE_NAME" in nameless.stdout.splitlines()[-1]


RUBRIC = ASSETS / "setup-rubric.tsv"
PROFILE_RUBRIC = {
    "type-strictness": "strict-types",
    "contracts": "contracts",
    "test-integrity": "integrity-guard",
}


def test_rubric_has_sixteen_known_rows() -> None:
    rows = _rows(RUBRIC)
    assert len(rows) == 16, rows
    assert all(len(r) == 3 and all(r) for r in rows), rows
    assert len({r[0] for r in rows}) == 16
    registry = {r[0] for r in _rows(ASSETS / "tiers.tsv")}
    profile = {r[0]: r[1].removeprefix("profile:") for r in rows if r[1].startswith("profile:")}
    assert profile == PROFILE_RUBRIC
    assert set(profile.values()) <= registry
    assert [r[1] for r in rows].count("person") == 13


def test_rubric_flag_prints_each_row(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    (root / "scripts/quality/setup-rubric.tsv").write_bytes(RUBRIC.read_bytes())
    (root / "mypy.ini").write_text("[mypy]\nstrict = False\n", encoding="utf-8")
    done = run_setup(manifest, root, "--rubric")
    column = TIER_COLUMN["standard"]
    level = {r[0]: r[column] for r in _rows(ASSETS / "tiers.tsv")}
    lines = [line for line in done.stdout.splitlines() if line.startswith("rubric: ")]
    assert len(lines) == 16
    assert any(line.startswith("rubric: layout: rate by hand: ") for line in lines)
    for name, registry_id in PROFILE_RUBRIC.items():
        count = 1 if registry_id == "strict-types" else 0
        assert f"rubric: {name}: {level[registry_id]}, {count} findings" in lines
    assert done.returncode == 1  # the strict-types finding, not the rubric
    (root / "scripts/quality/setup-rubric.tsv").write_text("layout\tperson\n", encoding="utf-8")
    assert run_setup(manifest, root, "--rubric").returncode == 2


def test_exit_is_the_larger(tmp_path) -> None:
    root, manifest = make_setup(tmp_path)
    (root / ".importlinter").unlink()
    assert run_setup(manifest, root).returncode == 1  # setup 1, profile 0
    (root / ".importlinter").write_text(IMPORTLINTER, encoding="utf-8")
    _drop_target(root, "check-architecture")
    assert run_setup(manifest, root).returncode == 1  # setup 0, profile 1
    (root / "scripts/quality/assurance-tiers.tsv").write_text("a\tb\n", encoding="utf-8")
    done = run_setup(manifest, root)
    assert done.returncode == 2  # setup 0, profile 2 (the registry is malformed)
    assert "assurance-tiers.tsv" in done.stderr
    (root / ".importlinter").unlink()
    done = run_setup(manifest, root)
    assert (done.returncode, done.stdout) == (2, ".importlinter:1: files: missing\n")  # 1 and 2
