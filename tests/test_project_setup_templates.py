"""project-setup's lean templates (lean-project-templates spec, design D-13 and D-49).

Quiet gates, the thin AGENTS template, code intelligence where the agents work, the bindings check.
The probe at the end runs the real scaffold.sh into a temporary repository.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest
import tomllib
import yaml

from tests.config_resolver import environment

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/project-setup"
TPL = SKILL / "assets/templates"
SCAFFOLD = SKILL / "scripts/scaffold.sh"
PYTEST_INI = TPL / "root/pytest.ini"
MAKEFILE = TPL / "root/Makefile.tmpl"
AGENTS = TPL / "agentic/AGENTS.md.tmpl"
CLAUDE = TPL / "agentic/CLAUDE.md.tmpl"
SERENA = TPL / "root/dot-serena-project.yml.tmpl"

GATE_ROWS = ("Narrow checks", "Task gate", "Full gates", "Docs gate", "Code intelligence")

# Phrases the thin template no longer carries: each restates a skill or the global routing.
RESTATED = (
    "Authority by consent",
    "Golden thread",
    "The loop, scaled by appetite",
    "Success and failure first",
    "Never poll: run one background command",
    "Edit files with the edit tool, never a shell",
    "Read a range, not the whole file",
    "fresh session at a task boundary",
    "take the base report back",
    "Debugging → **systematic-debugging**",
    "Commits / branches / PRs → **meaningfy-git-workflow** (mechanics via",
)


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _make_target(text: str, name: str) -> str:
    """The target's line and its recipe lines (up to the next blank line)."""
    m = re.search(rf"^{re.escape(name)}:.*?(?=\n\n|\Z)", text, re.S | re.M)
    assert m, f"no target {name}"
    return m.group(0)


def _addopts(text: str) -> list[str]:
    m = re.search(r"^addopts\s*=\s*\n((?:[ \t]+.*\n)+)", text, re.M)
    assert m, "no addopts block"
    return [
        ln.strip()
        for ln in m.group(1).splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]


def test_pytest_ini_prints_a_result_not_a_log():
    opts = _addopts(_text(PYTEST_INI))
    assert opts == ["-q", "-rfE", "--strict-markers", "--tb=short"]
    assert "a gate prints its result, not its log" in _text(PYTEST_INI).lower()


def test_cov_flags_write_xml_only():
    block = re.search(r"^COV_FLAGS\s*=.*?(?=\n\n|\n#)", _text(MAKEFILE), re.S | re.M).group(0)
    assert "term-missing" not in block
    assert "--cov-report=xml:" in block
    assert "--cov=$(PACKAGE_NAME)" in block
    assert "--cov-fail-under=80" in block


def test_test_target_comment_says_why_no_table():
    above = _text(MAKEFILE).split("test: ## Run all tests")[0].rstrip().splitlines()[-2:]
    assert all(ln.startswith("#") for ln in above), above
    assert "coverage.xml" in " ".join(above)
    assert "no coverage table" in " ".join(above)


def test_reindex_target_keeps_the_agents_files_untouched():
    target = _make_target(_text(MAKEFILE), "reindex")
    assert "npx gitnexus analyze --skip-agents-md" in target


def test_agents_template_has_the_gate_shape_table():
    text = _text(AGENTS)
    assert "- **Checks:**" in text
    block = text.split("- **Checks:**", 1)[1].split("\n- **Code intelligence:**", 1)[0]
    rows = [ln.strip() for ln in block.splitlines() if ln.strip().startswith("|")]
    body = [r for r in rows if not set(r) <= set("|-: ")][1:]  # drop the header row
    assert len(body) == 5, rows
    for name, row in zip(GATE_ROWS, body, strict=False):
        assert name in row, (name, row)
    assert "`no-poll-loops`" in block
    assert "`quiet-tools`" in block
    assert "`meaningfy-core`" in block


def test_config_files_names_type_ignore_and_drops_the_hooks_line():
    text = _text(SKILL / "references/config-files.md")
    suppressions = text.split("## Suppressions", 1)[1].split("\n## ", 1)[0]
    assert "`# type: ignore[<code>]`" in suppressions
    assert "- **Hooks**" not in text
    # D-10: mypy rejects `# type: ignore[code] -- reason`; the reason follows a second `#`.
    assert "`  # -- <reason>`" in suppressions
    assert "mypy rejects" in suppressions


def test_suppression_rule_and_spec_show_the_type_ignore_form_mypy_accepts():
    # #721: the rule's message, its fixture and the living spec named the form mypy rejects (D-10).
    rule = ROOT / "quality/semgrep/suppressions/mfy-suppression-without-reason.yaml"
    spec = ROOT / "openspec/specs/quality-checks/spec.md"
    for path in (rule, rule.with_suffix(".py"), spec):
        text = _text(path)
        assert re.search(r"type: ignore\[[^\]]+\]  # -- \S", text), path
        assert not re.search(r"type: ignore\[[^\]]+\] -- ", text), path


def test_domain_no_io_forbids_standard_io():
    # S2: the standard-library clients join the contract; pathlib does not, a Path value is legal.
    text = _text(TPL / "root/dot-importlinter.tmpl")
    block = text.split("[importlinter:contract:domain-no-io]", 1)[1].split("\n[", 1)[0]
    forbidden = block.split("forbidden_modules =", 1)[1].split("\n\n", 1)[0].split()
    for module in ("socket", "subprocess", "urllib", "http"):
        assert module in forbidden
    assert "pathlib" not in forbidden


def test_coverage_counts_init_modules_so_a_library_skeleton_measures_code():
    # D-9: a library has only `__init__.py` (its `__version__`); omitting it left 0% measured.
    text = _text(TPL / "root/dot-coveragerc")
    assert "omit" not in text
    assert "__init__" not in text


def test_ratchet_asset_has_the_per_module_section_and_no_pretty():
    text = _text(TPL / "root/mypy-ratchet.ini")
    comment = text.split("[mypy-", 1)[0]
    for phrase in ("[mypy]", "make typecheck", "integrity-guard"):
        assert phrase in comment, phrase
    assert "[mypy-orders.legacy.billing,orders.legacy.export]" in text
    assert "# Ratchet, issue #123 -- remove a module once clean; never add one." in text
    for flag in (
        "disallow_untyped_defs",
        "disallow_incomplete_defs",
        "disallow_untyped_calls",
        "disallow_any_generics",
        "warn_return_any",
    ):
        assert f"{flag} = False" in text, flag
    assert "pretty" not in text
    assert "strict" not in text.split("[mypy-", 1)[1]


def test_modernizing_plan_step_ends_with_the_ratchet_asset():
    text = _text(SKILL / "references/modernizing-existing-projects.md")
    assert "add strict mypy by ratchet (`assets/templates/root/mypy-ratchet.ini`)." in text


def test_changelog_names_the_type_ignore_reason_risk():
    """The strict-typing change ships in the first release after 4.4.0, released or not."""
    since = _text(ROOT / "CHANGELOG.md").split("## [Unreleased]", 1)[1].split("\n## [4.4.0]", 1)[0]
    assert "type: ignore" in since
    assert "QUALITY_VERSION" in since


def test_narrow_checks_row_names_mypy_on_the_edited_modules():
    row = next(ln for ln in _text(AGENTS).splitlines() if "| Narrow checks |" in ln)
    clause = "`uv run mypy <edited modules>`"
    assert clause in row
    assert len(clause.encode("utf-8")) < 60
    assert "scripts/" not in row


def test_agents_template_keeps_the_gitnexus_block_at_two_points():
    text = _text(AGENTS)
    assert "npx gitnexus analyze --skip-agents-md" in text
    assert "stage start" in text
    assert "last commit" in text
    assert "GitNexus repo name" in text


@pytest.mark.parametrize("phrase", RESTATED)
def test_agents_template_does_not_restate_a_skill(phrase):
    assert phrase not in _text(AGENTS)


def test_agents_template_points_to_the_owning_skills():
    text = _text(AGENTS)
    for skill in ("epic-delivery", "guardrails", "test-strategy", "meaningfy-git-workflow"):
        assert f"`{skill}`" in text or f"**{skill}**" in text, skill


def test_agents_template_is_smaller_than_before():
    # 9426 bytes before D-13; the budget comment on its first line is the ceiling the lint enforces.
    assert len(_text(AGENTS).encode("utf-8")) < 7500


def test_claude_template_has_no_gitnexus_block_and_says_why():
    text = _text(CLAUDE)
    assert "gitnexus:start" not in text
    assert "@AGENTS.md" in text
    assert re.search(r"<!--[^>]*lint forbids the GitNexus block here[^>]*-->", text)


def test_serena_template_lists_python_and_the_worktree_note():
    text = _text(SERENA)
    doc = yaml.safe_load(
        text.replace("<<PROJECT_SLUG>>", "demo").replace("<<SERENA_EXTRA_SERVERS>>", "")
    )
    assert doc["language_servers"][0] == "python"
    assert doc["ls_workspace_folders"] == ["."]
    assert "worktree" in text
    assert "its own Serena project" in text
    assert "typescript" in text
    assert "frontend/" in text


def test_check_bindings_is_wired_into_the_quality_gate():
    text = _text(MAKEFILE)
    quality = re.search(r"^check-quality:\s*([^#\n]*?)\s*##", text, re.M).group(1).split()
    assert "check-bindings" in quality
    target = _make_target(text, "check-bindings")
    assert "gitnexus:start" in target
    assert "CLAUDE.md" in target
    assert "exit 1" in target
    assert ".PHONY" in text
    assert "check-bindings" in re.search(r"^\.PHONY:.*check-bindings.*$", text, re.M).group(0)


def test_scaffold_writes_the_serena_project():
    assert "dot-serena-project.yml.tmpl" in _text(SCAFFOLD)
    assert ".serena/project.yml" in _text(SCAFFOLD)


_SHARED: Path | None = None  # the folder of the scaffolds this run has made, one per flag set


@pytest.fixture(scope="session", autouse=True)
def _shared_scaffolds(request, tmp_path_factory):
    """One folder for the whole run: the workers of a parallel run share the parent of their own."""
    global _SHARED
    base = tmp_path_factory.getbasetemp()
    _SHARED = (base.parent if hasattr(request.config, "workerinput") else base) / "shared-scaffolds"
    _SHARED.mkdir(exist_ok=True)


def _names_its_place(tree: Path) -> bool:
    place = str(tree)
    return any(
        place in os.readlink(p)
        if p.is_symlink()
        else p.is_file() and place.encode() in p.read_bytes()
        for p in tree.rglob("*")
    )


def _run_shared(argv: list[str], **kwargs) -> subprocess.CompletedProcess:
    """`subprocess.run` of scaffold.sh: the same command, environment and day run once, each caller gets a copy.

    Two workers of a parallel run may both make the first run; one of the two scaffolds is kept.

    The script itself runs on a target that already holds files or whose path is more than plain
    characters, with `--dry-run`, with another script or tiers file, and whenever it fails. A scaffold
    whose files name its target is not kept. A caller edits its own copy: the kept one is never handed out.
    """
    target = Path(argv[argv.index("--target") + 1])
    env = kwargs.get("env") or environment()
    if (
        _SHARED is None
        or argv[1] != str(SCAFFOLD)
        or "--dry-run" in argv
        or "ASSURANCE_TIERS" in env
        or re.search(r"[^\w./-]", str(target))
        or (target.exists() and any(target.iterdir()))
    ):
        return subprocess.run(argv, **kwargs)
    flags = json.dumps(
        [
            ["<target>" if arg == str(target) else arg for arg in argv],
            sorted(item for item in env.items() if not item[0].startswith("PYTEST_")),
            sorted((name, repr(value)) for name, value in kwargs.items() if name != "env"),
            time.strftime("%Y-%m-%d"),  # the script writes the date
        ]
    )
    slot = _SHARED / hashlib.sha256(flags.encode()).hexdigest()[:24]
    if not slot.exists():
        done = subprocess.run(argv, **kwargs)
        if done.returncode == 0 and target.is_dir() and not _names_its_place(target):
            part = slot.with_suffix(f".{os.getpid()}.part")
            shutil.rmtree(part, ignore_errors=True)
            shutil.copytree(target, part / "tree", symlinks=True)
            (part / "said.json").write_text(
                json.dumps([str(target), done.stdout, done.stderr]), encoding="utf-8"
            )
            try:
                part.rename(
                    slot
                )  # whole or absent; another worker may have kept the same scaffold first
            except OSError:
                shutil.rmtree(part, ignore_errors=True)
        return done
    made_in, out, err = json.loads((slot / "said.json").read_text(encoding="utf-8"))
    target.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(target.stat().st_mode)
    shutil.copytree(slot / "tree", target, symlinks=True, dirs_exist_ok=True)
    target.chmod(mode)  # the copy brings the first caller's folder mode
    return subprocess.CompletedProcess(
        argv, 0, out.replace(made_in, str(target)), err.replace(made_in, str(target))
    )


def _scaffold(target: Path, *extra: str) -> None:
    _run_shared(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Order Processing",
            "-a",
            "product",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(target),
            "--skip-existing",
            *extra,
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )


needs_make = pytest.mark.skipif(
    shutil.which("bash") is None or shutil.which("make") is None, reason="bash and make required"
)
needs_bash = pytest.mark.skipif(
    shutil.which("bash") is None, reason="bash required to run scaffold.sh"
)

GITNEXUS_BLOCK = (
    "\n<!-- gitnexus:start -->\n# GitNexus: Code Intelligence\nblock\n<!-- gitnexus:end -->\n"
)


@needs_bash
@pytest.mark.parametrize("archetype", ["product", "library"])
def test_queries_installed(tmp_path, archetype):
    _scaffold(tmp_path, "-a", archetype)
    templates = {
        p.name: p.read_bytes() for p in (SKILL / "assets/templates/quality").glob("records-*.rq")
    }
    installed = {
        p.name: p.read_bytes() for p in (tmp_path / "scripts/quality").glob("records-*.rq")
    }
    assert len(templates) == 7
    assert installed == templates


def _bindings(repo: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["make", "check-bindings"], cwd=repo, capture_output=True, text=True)


@needs_make
def test_scaffolded_repository_passes_check_bindings(tmp_path):
    _scaffold(tmp_path)
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / "CLAUDE.md").exists()
    ok = _bindings(tmp_path)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert "no GitNexus block" in ok.stdout  # the done line


@needs_make
@pytest.mark.parametrize(
    "addition",
    [
        "\n<!-- gitnexus:start -->\nblock\n<!-- gitnexus:end -->\n",
        "\n<!-- GITNEXUS:START -->\n",
        "\n# GitNexus\n",
        "\n## GitNexus Code Intelligence\n",
        "\n###### gitnexus notes\n",
    ],
    ids=["marker", "upper-case marker", "heading", "deeper heading", "deepest heading"],
)
def test_check_bindings_fails_on_a_block_in_claude(tmp_path, addition):
    _scaffold(tmp_path)
    claude = tmp_path / "CLAUDE.md"
    claude.write_text(_text(claude) + addition, encoding="utf-8")
    bad = _bindings(tmp_path)
    assert bad.returncode != 0
    assert "CLAUDE.md" in bad.stdout + bad.stderr
    assert "AGENTS.md" in bad.stdout + bad.stderr


@needs_make
def test_check_bindings_passes_with_the_block_in_agents(tmp_path):
    _scaffold(tmp_path)
    agents = tmp_path / "AGENTS.md"
    agents.write_text(_text(agents) + GITNEXUS_BLOCK, encoding="utf-8")
    done = _bindings(tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr


@needs_make
def test_check_bindings_fails_when_agents_is_over_its_budget(tmp_path):
    _scaffold(tmp_path)
    agents = tmp_path / "AGENTS.md"
    budget = int(re.match(r"<!-- size budget: (\d+) characters -->", _text(agents)).group(1))
    agents.write_text(_text(agents) + "x" * budget, encoding="utf-8")
    bad = _bindings(tmp_path)
    assert bad.returncode != 0
    assert "AGENTS.md" in bad.stdout + bad.stderr
    assert f"budget of {budget}" in bad.stdout + bad.stderr


@needs_make
def test_check_bindings_counts_characters_not_bytes(tmp_path):
    _scaffold(tmp_path)
    agents = tmp_path / "AGENTS.md"
    first, _, rest = _text(agents).partition("\n")
    budget = int(re.match(r"<!-- size budget: (\d+) characters -->", first).group(1))
    # exactly at the budget, in two-byte characters: over in bytes, within in characters
    agents.write_text(first + "\n" + "ț" * budget, encoding="utf-8")
    done = _bindings(tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr


@needs_make
def test_check_bindings_passes_with_no_claude_file(tmp_path):
    _scaffold(tmp_path)
    (tmp_path / "CLAUDE.md").unlink()
    done = _bindings(tmp_path)
    assert done.returncode == 0
    assert done.stderr == ""


def test_check_bindings_matches_the_marker_or_a_heading_case_insensitively():
    """The template's pattern is broader than the lint's exact marker on purpose (D-54)."""
    target = _make_target(_text(MAKEFILE), "check-bindings")
    assert "grep -qiE" in target
    assert "gitnexus:start" in target
    assert "^#+ .*GitNexus" in target
    assert "CLAUDE.md" in target
    assert "exit 1" in target


def test_reindex_prints_a_progress_line():
    assert "ICON_PROGRESS" in _make_target(_text(MAKEFILE), "reindex")


def _run_scaffold(
    target: Path, *extra: str, script: Path = SCAFFOLD, name: str = "Order Processing"
):
    return _run_shared(
        [
            "bash",
            str(script),
            "-p",
            "orders",
            "-n",
            name,
            "-a",
            "product",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(target),
            *extra,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )


def _snapshot(root: Path) -> dict[str, bytes]:
    return {
        str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()
    }


@needs_bash
def test_same_flags_scaffold_once_and_each_target_gets_its_own_copy(tmp_path):
    if re.search(r"[^\w./-]", str(tmp_path)):
        pytest.skip("no scaffold is shared under a temp folder whose path needs quoting")
    first, second = tmp_path / "first", tmp_path / "second"
    one = _run_scaffold(first, name="Shared Probe")
    pristine = _snapshot(first)
    (first / "AGENTS.md").write_text("# my own edit\n", encoding="utf-8")
    two = _run_scaffold(second, name="Shared Probe")
    assert (one.returncode, two.returncode) == (0, 0), one.stderr + two.stderr
    assert _snapshot(second) == pristine, (
        "the copy is the scaffold, without the first caller's edit"
    )
    made = (first / "README.md").stat().st_mtime_ns
    assert (second / "README.md").stat().st_mtime_ns == made, (
        "the second target is a copy, not a second run"
    )
    assert two.stdout == one.stdout.replace(str(first), str(second))
    assert str(second) in two.stdout
    again = _run_scaffold(second, "--skip-existing", name="Shared Probe")
    assert "skip (exists): README.md" in again.stdout, "a filled target runs the script itself"
    spaced = tmp_path / "with space"
    assert _run_scaffold(spaced, name="Shared Probe").returncode == 0
    assert (spaced / "README.md").stat().st_mtime_ns != made, (
        "a path that needs quoting runs the script itself"
    )


@needs_bash
def test_skip_existing_rerun_is_idempotent_and_keeps_an_edit(tmp_path):
    assert _run_scaffold(tmp_path, "--skip-existing").returncode == 0
    (tmp_path / "AGENTS.md").write_text("# my own edit\n", encoding="utf-8")
    (tmp_path / ".serena/project.yml").write_text("project_name: edited\n", encoding="utf-8")
    before = _snapshot(tmp_path)
    again = _run_scaffold(tmp_path, "--skip-existing")
    assert again.returncode == 0, again.stdout + again.stderr
    assert _snapshot(tmp_path) == before
    assert "skip (exists): .serena/project.yml" in again.stdout


@needs_bash
def test_rerun_without_a_flag_and_no_terminal_fails_naming_both_flags(tmp_path):
    assert _run_scaffold(tmp_path, "--skip-existing").returncode == 0
    (tmp_path / "AGENTS.md").write_text("# my own edit\n", encoding="utf-8")
    before = _snapshot(tmp_path)
    again = _run_scaffold(tmp_path)
    assert again.returncode != 0
    message = again.stdout + again.stderr
    assert "--skip-existing" in message
    assert "--force" in message
    assert "exists" in message
    assert "--skip-existing" in message.strip().splitlines()[-1], "one clear last line"
    assert _snapshot(tmp_path) == before


@needs_bash
def test_force_restores_a_user_edit_of_the_serena_project(tmp_path):
    assert _run_scaffold(tmp_path, "--skip-existing").returncode == 0
    (tmp_path / ".serena/project.yml").write_text("project_name: edited\n", encoding="utf-8")
    assert _run_scaffold(tmp_path, "--force").returncode == 0
    assert yaml.safe_load(_text(tmp_path / ".serena/project.yml"))["project_name"] == "orders"


@needs_make
def test_target_path_with_spaces(tmp_path):
    target = tmp_path / "my repo" / "with space"
    done = _run_scaffold(target, "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    assert (target / ".serena/project.yml").exists()
    assert (target / "CLAUDE.md").exists()
    assert _bindings(target).returncode == 0


@needs_bash
def test_project_name_with_sed_metacharacters_renders_literally(tmp_path):
    name = "R&D | Orders \\ Co"
    done = _run_scaffold(tmp_path, "--skip-existing", name=name)
    assert done.returncode == 0, done.stdout + done.stderr
    assert name in _text(tmp_path / "AGENTS.md")


@needs_bash
def test_typescript_flag_and_frontend_folder_list_typescript_once(tmp_path):
    (tmp_path / "frontend").mkdir()
    assert _run_scaffold(tmp_path, "--skip-existing", "--typescript").returncode == 0
    assert yaml.safe_load(_text(tmp_path / ".serena/project.yml"))["language_servers"] == [
        "python",
        "typescript",
    ]


@needs_bash
def test_missing_template_fails_naming_the_template_and_leaves_no_temp_file(tmp_path):
    skill = tmp_path / "skill"
    shutil.copytree(SKILL, skill)
    shutil.copytree(
        ROOT / "skills/assurance-profile", tmp_path / "assurance-profile"
    )  # the registry sibling
    shutil.copytree(
        ROOT / "skills/development-style", tmp_path / "development-style"
    )  # the style data sibling
    (skill / "assets/templates/root/dot-serena-project.yml.tmpl").unlink()
    target = tmp_path / "out"
    done = _run_scaffold(target, "--skip-existing", script=skill / "scripts/scaffold.sh")
    assert done.returncode != 0
    assert "MISSING TEMPLATE" in done.stderr
    assert "dot-serena-project.yml.tmpl" in done.stderr
    assert not list(target.rglob("*.tmp"))


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash required to run scaffold.sh")
@pytest.mark.parametrize(
    "extra, servers", [((), ["python"]), (("--typescript",), ["python", "typescript"])]
)
def test_scaffold_fills_the_serena_language_servers(tmp_path, extra, servers):
    _scaffold(tmp_path, *extra)
    doc = yaml.safe_load(_text(tmp_path / ".serena/project.yml"))
    assert doc["language_servers"] == servers
    assert doc["project_name"] == "orders"


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash required to run scaffold.sh")
def test_scaffold_detects_a_frontend_folder(tmp_path):
    (tmp_path / "frontend").mkdir()
    _scaffold(tmp_path)
    assert yaml.safe_load(_text(tmp_path / ".serena/project.yml"))["language_servers"] == [
        "python",
        "typescript",
    ]


# ---- issue #197: CI is light, the local gate runs in parallel -------------------------------

CI_CODE = TPL / "ci/ci.yaml.tmpl"
CI_DOC_ONLY = TPL / "ci/ci-doc-only.yaml.tmpl"
CI_REFERENCE = SKILL / "references/ci-and-infra.md"

# What CI must not run: the full toolchain, the test suite, any artefact build.
HEAVY_CI_STEPS = (
    "make install\n",
    "make test",
    "make build",
    "make typecheck",
    "make check-architecture",
    "make check-semgrep",
    "make check-layout",
    "make check-makefile",
    "make clean-code",
    "make ci-",
    "make check-all",
    "--all-groups",
    "pytest",
)


def _ci_runs(path: Path) -> list[str]:
    doc = yaml.safe_load(_text(path).replace("<<", "").replace(">>", ""))
    return [step["run"] for job in doc["jobs"].values() for step in job["steps"] if "run" in step]


@pytest.mark.parametrize("path", [CI_CODE, CI_DOC_ONLY])
def test_ci_template_is_the_light_set_only(path):
    text = "\n".join(_ci_runs(path)) + "\n"
    for heavy in HEAVY_CI_STEPS:
        assert heavy not in text, heavy
    assert "make validate-spine" in text
    assert "make check-bindings" in text


@pytest.mark.parametrize("path", [CI_CODE, CI_DOC_ONLY])
def test_ci_sets_up_node_before_the_spec_check(path):
    """OpenSpec 2.4.2 needs Node 22.20 or later; the runner's own Node may be older (#961)."""
    doc = yaml.safe_load(_text(path).replace("<<", "").replace(">>", ""))
    before = []
    for step in doc["jobs"]["spec" if path == CI_DOC_ONLY else "lint"]["steps"]:
        if step.get("run") == "make validate-spine":
            break
        before.append(step)
    assert [x["with"]["node-version"] for x in before if "setup-node" in x.get("uses", "")] == [
        "22"
    ]


def test_code_ci_lints_and_installs_only_the_lint_group():
    runs = "\n".join(_ci_runs(CI_CODE))
    assert "make lint" in runs
    assert "make install-lint" in runs
    assert "--only-group lint" in _make_target(_text(MAKEFILE), "install-lint")


def test_ci_has_the_artefacts_job():
    """artefact-governance D-7: pull requests only, against the target branch, naming no check."""
    text = _text(CI_CODE)
    jobs = yaml.safe_load(text.replace("<<", "").replace(">>", ""))["jobs"]
    job = jobs["artefacts"]
    assert job["if"] == "github.event_name == 'pull_request'"
    assert job["env"] == {"UV_NO_SYNC": "1", "BASE": "origin/${{ github.base_ref }}"}
    checkout, setup, install, run = job["steps"]
    assert checkout["uses"].startswith("actions/checkout@")
    assert checkout["with"] == {"fetch-depth": 0}
    (lint_setup,) = [
        s for s in jobs["lint"]["steps"] if s.get("uses", "").startswith("astral-sh/setup-uv@")
    ]
    assert (setup["uses"], setup["with"]) == (lint_setup["uses"], lint_setup["with"])
    assert [install["run"], run["run"]] == ["make install-checks", "make check-artefacts"]
    header = " ".join(line.lstrip("# ") for line in text.split("\nname:", 1)[0].splitlines())
    assert "make install-checks" in header
    assert "make check-artefacts" in header
    assert "In the job `lint`, do not add a full install" in header


WORKFLOWS = ".github/workflows"


def _jobs(path: Path) -> list[str]:
    return list(yaml.safe_load(_text(path))["jobs"])


@needs_bash
@pytest.mark.parametrize("archetype", ["product", "library", "doc-only"])
def test_scaffolded_ci_is_private_by_default(tmp_path, archetype):
    """No tests on the CI of a private repository: a quick lint, and a library's publish."""
    assert _assure(tmp_path, archetype=archetype).returncode == 0
    ci = tmp_path / WORKFLOWS / "ci.yaml"
    assert _jobs(ci) == ["spec" if archetype == "doc-only" else "lint"]
    light = {"install-lint", "validate-spine", "lint", "check-bindings", "check-style"}
    assert set(re.findall(r"\bmake ([\w-]+)", "\n".join(_ci_runs(ci)))) <= light
    assert "artefacts" not in _text(ci)
    assert "PUBLIC>>" not in _text(ci)
    published = {"release.yaml"} if archetype == "library" else set()
    assert {p.name for p in (tmp_path / WORKFLOWS).iterdir()} == {"ci.yaml"} | published
    assert "- **CI of a private repository:** no tests" in _text(tmp_path / "AGENTS.md")


@needs_bash
def test_public_flag_keeps_the_artefacts_job(tmp_path):
    assert _assure(tmp_path, "--public").returncode == 0
    ci = tmp_path / WORKFLOWS / "ci.yaml"
    assert _jobs(ci) == ["lint", "artefacts"]
    assert "PUBLIC>>" not in _text(ci)


@pytest.mark.parametrize("path", [CI_CODE, CI_DOC_ONLY])
def test_ci_templates_build_and_upload_nothing(path):
    text = _text(path).lower()
    assert "upload-artifact" not in text
    assert "sonar" not in text
    assert "coverage.xml" not in text


@pytest.mark.parametrize(("path", "job"), [(CI_CODE, "lint"), (CI_DOC_ONLY, "spec")])
def test_ci_light_job_checks_the_style_once(path, job):  # development-styles 2.4, D-5
    jobs = yaml.safe_load(_text(path).replace("<<", "").replace(">>", ""))["jobs"]
    assert [step.get("run") for step in jobs[job]["steps"]].count("make check-style") == 1
    assert _ci_runs(path).count("make check-style") == 1


TIERS_TSV = ROOT / "skills/assurance-profile/assets/tiers.tsv"


def _registry_lists(tier: str) -> tuple[list[str], list[str]]:
    """CHECKS and ADVISORY derived from tiers.tsv: the make rows at that tier, in row order."""
    col = {"script": 3, "standard": 4, "critical": 5}[tier]
    rows = [
        r.split("\t")
        for r in TIERS_TSV.read_text(encoding="utf-8").splitlines()
        if r.strip() and not r.startswith("#")
    ]
    return (
        [r[2] for r in rows if r[1] == "make" and r[col] == "enforced"],
        [r[2] for r in rows if r[1] == "make" and r[col] == "advisory"],
    )


def _list_of(makefile: str, name: str) -> list[str]:
    return re.search(rf"^{name}\s*=(.*)$", makefile, re.M).group(1).split()


@needs_bash
def test_check_all_runs_separate_targets_in_parallel(tmp_path):
    text = _text(MAKEFILE)
    target = _make_target(text, "check-all")
    assert "$(MAKE) -k -O -j$(JOBS)" in target
    assert "$(CHECKS)" in target
    assert re.search(r"^JOBS \?= .*nproc.*\|\| .*echo \d", text, re.M)
    _scaffold(tmp_path)
    rendered = _text(tmp_path / "Makefile")
    checks, advisory = _registry_lists("standard")  # INV-2: no flag renders the Standard column
    assert _list_of(rendered, "CHECKS") == checks
    assert _list_of(rendered, "ADVISORY") == advisory
    assert advisory == ["check-port-contracts", "check-fit"]  # DEC-6, DEC-7: advisory at Standard
    critical = _registry_lists("critical")[0]
    assert (
        critical.index("check-port-contracts") == critical.index("check-architecture") + 1
    )  # enforced after layers
    for name in checks + advisory:
        _make_target(rendered, name)  # each stays a target of its own


def _stub_check_all(tmp_path: Path, checks: str, advisory: str) -> subprocess.CompletedProcess:
    _scaffold(tmp_path)
    (tmp_path / "stub.mk").write_text("ok:\n\t@true\nbad:\n\t@false\n", encoding="utf-8")
    env = {**environment(), "MAKEFILES": "stub.mk"}
    return subprocess.run(
        ["make", "check-all", "JOBS=1", f"CHECKS={checks}", f"ADVISORY={advisory}"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        env=env,
    )


@needs_make
def test_advisory_failure_does_not_block(tmp_path):
    out = _stub_check_all(tmp_path, "ok", "bad")
    assert out.returncode == 0, out.stdout + out.stderr
    assert out.stdout.count("advisory checks failed: bad") == 1


@needs_make
def test_enforced_failure_blocks(tmp_path):
    out = _stub_check_all(tmp_path, "bad", "")
    assert out.returncode != 0
    assert "Full verification suite passed" not in out.stdout


def test_check_all_says_which_targets_must_stay_serial():
    text = _text(MAKEFILE)
    comment = text[: text.index("\ncheck-all:")].rsplit("\n\n", 1)[-1]
    assert "coverage.xml" in comment
    assert "serial" in comment


@needs_make
def test_scaffolded_check_all_lists_the_parallel_targets(tmp_path):
    _scaffold(tmp_path)
    # The first line of a dry run is the parallel invocation. GNU make 4.3 can crash in the
    # sub-make's output sync under some sandboxes, so the targets it names are listed by a plain
    # dry run of their own (same targets, no -O) instead of through check-all's sub-make.
    out = subprocess.run(["make", "-n", "check-all"], cwd=tmp_path, capture_output=True, text=True)
    invocation = re.search(
        r"^make.* -k -O -j\d+ (lint typecheck check-architecture .+)$", out.stdout, re.M
    )
    assert invocation, out.stdout + out.stderr
    listed = subprocess.run(
        ["make", "-n", *invocation.group(1).split()], cwd=tmp_path, capture_output=True, text=True
    )
    assert listed.returncode == 0, listed.stderr
    for command in ("ruff check", "mypy", "lint-imports", "pytest", "openspec"):
        assert command in listed.stdout, command


# ---- role-rules 2.7: lane variables and the optional test-control.mk (INV-4) -----------------

GITIGNORE = TPL / "root/dot-gitignore"
LANES_FIXTURE = ROOT / "tests/fixtures/project-setup/lane-dry-runs.json"
LANES = (
    "test",
    "test-unit",
    "test-feature",
    "test-e2e",
    "test-integration",
    "test-characterisation",
    "test-fast",
    "profile-tests",
    "coverage-report",
)
# test-changed runs its recipe even under -n (it calls $(MAKE)); a stub uv makes it deterministic.
CHANGED_CASES = {
    "test-changed:fallback": ("3", ""),
    "test-changed:nothing": ("0", ""),
    "test-changed:paths": ("0", "tests/a_test.py tests/b_test.py"),
}
UV_STUB = (
    "#!/bin/sh\n"
    'case "$*" in *tests.changed*) printf "%s" "$CHANGED_OUT"; exit "${CHANGED_RC:-0}";; esac\n'
    'echo "uv $*"\n'
)


def _lane_outputs(repo: Path, stub_dir: Path) -> dict[str, str]:
    """`make -n` of every test lane in a scaffolded repository, the repository path masked."""
    stub = stub_dir / "uv"
    stub.write_text(UV_STUB, encoding="utf-8")
    stub.chmod(0o755)
    # Drop an outer make's flags (as under `make validate`): they add "Entering directory" lines.
    outer = {"MAKEFLAGS", "MFLAGS", "MAKELEVEL"}
    base_env = {k: v for k, v in environment().items() if k not in outer}
    base_env["PATH"] = f"{stub_dir}{os.pathsep}{environment()['PATH']}"

    def run(lane: str, **env: str) -> str:
        out = subprocess.run(
            ["make", "-n", lane], cwd=repo, capture_output=True, text=True, env={**base_env, **env}
        )
        return (out.stdout + out.stderr).replace(str(repo), "<REPO>")

    result = {lane: run(lane) for lane in LANES}
    for key, (rc, out) in CHANGED_CASES.items():
        result[key] = run("test-changed", CHANGED_RC=rc, CHANGED_OUT=out)
    return result


def _collapse(text: str) -> str:
    return "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines())


def test_makefile_includes_the_optional_test_control_file_and_calls_pytest_through_a_variable():
    text = _text(MAKEFILE)
    assert re.search(r"^-include test-control\.mk$", text, re.M)
    assert re.search(r"^PYTEST\s+\?= uv run pytest$", text, re.M)
    assert re.search(r"^PARALLEL\s+\?=[ \t]*$", text, re.M)
    for lane in ("test", "test-unit", "test-feature", "test-e2e", "test-integration", "test-fast"):
        assert "$(PYTEST)" in _make_target(text, lane), lane
        assert "uv run pytest" not in _make_target(text, lane), lane


def test_gitignore_ignores_the_testmon_data():
    assert re.search(r"^\.testmondata\*$", _text(GITIGNORE), re.M)


def test_gitignore_ignores_the_quiet_gate_logs():
    assert re.search(r"^\.gates/$", _text(GITIGNORE), re.M)


@needs_make
def test_every_lane_without_test_control_is_unchanged(tmp_path):
    """INV-4: no test-control.mk, so each lane's dry run equals the one recorded before the change."""
    repo = tmp_path / "repo"
    _scaffold(repo)
    assert not (repo / "test-control.mk").exists()
    recorded = json.loads(_text(LANES_FIXTURE))
    stubs = tmp_path / "bin"
    stubs.mkdir()
    # $(PARALLEL) is empty, so a lane may gain a blank: compare with runs of blanks collapsed.
    assert {k: _collapse(v) for k, v in _lane_outputs(repo, stubs).items()} == {
        k: _collapse(v) for k, v in recorded.items()
    }


QUEUE_TAG = "v0.41.0"  # newest rdf-persistence tag, read 2026-12-14 (RISK-6)
QUEUE_GIT = "https://github.com/meaningfy-ws/rdf-persistence.git"


def _queued_repo(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    """An opted-in repository and an environment with a stub uv and no CI variable."""
    repo = tmp_path / "repo"
    _scaffold(repo, "--test-queue")
    stubs = tmp_path / "bin"
    stubs.mkdir()
    (stubs / "uv").write_text(UV_STUB, encoding="utf-8")
    (stubs / "uv").chmod(0o755)
    env = {k: v for k, v in environment().items() if k != "CI"}
    return repo, {**env, "PATH": f"{stubs}{os.pathsep}{env['PATH']}"}


def _dry(repo: Path, env: dict[str, str], lane: str, **extra: str) -> str:
    out = subprocess.run(
        ["make", "-n", lane], cwd=repo, capture_output=True, text=True, env={**env, **extra}
    )
    return out.stdout + out.stderr


@needs_make
def test_a_project_opts_in_to_the_test_queue(tmp_path):
    repo, env = _queued_repo(tmp_path)
    assert (repo / "test-control.mk").is_file()
    assert "rdf_persistence_test_control.run_queue -- pytest" in _dry(repo, env, "test-fast")
    seed = _dry(repo, env, "test-seed")
    assert "run_queue --" in seed
    assert "--testmon" in seed
    # `-m` turns testmon's selection off unless forced (test-strategy, seed facts).
    assert "--testmon --testmon-forceselect" in _dry(repo, env, "test-changed")
    pyproject = _text(repo / "pyproject.toml")
    assert '"rdf-persistence-test-control==0.41.0"' in pyproject
    assert (
        f'rdf-persistence-test-control = {{ git = "{QUEUE_GIT}", tag = "{QUEUE_TAG}", subdirectory = "test-control" }}'
        in pyproject
    )
    assert f'rdf-persistence = {{ git = "{QUEUE_GIT}", tag = "{QUEUE_TAG}" }}' in pyproject
    assert "<<" not in pyproject
    assert "[tool.uv.sources]" in pyproject
    # rdf-persistence 0.41.0 pins linkml-runtime 1.12.1 (click>=8.2); an older linkml cannot resolve.
    assert '"linkml==1.12.1"' in pyproject


@needs_make
def test_a_project_does_not_opt_in_to_the_test_queue(tmp_path):
    repo = tmp_path / "repo"
    _scaffold(repo)
    assert not (repo / "test-control.mk").exists()
    pyproject = _text(repo / "pyproject.toml")
    assert "rdf-persistence" not in pyproject
    assert "tool.uv.sources" not in pyproject
    assert "<<" not in pyproject


LANE_CHECK = "tests/unit/test_lanes.py"


def _run_lane_check(repo: Path) -> subprocess.CompletedProcess:
    """The scaffolded check, run by skillery's own pytest (nothing is installed or synced)."""
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(repo / LANE_CHECK),
            "--rootdir",
            str(repo),
            "-c",
            str(repo / "pytest.ini"),
            "-p",
            "no:cacheprovider",
            "-rs",
        ],
        cwd=repo,
        capture_output=True,
        text=True,
    )


@needs_make
def test_the_queue_profile_writes_the_lane_check_and_it_passes(tmp_path):
    repo, _ = _queued_repo(tmp_path)
    assert (repo / LANE_CHECK).is_file()
    done = _run_lane_check(repo)
    assert done.returncode == 0, done.stdout + done.stderr


@needs_make
def test_no_lane_check_without_the_test_queue(tmp_path):
    repo = tmp_path / "repo"
    _scaffold(repo)
    assert not (repo / LANE_CHECK).exists()


@needs_make
@pytest.mark.parametrize(
    "lane, recipe",
    [
        ("test-serial-dist", '$(PYTEST) $(TEST_PATH) -n auto -m "unit and not quarantine"'),
        ("test-quarantined", '$(PYTEST) $(TEST_PATH) $(PARALLEL) -m "unit"'),
        (
            "test-or-unparenthesised",
            '$(PYTEST) $(TEST_PATH) $(PARALLEL) -m "unit and not quarantine or feature"',
        ),
        (
            "test-or-no-parens",
            '$(PYTEST) $(TEST_PATH) $(PARALLEL) -m "unit or feature and not quarantine"',
        ),
        ("test-single-quoted", "$(PYTEST) $(TEST_PATH) $(PARALLEL) -m 'unit'"),
        ("test-unquoted", "$(PYTEST) $(TEST_PATH) $(PARALLEL) -m unit"),
        ("test-seed-extra", '$(SEED_RUN) pytest $(TEST_PATH) --testmon -m "unit"'),
    ],
)
def test_the_lane_check_names_a_lane_added_without_its_rules(tmp_path, lane, recipe):
    repo, _ = _queued_repo(tmp_path)
    with (repo / "Makefile").open("a", encoding="utf-8") as makefile:
        makefile.write(f"\n{lane}:\n\t@ {recipe}\n")
    done = _run_lane_check(repo)
    assert done.returncode != 0
    assert f"lane {lane}" in done.stdout


@needs_make
def test_the_lane_check_names_a_failing_lane_once(tmp_path):
    repo, _ = _queued_repo(tmp_path)
    with (repo / "Makefile").open("a", encoding="utf-8") as makefile:
        makefile.write('\ntest-twice:\n\t@ $(PYTEST) a -m "unit"\n\t@ $(PYTEST) b -m "feature"\n')
    done = _run_lane_check(repo)
    assert done.returncode != 0
    assert done.stdout.count("lane test-twice") == 1


@needs_make
def test_the_lane_check_is_skipped_without_the_profile(tmp_path):
    repo, _ = _queued_repo(tmp_path)
    (repo / "test-control.mk").unlink()
    done = _run_lane_check(repo)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "skipped" in done.stdout
    assert "test-control.mk" in done.stdout


@needs_make
def test_ci_never_queues(tmp_path):
    repo, env = _queued_repo(tmp_path)
    out = _dry(repo, env, "test-fast", CI="1")
    assert "uv run pytest" in out
    assert "run_queue" not in out
    assert "@workers" not in out


# ---- test-setup-lanes: the Hypothesis profiles and the characterisation marker (P-1 to P-4) ----

PROPERTY_TEST = (
    "from hypothesis import given, strategies as st\n\n\n"
    "@given(st.integers())\n"
    "def test_property(n):\n"
    "    with open({log!r}, 'a', encoding='utf-8') as out:\n"
    "        out.write(f'{{n}}\\n')\n"
)


def _property_repo(tmp_path: Path) -> tuple[Path, Path]:
    """A scaffolded repository holding one property test that logs each example it tries."""
    pytest.importorskip("hypothesis")
    repo = tmp_path / "repo"
    _scaffold(repo)
    log = tmp_path / "examples.log"
    (repo / "tests/unit/test_prop.py").write_text(
        PROPERTY_TEST.format(log=str(log)), encoding="utf-8"
    )
    return repo, log


def _run_property(repo: Path, log: Path, *flags: str) -> list[str]:
    """Run the property test with skillery's pytest on the repository's config; return the examples."""
    log.unlink(missing_ok=True)
    done = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(repo / "tests/unit/test_prop.py"),
            "--rootdir",
            str(repo),
            "-c",
            str(repo / "pytest.ini"),
            "-p",
            "no:cacheprovider",
            *flags,
        ],
        cwd=repo,
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    return log.read_text(encoding="utf-8").splitlines()


@needs_bash
def test_a_bare_run_tries_25_examples(tmp_path):
    """P-1: the dev profile is the default."""
    repo, log = _property_repo(tmp_path)
    assert len(_run_property(repo, log)) == 25


@needs_bash
def test_the_tester_profile_tries_1000_examples(tmp_path):
    """P-3."""
    repo, log = _property_repo(tmp_path)
    assert len(_run_property(repo, log, "--hypothesis-profile=tester")) == 1000


@needs_make
def test_make_test_runs_the_same_100_examples_twice(tmp_path):
    """P-2: the flag `make -n test` prints is `gate`, and two runs with it agree."""
    repo, log = _property_repo(tmp_path)
    dry = subprocess.run(
        ["make", "-n", "test"],
        cwd=repo,
        capture_output=True,
        text=True,
        env={
            k: v for k, v in environment().items() if k not in {"MAKEFLAGS", "MFLAGS", "MAKELEVEL"}
        },
    )
    flags = re.findall(r"--hypothesis-profile=\S+", dry.stdout)
    assert flags == ["--hypothesis-profile=gate"], dry.stdout + dry.stderr
    first = _run_property(repo, log, *flags)
    second = _run_property(repo, log, *flags)
    assert len(first) == len(second) == 100
    assert first == second


def test_only_the_test_recipe_passes_a_profile():
    """L-1: one flag in Makefile.tmpl, inside `test`; none in test-control.mk."""
    makefile = _text(MAKEFILE)
    assert makefile.count("--hypothesis-profile") == 1
    assert "--hypothesis-profile=gate" in _make_target(makefile, "test")
    assert "--hypothesis-profile" not in _text(TPL / "test-queue/test-control.mk")


@needs_bash
def test_a_pin_is_selected_by_its_own_lane_and_not_by_the_fast_lanes(tmp_path):
    """P-4: tests/characterisation/ is stamped `characterisation`, which no fast lane selects."""
    repo = tmp_path / "repo"
    _scaffold(repo)
    (repo / "tests/characterisation").mkdir()
    (repo / "tests/characterisation/test_pin.py").write_text(
        "def test_pin():\n    pass\n", encoding="utf-8"
    )
    (repo / "tests/unit/test_u.py").write_text("def test_u():\n    pass\n", encoding="utf-8")

    def collected(expression: str) -> str:
        done = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "--collect-only",
                "-q",
                "-m",
                expression,
                "tests/characterisation/test_pin.py",
                "tests/unit/test_u.py",
                "--rootdir",
                str(repo),
                "-c",
                str(repo / "pytest.ini"),
                "-p",
                "no:cacheprovider",
            ],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        return done.stdout + done.stderr

    pinned = collected("characterisation and not unit")
    assert "test_pin.py" in pinned
    assert "test_u.py" not in pinned
    fast = collected("(unit or feature) and not slow")
    assert "test_u.py" in fast
    assert "test_pin.py" not in fast


def test_the_recorded_lanes_cover_every_test_lane():
    recorded = json.loads(_text(LANES_FIXTURE))
    assert set(recorded) == set(LANES) | set(CHANGED_CASES)
    assert all(recorded.values())


def test_the_gate_reference_splits_light_ci_from_the_parallel_local_gate():
    text = _text(CI_REFERENCE)
    assert "light" in text.lower()
    assert "make check-all" in text
    assert "-j" in text
    assert "result line" in text
    assert "pull request" in text.lower()


# ---- issue #230: --ui-tool records a product's UI tool (design D-6) --------------------------


def _json(path: Path) -> dict:
    return json.loads(_text(path))


@needs_bash
def test_ui_tool_playwright_python_pins_deps_and_writes_the_e2e_conftest(tmp_path):
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", "playwright")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "Python" in done.stdout
    deps = _text(tmp_path / "pyproject.toml")
    assert re.search(r'"pytest-playwright==\d+\.\d+\.\d+"', deps)
    assert re.search(r'"axe-playwright-python==\d+\.\d+\.\d+"', deps)
    conftest = _text(tmp_path / "tests/e2e/conftest.py")
    assert "UI_BASE_URL" in conftest
    assert "critical" in conftest
    assert "serious" in conftest
    makefile = _text(tmp_path / "Makefile")
    browsers = _make_target(makefile, "ui-browsers")
    assert "uv run playwright install chromium" in browsers
    assert "--with-deps" not in browsers
    assert "uv run playwright install-deps chromium" in makefile  # the CI / fresh-machine note
    assert "UI tests: Playwright (Python)" in _text(tmp_path / "AGENTS.md")
    assert not (tmp_path / "playwright.config.ts").exists()
    assert not (tmp_path / "package.json").exists()


@needs_bash
@pytest.mark.parametrize("how", ["flag", "frontend"])
def test_ui_tool_playwright_typescript_writes_config_and_package(tmp_path, how):
    extra = ["--typescript"] if how == "flag" else []
    if how == "frontend":
        (tmp_path / "frontend").mkdir()
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", "playwright", *extra)
    assert done.returncode == 0, done.stdout + done.stderr
    base = tmp_path / "frontend" if how == "frontend" else tmp_path
    config = _text(base / "playwright.config.ts")
    assert "defineBddConfig" in config
    assert "playwright-bdd" in config
    assert "retries: 0" in config
    assert "width: 1280" in config
    assert "height: 720" in config
    assert "chromium" in config
    pkg = _json(base / "package.json")
    assert set(pkg["devDependencies"]) == {
        "@playwright/test",
        "playwright-bdd",
        "@axe-core/playwright",
    }
    assert all(re.fullmatch(r"\d+\.\d+\.\d+", v) for v in pkg["devDependencies"].values())
    run = _make_target(_text(tmp_path / "Makefile"), "test-ui")
    assert "npx bddgen && npx playwright test" in run
    assert "UI tests: Playwright (TypeScript)" in _text(tmp_path / "AGENTS.md")
    assert "playwright==" not in _text(tmp_path / "pyproject.toml")
    assert not (tmp_path / "tests/e2e/conftest.py").exists()


@needs_bash
def test_ui_tool_cypress_writes_config_and_package(tmp_path):
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", "cypress")
    assert done.returncode == 0, done.stdout + done.stderr
    config = _text(tmp_path / "cypress.config.js")
    assert ".feature" in config
    assert "retries: 0" in config
    assert "await addCucumberPreprocessorPlugin(on, config)" in config
    assert "createEsbuildPlugin" in config
    assert "file:preprocessor" in config
    assert "return config" in config
    assert "cypress-axe" in _text(tmp_path / "tests/e2e/support/e2e.js")
    assert "stepDefinitions" in _text(tmp_path / ".cypress-cucumber-preprocessorrc.json")
    pkg = _json(tmp_path / "package.json")
    assert set(pkg["devDependencies"]) == {
        "cypress",
        "@badeball/cypress-cucumber-preprocessor",
        "cypress-axe",
        "@bahmutov/cypress-esbuild-preprocessor",
        "esbuild",
    }
    assert all(re.fullmatch(r"\d+\.\d+\.\d+", v) for v in pkg["devDependencies"].values())
    assert "npx cypress run" in _make_target(_text(tmp_path / "Makefile"), "test-ui")
    assert "UI tests: Cypress (JavaScript)" in _text(tmp_path / "AGENTS.md")


@needs_bash
def test_ui_tool_leaves_an_existing_package_json_and_names_the_dependencies(tmp_path):
    (tmp_path / "package.json").write_bytes(b'{"name": "mine"}\n')
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", "cypress")
    assert done.returncode == 0, done.stdout + done.stderr
    assert (tmp_path / "package.json").read_bytes() == b'{"name": "mine"}\n'
    for dep in ("cypress", "@badeball/cypress-cucumber-preprocessor", "cypress-axe"):
        assert dep in done.stdout + done.stderr
    assert "WARNING" in done.stdout + done.stderr


@needs_bash
@pytest.mark.parametrize("extra", [(), ("--ui-tool", "none")])
def test_ui_tool_none_or_default_changes_nothing(tmp_path, extra):
    done = _run_scaffold(tmp_path, "--skip-existing", *extra)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "UI tests:" not in _text(tmp_path / "AGENTS.md")
    assert "<<" not in _text(tmp_path / "AGENTS.md")
    makefile = _text(tmp_path / "Makefile")
    assert "ui-browsers" not in makefile
    assert "test-ui" not in makefile
    assert "<<" not in makefile
    assert "playwright" not in _text(tmp_path / "pyproject.toml")
    assert "<<" not in _text(tmp_path / "pyproject.toml")
    for name in (
        "package.json",
        "playwright.config.ts",
        "cypress.config.js",
        "tests/e2e/conftest.py",
    ):
        assert not (tmp_path / name).exists()


@needs_bash
@pytest.mark.parametrize("archetype", ["library", "doc-only"])
def test_ui_tool_needs_the_product_archetype(tmp_path, archetype):
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "-a",
            archetype,
            "--ui-tool",
            "playwright",
            "--no-lock",
            "--target",
            str(tmp_path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 2
    assert "--ui-tool needs the product archetype" in done.stderr
    assert not list(tmp_path.iterdir())


@needs_bash
def test_ui_tool_unknown_value_lists_the_three(tmp_path):
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", "selenium")
    assert done.returncode == 2
    assert all(v in done.stderr for v in ("playwright", "cypress", "none"))


@needs_make
@pytest.mark.parametrize("extra", [("playwright",), ("playwright", "--typescript"), ("cypress",)])
def test_scaffolded_repository_with_a_ui_tool_passes_check_bindings(tmp_path, extra):
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", *extra)
    assert done.returncode == 0, done.stdout + done.stderr
    ok = _bindings(tmp_path)
    assert ok.returncode == 0, ok.stdout + ok.stderr


def _tests_paths(config: Path) -> list[Path]:
    """Every tests/e2e path a config file names, glob tail cut off, resolved from the file's folder."""
    found = re.findall(r"""['"]((?:\.\./)*tests/e2e[^'"]*)['"]""", _text(config))
    return [(config.parent / re.split(r"[*\[{]", p)[0]).resolve() for p in found]


@needs_bash
@pytest.mark.parametrize(
    "tool, files",
    [
        ("cypress", ("cypress.config.js", ".cypress-cucumber-preprocessorrc.json")),
        ("playwright", ("playwright.config.ts",)),
    ],
)
@pytest.mark.parametrize("where", ["root", "frontend"])
def test_ui_config_paths_resolve_to_the_repository_tests_e2e(tmp_path, tool, files, where):
    extra = ["--typescript"] if tool == "playwright" and where == "root" else []
    if where == "frontend":
        (tmp_path / "frontend").mkdir()
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", tool, *extra)
    assert done.returncode == 0, done.stdout + done.stderr
    base = tmp_path / "frontend" if where == "frontend" else tmp_path
    want = (tmp_path / "tests/e2e").resolve()
    for name in files:
        paths = _tests_paths(base / name)
        assert paths, name
        assert all(p == want or want in p.parents for p in paths), (name, paths)
    assert "<<" not in "".join(_text(f) for f in base.iterdir() if f.is_file())


@needs_bash
@pytest.mark.parametrize(
    "extra", [(), ("--ui-tool", "cypress"), ("--ui-tool", "playwright", "--typescript")]
)
def test_ruff_has_the_e2e_ignore_only_for_python_playwright(tmp_path, extra):
    done = _run_scaffold(tmp_path, "--skip-existing", *extra)
    assert done.returncode == 0, done.stdout + done.stderr
    ruff = _text(tmp_path / "ruff.toml")
    assert "tests/e2e/conftest.py" not in ruff
    assert "<<" not in ruff
    assert '"tests/**/*.py" = ["PLR2004"]         # literal' in ruff


@needs_bash
def test_ruff_has_the_e2e_ignore_for_python_playwright(tmp_path):
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", "playwright")
    assert done.returncode == 0, done.stdout + done.stderr
    assert '"tests/e2e/conftest.py" = ["TID251"]' in _text(tmp_path / "ruff.toml")


def test_scaffold_leaves_no_temp_dir_or_trap():
    text = _text(SCAFFOLD)
    assert "mktemp" not in text
    assert "trap " not in text


@needs_bash
@pytest.mark.parametrize(
    "tool, kept, names",
    [
        ("playwright", "Makefile", ("ui-browsers",)),
        ("playwright", "pyproject.toml", ("pytest-playwright", "axe-playwright-python")),
        ("playwright", "AGENTS.md", ("UI tests: Playwright (Python)",)),
        ("cypress", "Makefile", ("test-ui",)),
        ("cypress", "AGENTS.md", ("UI tests: Cypress (JavaScript)",)),
    ],
)
def test_a_kept_file_that_misses_the_ui_tool_gets_a_warning(tmp_path, tool, kept, names):
    (tmp_path / kept).write_bytes(b"# mine\n")
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", tool)
    out = done.stdout + done.stderr
    assert done.returncode == 0, out
    assert (tmp_path / kept).read_bytes() == b"# mine\n"
    warning = [ln for ln in out.splitlines() if "WARNING" in ln and kept in ln]
    assert warning, out
    assert all(n in " ".join(warning) for n in names), warning


@needs_bash
def test_a_complete_ui_scaffold_prints_no_half_applied_warning(tmp_path):
    done = _run_scaffold(tmp_path, "--skip-existing", "--ui-tool", "playwright")
    assert done.returncode == 0
    assert "WARNING" not in done.stdout + done.stderr


@needs_bash
def test_a_test_under_tests_e2e_gets_the_e2e_marker_from_its_folder(tmp_path):
    assert _run_scaffold(tmp_path, "--skip-existing").returncode == 0
    (tmp_path / "tests/e2e/test_probe.py").write_text(
        "def test_probe():\n    assert True\n", encoding="utf-8"
    )

    def collected(marker: str) -> str:
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "tests/e2e",
                "-m",
                marker,
                "--collect-only",
                "-q",
                "-p",
                "no:cacheprovider",
            ],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=120,
        ).stdout

    assert "test_probe" in collected("e2e")
    assert "test_probe" not in collected("unit")


def test_pyproject_template_keeps_the_pyright_table_with_checking_off_for_serena():
    import tomllib

    text = _text(TPL / "root/pyproject.toml.tmpl")
    for placeholder, value in (
        ("<<UI_PY_DEPS>>", ""),
        ("<<TEST_QUEUE_DEPS>>", ""),
        ("<<TEST_QUEUE_SOURCES>>", ""),
        ("<<PYTHON_VERSION>>", "3.12"),
        ("<<PACKAGE>>", "mypkg"),
        ("<<PROJECT_SLUG>>", "my-proj"),
        ("<<DESCRIPTION>>", "d"),
    ):
        text = text.replace(placeholder, value)
    pyright = tomllib.loads(text)["tool"]["pyright"]
    assert pyright["include"] == ["mypkg", "tests"]
    assert pyright["pythonVersion"] == "3.12"
    assert pyright["typeCheckingMode"] == "off"  # mypy is the one checker (INV-2)


STRICT_MYPY_LINES = (
    "strict = True",
    "warn_unreachable = True",
    "plugins = pydantic.mypy",
    "enable_error_code = ignore-without-code, redundant-expr, truthy-bool, possibly-undefined",
    "pretty = False",
    "show_error_context = False",
    "mypy_path = .",
    "explicit_package_bases = True",
    "namespace_packages = True",
    "[pydantic-mypy]",
    "init_forbid_extra = True",
    "init_typed = True",
    "warn_required_dynamic_aliases = True",
    "[mypy-tests.*]",
    "disallow_untyped_defs = False",
)
IMPLIED_BY_STRICT = (
    "warn_unused_configs",
    "warn_unused_ignores",
    "warn_return_any",
    "implicit_reexport",
    "check_untyped_defs",
    "no_implicit_optional",
)


def _assert_strict_mypy(text: str) -> None:
    lines = [line.strip() for line in text.splitlines()]
    for wanted in STRICT_MYPY_LINES:
        assert wanted in lines, wanted
    for gone in IMPLIED_BY_STRICT:
        assert not any(line.startswith(gone) for line in lines), gone
    assert "no pydantic" in text.lower()
    assert "DEC-6" in text


def test_mypy_template_is_strict_with_one_line_errors():
    _assert_strict_mypy(_text(TPL / "root/mypy.ini.tmpl"))


@needs_bash
def test_scaffolded_mypy_ini_is_strict_with_one_line_errors(tmp_path):
    _scaffold(tmp_path)
    rendered = _text(tmp_path / "mypy.ini")
    assert "<<" not in rendered
    _assert_strict_mypy(rendered)


def test_typecheck_recipe_covers_the_package_and_tests():
    recipe = _make_target(_text(MAKEFILE), "typecheck")
    assert "uv run mypy $(PACKAGE_NAME) tests" in recipe


@needs_make
def test_scaffolded_typecheck_dry_run_checks_tests_and_check_all_keeps_it(tmp_path):
    _scaffold(tmp_path)
    dry = subprocess.run(["make", "-n", "typecheck"], cwd=tmp_path, capture_output=True, text=True)
    assert dry.returncode == 0, dry.stderr
    assert "uv run mypy orders tests" in dry.stdout
    all_ = subprocess.run(["make", "-n", "check-all"], cwd=tmp_path, capture_output=True, text=True)
    assert re.search(r"-j\d+ lint typecheck check-architecture ", all_.stdout), all_.stdout


@needs_bash
def test_a_doc_only_repository_asks_for_the_queue(tmp_path):
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "-a",
            "doc-only",
            "--test-queue",
            "--no-lock",
            "--target",
            str(tmp_path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 2
    assert "--test-queue needs a Python package" in done.stderr
    assert not list(tmp_path.iterdir())


@needs_bash
@pytest.mark.parametrize("archetype", ["product", "library"])
def test_test_queue_is_accepted_for_a_python_archetype(tmp_path, archetype):
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "-a",
            archetype,
            "--test-queue",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(tmp_path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 0, done.stdout + done.stderr


# ---- source-changes 3.3: the fit check and the archive step are installed (D-7) ----------------


@needs_make
def test_source_scripts_installed(tmp_path):
    for name, archetype, tier, expected in (
        ("product", "product", "standard", {"check_fit.py", "flip_records.py"}),
        ("library", "library", "standard", {"check_fit.py", "flip_records.py"}),
        ("docs", "doc-only", None, {"flip_records.py"}),
        ("script", "product", "script", {"check_fit.py"}),
    ):
        target = tmp_path / name
        done = _assure(
            target,
            *(("--assurance", tier) if tier and tier != "standard" else ()),
            archetype=archetype,
        )
        assert done.returncode == 0, done.stdout + done.stderr
        quality = target / "scripts/quality"
        assert {
            s for s in ("check_fit.py", "flip_records.py") if (quality / s).is_file()
        } == expected, name
    flipped = subprocess.run(
        ["make", "records-flip", "CHANGE=add-cache"],
        cwd=tmp_path / "product",
        capture_output=True,
        text=True,
        check=False,
    )
    assert flipped.returncode != 0
    assert "records-flip: add-cache is not archived" in flipped.stderr


# ---- assurance-profile 2.2: the --assurance flag, its refusals, a malformed registry -----------


def _assure(target: Path, *extra: str, archetype: str = "product", env: dict | None = None):
    return _run_shared(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "-a",
            archetype,
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(target),
            *extra,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
        env={**environment(), **(env or {})},
    )


@needs_bash
@pytest.mark.parametrize("tier", ["script", "standard", "critical"])
def test_lists_follow_the_registry(tmp_path, tier):  # INV-1
    done = _assure(tmp_path, "--assurance", tier)
    assert done.returncode == 0, done.stdout + done.stderr
    rendered = _text(tmp_path / "Makefile")
    checks, advisory = _registry_lists(tier)
    assert _list_of(rendered, "CHECKS") == checks
    assert _list_of(rendered, "ADVISORY") == advisory


REFUSALS = [
    (("--assurance", "gold"), "product", "script|standard|critical"),
    (("--assurance", "standard"), "doc-only", "--assurance"),
    (("--assurance", "standard", "--minimal"), "product", "--assurance"),
    (("--assurance", "script", "--ui-tool", "playwright"), "product", "--ui-tool"),
    (("--assurance", "script", "--test-queue"), "product", "--test-queue"),
    (("--assurance", "script", "--neo4j"), "product", "--neo4j"),
    (("--assurance", "script", "--deployable"), "product", "--deployable"),
]


@needs_bash
@pytest.mark.parametrize(("flags", "archetype", "named"), REFUSALS)
def test_refusals(tmp_path, flags, archetype, named):
    done = _assure(tmp_path, *flags, archetype=archetype)
    assert done.returncode == 2, done.stdout + done.stderr
    errors = [line for line in done.stderr.splitlines() if line.startswith("ERROR:")]
    assert len(errors) == 1
    assert named in errors[0]
    assert not list(tmp_path.iterdir())


@needs_bash
def test_malformed_registry_line_fails(tmp_path):
    rows = TIERS_TSV.read_text(encoding="utf-8").splitlines()
    ruff = next(i for i, r in enumerate(rows) if r.startswith("ruff\t"))
    rows[ruff] = rows[ruff].rsplit("\t", 1)[0]  # six fields
    registry = tmp_path / "reg" / "tiers.tsv"
    registry.parent.mkdir()
    registry.write_text("\n".join(rows) + "\n", encoding="utf-8")
    out = tmp_path / "out"
    done = _assure(out, env={"ASSURANCE_TIERS": str(registry)})
    assert done.returncode == 1
    assert f"tiers.tsv:{ruff + 1}: fields: expected 7, got 6" in done.stderr
    assert not out.exists() or not list(out.iterdir())


@needs_bash
def test_missing_registry_fails(tmp_path):
    gone = tmp_path / "gone" / "tiers.tsv"
    done = _assure(tmp_path / "out", env={"ASSURANCE_TIERS": str(gone)})
    assert done.returncode == 1
    assert f"MISSING: {gone} (reinstall meaningfy-building)" in done.stderr


# ---- assurance-profile 2.3: the profile file and the registry copy ------------------------------


@needs_bash
@pytest.mark.parametrize("tier", ["script", "standard", "critical"])
@pytest.mark.parametrize("archetype", ["product", "library"])
def test_profile_records_archetype_and_tier(tmp_path, tier, archetype):
    done = _assure(tmp_path, "--assurance", tier, archetype=archetype)
    assert done.returncode == 0, done.stdout + done.stderr
    differ = {"archetype": archetype, "tier": tier}.items() - DEFAULTS.items()
    assert _record(tmp_path) == dict(differ)


@needs_bash
def test_registry_copy_matches_the_skill(tmp_path):
    assert _assure(tmp_path).returncode == 0
    assert (tmp_path / "scripts/quality/assurance-tiers.tsv").read_bytes() == TIERS_TSV.read_bytes()


@needs_bash
@pytest.mark.parametrize("archetype", ["product", "library"])
def test_code_archetypes_get_the_integrity_script(tmp_path, archetype):
    done = _assure(tmp_path, archetype=archetype)
    assert done.returncode == 0, done.stdout + done.stderr
    script = tmp_path / "scripts/quality/check_test_integrity.py"
    assert script.read_bytes() == (TPL / "quality/check_test_integrity.py").read_bytes()


@needs_bash
def test_doc_only_does_not_get_the_integrity_script(tmp_path):
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(tmp_path),
            "-a",
            "doc-only",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert not (tmp_path / "scripts/quality/check_test_integrity.py").exists()


@needs_bash
def test_scaffold_installs_port_contract_check(tmp_path):
    product = tmp_path / "product"
    done = _assure(product)
    assert done.returncode == 0, done.stdout + done.stderr
    script = product / "scripts/quality/check_port_contracts.py"
    assert script.read_bytes() == (TPL / "quality/check_port_contracts.py").read_bytes()
    ran = subprocess.run(
        ["python3", str(script), "orders", "tests"], cwd=product, capture_output=True, text=True
    )
    assert ran.returncode == 0, ran.stdout + ran.stderr  # the fresh skeleton has no finding
    doc = tmp_path / "doc"
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(doc),
            "-a",
            "doc-only",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert not (doc / "scripts/quality/check_port_contracts.py").exists()


@needs_bash
@pytest.mark.parametrize("extra", [("-a", "doc-only"), ("--minimal",)])
def test_no_profile_for_doc_only_or_minimal(tmp_path, extra):
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "--no-lock",
            "--no-docs",
            "--no-infra",
            "--target",
            str(tmp_path),
            *extra,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert not (tmp_path / "quality-profile.toml").exists()
    assert not (tmp_path / "scripts/quality/assurance-tiers.tsv").exists()


# ---- assurance-profile 2.4: existing profile, Makefile and registry --------------------------------


def _profile(target: Path, body: str) -> Path:
    target.mkdir(parents=True, exist_ok=True)
    path = target / "quality-profile.toml"
    path.write_text(body, encoding="utf-8")
    return path


@needs_bash
def test_conflicting_flag_is_refused(tmp_path):  # INV-4
    _profile(tmp_path, 'archetype = "product"\ntier = "script"\n')
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, "--assurance", "standard", "--skip-existing")
    assert done.returncode == 2
    assert "script" in done.stderr
    assert "standard" in done.stderr
    assert _snapshot(tmp_path) == before


@needs_bash
def test_existing_tier_is_used_without_flag(tmp_path):
    _profile(tmp_path, 'archetype = "product"\ntier = "script"\n')
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    checks, advisory = _registry_lists("script")
    rendered = _text(tmp_path / "Makefile")
    assert (_list_of(rendered, "CHECKS"), _list_of(rendered, "ADVISORY")) == (checks, advisory)


@needs_bash
def test_unreadable_tier_is_refused(tmp_path):
    _profile(tmp_path, 'archetype = "product"\ntier = "gold"\n')
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 2
    assert 'tier = "script|standard|critical"' in done.stderr
    assert not (tmp_path / "Makefile").exists()


@needs_bash
def test_overrides_print_a_note(tmp_path):
    _profile(
        tmp_path,
        'archetype = "product"\ntier = "standard"\n[[override]]\ncheck = "tests"\nlevel = "advisory"\n',
    )
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "NOTE:" in done.stdout
    assert "[[override]]" in done.stdout


@needs_bash
def test_deleted_profile_is_not_rewritten_and_warns(tmp_path):  # INV-4
    _old_files(tmp_path, "--assurance", "script")
    (tmp_path / "quality-profile.toml").unlink()
    done = _assure(tmp_path, "--assurance", "standard", "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    assert not (tmp_path / "quality-profile.toml").exists()  # nothing beside the one left (DD-17)
    assert _record(tmp_path) == {}
    assert "WARNING: Makefile" in done.stdout  # the kept Makefile still holds Script's lists


@needs_bash
@pytest.mark.parametrize("tier", ["script", "standard", "critical"])
def test_force_rerun_renders_same_lists(tmp_path, tier):  # INV-1
    assert _assure(tmp_path, "--assurance", tier).returncode == 0
    first = _text(tmp_path / "Makefile")
    again = _assure(tmp_path, "--force")
    assert again.returncode == 0, again.stdout + again.stderr
    assert _text(tmp_path / "Makefile") == first
    assert "WARNING" not in again.stdout


@needs_bash
@pytest.mark.parametrize(
    "mode", [("--force",), ("--skip-existing",), ("--dry-run",), ("--minimal", "--force")]
)
@pytest.mark.parametrize("setup", [(), ("--style", "low-code")], ids=["default", "low-code"])
def test_a_rerun_keeps_the_two_old_files_and_the_overrides(tmp_path, setup, mode):
    _old_files(tmp_path, *setup)
    profile = tmp_path / "quality-profile.toml"
    text = _text(profile) + '\n[[override]]\ncheck = "mutation"\nlevel = "enforced"\n'
    profile.write_text(text, encoding="utf-8")
    before = {name: (tmp_path / name).read_bytes() for name in OLD_FILES}
    again = _assure(tmp_path, *mode)
    assert again.returncode == 0, again.stdout + again.stderr
    assert {name: (tmp_path / name).read_bytes() for name in OLD_FILES} == before
    assert not (tmp_path / CONF).exists()
    assert not [n for n in OLD_FILES if f"  = keep   {n}" not in again.stdout.splitlines()]


# ---- 1191: a re-run follows the recorded archetype and the recorded overrides -----------


def _rerun(target: Path, *extra: str):
    """A scaffold run without `-a`."""
    command = ["bash", str(SCAFFOLD), "-p", "orders", "-n", "Orders", "--no-lock", "--no-docs"]
    return subprocess.run(
        [*command, "--target", str(target), *extra], cwd=ROOT, capture_output=True, text=True
    )


@needs_bash
@pytest.mark.parametrize("name", ["skillery-conf.toml", "quality-profile.toml"])
def test_a_rerun_without_the_flag_keeps_a_library(tmp_path, name):  # 1191
    assert _assure(tmp_path, archetype="library").returncode == 0
    (tmp_path / CONF).unlink()
    _settings(tmp_path, {name: 'archetype = "library"\ntier = "standard"\n'})
    before = _snapshot(tmp_path)
    again = _rerun(tmp_path, "--skip-existing")
    assert again.returncode == 0, again.stdout + again.stderr
    assert "archetype: library" in again.stdout
    assert _snapshot(tmp_path) == before


@needs_bash
def test_a_given_archetype_wins_over_the_recorded_one(tmp_path):  # 1191
    _settings(tmp_path, {CONF: 'archetype = "library"\n'})
    again = _rerun(tmp_path, "-a", "product", "--skip-existing")
    assert again.returncode == 0, again.stdout + again.stderr
    assert "archetype: product" in again.stdout
    assert _text(tmp_path / CONF) == 'archetype = "library"\n'


@needs_bash
def test_an_unknown_recorded_archetype_stops_the_run_and_names_the_file(tmp_path):  # 1191
    _settings(tmp_path, {CONF: 'archetype = "libary"\n'})
    before = _snapshot(tmp_path)
    done = _rerun(tmp_path, "--skip-existing")
    assert (done.returncode, len(done.stderr.splitlines())) == (2, 1), done.stderr
    assert "libary" in done.stderr
    assert CONF in done.stderr
    assert _snapshot(tmp_path) == before


RAISED_AND_LOWERED = """
[[override]]
check = "port-contract-tests"
level = "enforced"

[[override]]
check = "tests"
level = "advisory"
decision = "DEC-1"

[[override]]
check = "layout"
level = "off"
decision = "DEC-2"
"""


@needs_make
@pytest.mark.parametrize("name", ["skillery-conf.toml", "quality-profile.toml"])
def test_following_the_gate_list_warning_keeps_the_overrides(tmp_path, name):  # 1191
    assert _assure(tmp_path).returncode == 0
    _settings(tmp_path, {name: 'tier = "standard"\n' + RAISED_AND_LOWERED})
    warning = r"WARNING: Makefile .*: set CHECKS = (.*) and ADVISORY = (.*)"
    [(checks, advisory)] = re.findall(warning, _assure(tmp_path, "--skip-existing").stdout)
    enforced, reported = _registry_lists("standard")
    moved = {"test", "check-layout"}
    assert set(checks.split()) == {*enforced, "check-port-contracts"} - moved
    assert set(advisory.split()) == {*reported, "test"} - {"check-port-contracts"}
    makefile = _text(tmp_path / "Makefile")
    makefile = re.sub(r"(?m)^CHECKS = .*$", f"CHECKS = {checks}", makefile)
    makefile = re.sub(r"(?m)^ADVISORY = .*$", f"ADVISORY = {advisory}", makefile)
    (tmp_path / "Makefile").write_text(makefile, encoding="utf-8")
    profile = _make_in(tmp_path, dict(environment()), "check-profile")
    assert profile.returncode == 0, profile.stdout + profile.stderr
    again = _assure(tmp_path, "--skip-existing")
    assert "WARNING: Makefile" not in again.stdout, again.stdout


# ---- one-config-file 2.2, 2.3: the scaffold reads the settings with `show`, writes them with `init` --

CONF = "skillery-conf.toml"
OLD_FILES = ("development-style.toml", "quality-profile.toml")
DEFAULTS = {"style": "engineered", "tier": "standard", "archetype": "product"}


def _record(repo: Path) -> dict:
    """The settings the scaffold recorded: empty where all is default and it wrote no file."""
    return tomllib.loads(_text(repo / CONF)) if (repo / CONF).exists() else {}


def _old_files(repo: Path, *setup: str) -> None:
    """A scaffolded repository with the two old files of 5.5 in place of what this scaffold records."""
    done = _assure(repo, *setup)
    assert done.returncode == 0, done.stdout + done.stderr
    given = {**DEFAULTS, **_record(repo)}
    if given["style"] != "engineered" and "tier" not in _record(repo):
        given["tier"] = "script"
    (repo / CONF).unlink(missing_ok=True)
    gate = '\n[[gate]]\noutcome = "setup"\nto = "{style}"\ndate = "2026-01-01"\n'
    style = 'style = "{style}"\n' + gate
    profile = 'archetype = "{archetype}"\ntier = "{tier}"\n'
    for name, body in zip(OLD_FILES, (style, profile), strict=True):
        (repo / name).write_text(body.format(**given), encoding="utf-8")


@needs_make
def test_a_default_product_has_no_settings_file_and_passes_its_checks(tmp_path):
    done = _assure(tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    assert not [name for name in (CONF, *OLD_FILES) if (tmp_path / name).exists()]
    args = ("check-all", "JOBS=1", "CHECKS=check-profile", "ADVISORY=")
    ran = _make_in(tmp_path, dict(environment()), *args)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert "Full verification suite passed" in ran.stdout


@needs_bash
@pytest.mark.parametrize(
    ("flags", "keys"),
    [
        (
            ("-a", "library", "--assurance", "critical"),
            {"tier": "critical", "archetype": "library"},
        ),
        (("-a", "library"), {"archetype": "library"}),
        (("--style", "low-code", "--assurance", "script"), {"style": "low-code"}),
        (("--style", "low-code", "-a", "doc-only"), {"style": "low-code"}),
        (("--style", "low-code", "--minimal", "-a", "library"), {"style": "low-code"}),
    ],
)
def test_the_settings_hold_only_what_differs(tmp_path, flags, keys):  # D-2
    done = _assure(tmp_path, *flags)
    assert done.returncode == 0, done.stdout + done.stderr
    recorded = _record(tmp_path)
    assert len(recorded.pop("gate", [])) == ("style" in keys)
    assert recorded == keys
    assert not [name for name in OLD_FILES if (tmp_path / name).exists()]


@needs_bash
def test_settings_that_cannot_be_written_stop_the_run_first(tmp_path):
    env = _python3(tmp_path / "bin", 'echo "needs Python 3.11" >&2; exit 2')
    done = _assure(tmp_path / "repo", "--style", "low-code", env=env)
    assert (done.returncode, done.stderr) == (2, "needs Python 3.11\n")
    assert not _snapshot(tmp_path / "repo")


@needs_bash
def test_a_kept_tier_line_that_names_the_old_file_gets_no_warning(tmp_path):
    line = "- **Assurance tier:** standard (`quality-profile.toml`); my own words\n"
    (tmp_path / "AGENTS.md").write_text(line, encoding="utf-8")
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "without the tier line" not in done.stdout


def _settings(target: Path, files: dict[str, str]) -> None:
    for name, body in files.items():
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        (target / name).write_text(body, encoding="utf-8")


def _python3(folder: Path, body: str) -> dict:
    """An environment whose `python3` is this shell script."""
    folder.mkdir()
    stub = folder / "python3"
    stub.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    stub.chmod(0o755)
    return {"PATH": f"{folder}{os.pathsep}{environment()['PATH']}"}


@needs_bash
@pytest.mark.parametrize("mode", ["--force", "--skip-existing", "--dry-run", "--minimal"])
def test_the_new_settings_file_is_read_and_kept(tmp_path, mode):
    text = 'tier = "critical"\n\n[[override]]\ncheck = "tests"\nlevel = "advisory"\n'
    _settings(tmp_path, {CONF: text})
    done = _assure(tmp_path, mode, "--style", "engineered")
    assert done.returncode == 0, done.stdout + done.stderr
    assert _text(tmp_path / CONF) == text
    assert done.stdout.splitlines().count(f"  = keep   {CONF}") == 1
    assert not [name for name in OLD_FILES if (tmp_path / name).exists() or name in done.stdout]
    if mode != "--minimal":
        assert f"NOTE: {CONF} has [[override]] tables" in done.stdout
    if mode == "--force":
        rendered = _text(tmp_path / "Makefile")
        lists = (_list_of(rendered, "CHECKS"), _list_of(rendered, "ADVISORY"))
        assert lists == _registry_lists("critical")


@needs_bash
@pytest.mark.parametrize("flags", [("--force",), ("--minimal",), ("-a", "doc-only")])
@pytest.mark.parametrize(
    ("name", "body"),
    [
        (CONF, None),
        (CONF, 'tier = "critical\n'),
        (CONF, 'teir = "critical"\n'),
        (CONF, 'tier = "gold"\n'),
        (CONF, 'style = "waterfall"\n'),
        ("quality-profile.toml", None),
        ("quality-profile.toml", 'tier = "critical\n'),
    ],
    ids=["link", "malformed", "unknown-key", "tier", "style", "old-link", "old-malformed"],
)
def test_unreadable_settings_stop_the_run(tmp_path, flags, name, body):  # INV-3
    path = tmp_path / name
    path.symlink_to("absent") if body is None else path.write_text(body, encoding="utf-8")
    done = _assure(tmp_path, *flags)
    assert (done.returncode, len(done.stderr.splitlines())) == (2, 1), done.stderr
    assert name in done.stderr
    assert list(tmp_path.iterdir()) == [path]


@needs_bash
def test_both_generations_stop_the_run(tmp_path):
    files = {CONF: 'tier = "critical"\n', "quality-profile.toml": 'tier = "standard"\n'}
    _settings(tmp_path, files)
    done = _assure(tmp_path, "--force")
    assert done.returncode == 2, done.stdout + done.stderr
    assert "both exist" in done.stderr
    assert _snapshot(tmp_path) == {name: body.encode() for name, body in files.items()}


@needs_bash
def test_default_tier_of_a_set_up_repository_wins(tmp_path):
    _settings(tmp_path, {"scripts/quality/assurance-tiers.tsv": _text(TIERS_TSV)})
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, "--assurance", "critical", "--skip-existing")
    assert done.returncode == 2, done.stdout + done.stderr
    assert "standard" in done.stderr
    assert "critical" in done.stderr
    assert _snapshot(tmp_path) == before


@needs_bash
@pytest.mark.parametrize(
    ("files", "flags", "line"),
    [
        ({CONF: 'style = "low-code"\n'}, ("--assurance", "standard"), 'tier = "standard"'),
        ({CONF: 'tier = "critical"\n'}, ("-a", "library"), 'archetype = "library"'),
        (
            {"quality-profile.toml": 'archetype = "product"\n'},
            ("--assurance", "critical"),
            'tier = "critical"',
        ),
    ],
    ids=["new-tier", "new-archetype", "old-tier"],
)
def test_settings_that_lack_a_needed_line_stop_the_run(tmp_path, files, flags, line):
    _settings(tmp_path, files)
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, "--force", *flags)
    assert (done.returncode, len(done.stderr.splitlines())) == (2, 1), done.stderr
    assert line in done.stderr
    assert ("skillery_conf.py move" in done.stderr) == (CONF not in files)
    assert _snapshot(tmp_path) == before


@needs_bash
@pytest.mark.parametrize("own_reader", [False, True])
def test_old_settings_files_get_the_move_note(tmp_path, own_reader):
    repo = tmp_path / "my repo"
    _settings(repo, {"quality-profile.toml": 'archetype = "library"\ntier = "critical"\n'})
    reader = TPL / "quality/skillery_conf.py"
    if own_reader:
        _settings(repo, {"scripts/quality/skillery_conf.py": _text(reader)})
        reader = repo / "scripts/quality/skillery_conf.py"
    done = _assure(repo, "--minimal")
    assert done.returncode == 0, done.stdout + done.stderr
    note = r"^NOTE: optional, in a pull request of its own: move the old settings files: (.*)$"
    [command] = re.findall(note, done.stdout, re.MULTILINE)
    words = shlex.split(command)
    assert Path(words[1]).resolve() == reader.resolve()
    moved = subprocess.run(["bash", "-c", command], cwd=ROOT, capture_output=True, text=True)
    assert moved.returncode == 0, moved.stderr
    assert tomllib.loads(_text(repo / CONF)) == {"archetype": "library", "tier": "critical"}


@needs_bash
def test_a_target_without_settings_needs_no_python(tmp_path):
    done = _assure(tmp_path / "repo", env=_python3(tmp_path / "bin", "exit 9"))
    assert done.returncode == 0, done.stdout + done.stderr
    assert "NOTE: move" not in done.stdout


@needs_bash
def test_an_older_python_cannot_read_the_settings(tmp_path):
    repo = tmp_path / "repo"
    _settings(repo, {CONF: 'tier = "critical"\n'})
    before = _snapshot(repo)
    env = _python3(tmp_path / "bin", 'echo "needs Python 3.11" >&2; exit 2')
    done = _assure(repo, "--force", env=env)
    assert (done.returncode, done.stderr) == (2, "needs Python 3.11\n")
    assert _snapshot(repo) == before


def _edited_registry(tmp_path: Path, edit) -> dict:
    rows = TIERS_TSV.read_text(encoding="utf-8").splitlines()
    registry = tmp_path / "reg" / "tiers.tsv"
    registry.parent.mkdir()
    registry.write_text("\n".join(edit(rows)) + "\n", encoding="utf-8")
    return {"ASSURANCE_TIERS": str(registry)}


@needs_bash
def test_edited_row_moves_list(tmp_path):  # INV-1
    def lower_layers(rows: list[str]) -> list[str]:  # layers: Standard enforced -> advisory
        return [
            r.replace("\tenforced\tenforced\t", "\tadvisory\tenforced\t")
            if r.startswith("layers\t")
            else r
            for r in rows
        ]

    env = _edited_registry(tmp_path, lower_layers)
    out = tmp_path / "out"
    assert _assure(out, env=env).returncode == 0
    rendered = _text(out / "Makefile")
    assert "check-architecture" not in _list_of(rendered, "CHECKS")
    assert "check-architecture" in _list_of(rendered, "ADVISORY")


@needs_bash
def test_script_skeleton(tmp_path):  # D-5; Standard and Critical keep the full skeleton
    done = _assure(tmp_path / "s", "--assurance", "script", "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    s = tmp_path / "s"
    for absent in (
        "openspec",
        ".importlinter",
        "orders/domain",
        "orders/adapters",
        "orders/services",
        "orders/entrypoints",
        "orders/commons",
        "architecture/model",
        "tests/unit",
        "tests/feature",
        "tests/e2e",
        "tests/integration",
        "tests/manual",
        ".claude/memory/MEMORY.md",
        ".github",
    ):
        assert not (s / absent).exists(), absent
    assert (s / "tests/test_smoke.py").is_file()
    assert (s / "orders/__init__.py").is_file()
    notes = [
        line for line in done.stdout.splitlines() if line.startswith("NOTE:") and "Script" in line
    ]
    assert len(notes) == 1
    assert "openspec/" in notes[0]
    assert "tests/test_smoke.py" in notes[0]
    for tier in ("standard", "critical"):
        full = tmp_path / tier
        assert _assure(full, "--assurance", tier).returncode == 0
        for present in (
            "openspec/config.yaml",
            ".importlinter",
            "orders/domain",
            "orders/commons/domain",
            "architecture/model",
            "tests/unit/test_smoke.py",
            "tests/feature",
            "tests/manual",
            ".claude/memory/MEMORY.md",
            ".github/workflows/ci.yaml",
        ):
            assert (full / present).exists(), (tier, present)


@needs_bash
def test_model_home(tmp_path):  # DEC-9
    root_model = re.compile(r"(?<![\w/])model/")
    dry = _run_scaffold(tmp_path / "dry", "--dry-run")
    done = _run_scaffold(tmp_path / "p", "--assurance", "standard")
    for run in (dry, done):
        assert run.returncode == 0, run.stdout + run.stderr
        assert not root_model.search(run.stdout), run.stdout
    assert (tmp_path / "p/architecture/model/schema.yaml").is_file()
    assert not (tmp_path / "p/model").exists()
    assert "MODEL_DIR ?= architecture/model" in _text(tmp_path / "p/Makefile")


@needs_bash
@pytest.mark.parametrize("tier", ["script", "standard", "critical"])
def test_one_tier_everywhere(tmp_path, tier):  # INV-4
    assert _assure(tmp_path, "--assurance", tier).returncode == 0
    checks, advisory = _registry_lists(tier)
    rendered = _text(tmp_path / "Makefile")
    assert _record(tmp_path) == ({} if tier == "standard" else {"tier": tier})
    assert (_list_of(rendered, "CHECKS"), _list_of(rendered, "ADVISORY")) == (checks, advisory)
    lines = [
        ln
        for ln in _text(tmp_path / "AGENTS.md").splitlines()
        if ln.startswith("- **Assurance tier:**")
    ]
    assert len(lines) == 1
    assert f"**Assurance tier:** {tier} (`{CONF}`)" in lines[0]
    assert "assurance-profile" in lines[0]


@needs_bash
def test_kept_agents_without_the_tier_line_warns(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# my own\n", encoding="utf-8")
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "WARNING: AGENTS.md was kept without the tier line" in done.stdout


@needs_bash
def test_script_agents_has_no_spine_or_layers(tmp_path):
    assert _assure(tmp_path, "--assurance", "script").returncode == 0
    text = _text(tmp_path / "AGENTS.md")
    for gone in (
        "openspec/",
        ".importlinter",
        "## The spine",
        "regenerable index",
        "<<",
        "NOT_SCRIPT",
    ):
        assert gone not in text, gone
    assert "**Assurance tier:** script" in text
    assert "## How work runs here" in text


@needs_bash
def test_minimal_agents_unchanged(tmp_path):
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Order Processing",
            "--minimal",
            "--target",
            str(tmp_path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    # What the template yields with no tier line and every marker dropped (the output before this change).
    expected = "".join(
        line.replace("<<PROJECT_NAME>>", "Order Processing")
        .replace("<<PACKAGE>>", "orders")
        .replace("<<DEFAULT_BRANCH>>", "develop")
        for line in _text(AGENTS).splitlines(keepends=True)
        if not re.fullmatch(
            r"<<(/?NOT_SCRIPT|ASSURANCE_LINE|STYLE_LINE|UI_TESTS_LINE)>>", line.strip()
        )
    )
    assert _text(tmp_path / "AGENTS.md") == expected
    assert "Assurance tier" not in expected


def test_icontract_pinned_without_hypothesis_plugin():  # D-3
    text = (TPL / "root/pyproject.toml.tmpl").read_text(encoding="utf-8")
    block = re.search(r"^dependencies = \[\n(.*?)^\]", text, flags=re.M | re.S).group(1)
    first = next(
        line.strip()
        for line in block.splitlines()
        if line.strip() and not line.strip().startswith("#")
    )
    assert first == '"icontract==2.7.3",'
    assert "icontract-hypothesis" not in text


@needs_bash
@pytest.mark.parametrize("tier", ["script", "critical"])
def test_dry_run_prints_the_lists_and_writes_nothing(tmp_path, tier):
    out = tmp_path / "out"
    done = _assure(out, "--assurance", tier, "--dry-run")
    assert done.returncode == 0, done.stdout + done.stderr
    checks, advisory = _registry_lists(tier)
    assert f"CHECKS = {' '.join(checks)}" in done.stdout
    assert f"ADVISORY = {' '.join(advisory)}" in done.stdout
    assert not out.exists() or not list(out.rglob("*"))


@needs_bash
def test_removed_row_leaves_lists(tmp_path):  # INV-1
    env = _edited_registry(tmp_path, lambda rows: [r for r in rows if not r.startswith("layout\t")])
    out = tmp_path / "out"
    assert _assure(out, env=env).returncode == 0
    rendered = _text(out / "Makefile")
    assert "check-layout" not in _list_of(rendered, "CHECKS") + _list_of(rendered, "ADVISORY")


# ---- conformance-and-drift 1.5: the profile check is installed and runs in a scaffold ----------------


def _make(target: Path, name: str):
    return subprocess.run(["make", name], cwd=target, capture_output=True, text=True, timeout=60)


@needs_bash
@needs_make
@pytest.mark.parametrize("tier", ["script", "standard", "critical"])
def test_scaffolded_tiers_pass(tmp_path, tier):  # INV-1
    assert _assure(tmp_path, "--assurance", tier).returncode == 0
    assert (tmp_path / "scripts/quality/check_profile.py").is_file()
    assert (tmp_path / "scripts/quality/assurance-limits.tsv").read_bytes() == (
        ROOT / "skills/assurance-profile/assets/limits.tsv"
    ).read_bytes()
    done = _make(tmp_path, "check-profile")
    assert done.returncode == 0, done.stdout + done.stderr


@needs_bash
@needs_make
def test_registry_copy_change_is_read(tmp_path):  # INV-1
    assert _assure(tmp_path, "--assurance", "standard").returncode == 0
    registry = tmp_path / "scripts/quality/assurance-tiers.tsv"
    registry.write_text(
        registry.read_text(encoding="utf-8")
        + "extra\tmake\tcheck-extra\tenforced\tenforced\tenforced\tAn added row\n",
        encoding="utf-8",
    )
    done = _make(tmp_path, "check-profile")
    assert done.returncode != 0
    assert (
        "extra: check-extra is enforced (standard) but not in CHECKS" in done.stdout + done.stderr
    )


# ---- conformance-and-drift 2.6: check-setup is installed, on demand and in no gate list -------------


@needs_bash
@needs_make
@pytest.mark.parametrize("tier", ["script", "standard", "critical"])
def test_check_setup_in_no_list(tmp_path, tier):  # INV-3
    assert _assure(tmp_path, "--assurance", tier).returncode == 0
    makefile = (tmp_path / "Makefile").read_text(encoding="utf-8")
    assert "check-setup" not in _list_of(makefile, "CHECKS") + _list_of(makefile, "ADVISORY")
    assert "check-setup" not in (ROOT / "skills/assurance-profile/assets/tiers.tsv").read_text(
        encoding="utf-8"
    )
    assert re.search(r"^check-setup:", makefile, re.M)
    for name, source in (
        ("check_setup.py", "skills/project-setup/assets/templates/quality/check_setup.py"),
        ("setup-rubric.tsv", "skills/assurance-profile/assets/setup-rubric.tsv"),
    ):
        assert (tmp_path / "scripts/quality" / name).read_bytes() == (ROOT / source).read_bytes()


@needs_bash
@needs_make
def test_check_setup_offline_exits_2(tmp_path):
    assert _assure(tmp_path).returncode == 0
    done = subprocess.run(
        ["make", "check-setup", "SETUP_MANIFEST_URL=file:///absent"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert done.returncode == 2
    # make turns every failure into 2: this line is what tells a failed download from a finding
    assert "cannot download file:///absent" in done.stdout + done.stderr


@needs_bash
@needs_make
def test_check_setup_download_is_bounded_and_runs_nothing_from_the_url(tmp_path):  # 814
    assert _assure(tmp_path).returncode == 0
    target = _make_target(_text(tmp_path / "Makefile"), "check-setup")
    assert "--connect-timeout" in target
    assert "--max-time" in target
    for url in (
        "file:///absent$$(touch made)",
        "file:///absent';touch made;'",
    ):  # make turns $$ into $
        done = subprocess.run(
            ["make", "check-setup", f"SETUP_MANIFEST_URL={url}"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert not (tmp_path / "made").exists(), url
        assert f"cannot download {url.replace('$$', '$')}" in done.stdout


def _check_setup(target: Path) -> subprocess.CompletedProcess:
    script, manifest = "scripts/quality/check_setup.py", ROOT / "quality/setup-manifest.json"
    return subprocess.run(
        [sys.executable, script, str(manifest)],
        cwd=target,
        capture_output=True,
        text=True,
        timeout=60,
    )


@needs_bash
@pytest.mark.parametrize("archetype", ["product", "doc-only"])
def test_check_setup_reports_a_code_of_conduct_without_an_address(tmp_path, archetype):  # 1093
    scaffolded = _assure(tmp_path, archetype=archetype)
    assert scaffolded.returncode == 0, scaffolded.stderr
    assert "--conduct-contact" in scaffolded.stdout
    text = _text(tmp_path / "CODE_OF_CONDUCT.md")
    assert "**CONDUCT-CONTACT-NOT-SET**" in text
    assert "@" not in text
    line = 1 + next(i for i, row in enumerate(text.splitlines()) if "NOT-SET" in row)
    done = _check_setup(tmp_path)
    assert done.returncode == 1
    assert done.stdout.startswith(f"CODE_OF_CONDUCT.md:{line}: conduct: ")
    assert len(done.stdout.splitlines()) == 1


@needs_bash
def test_the_code_of_conduct_takes_the_address_of_the_project(tmp_path):  # 1093
    scaffolded = _assure(tmp_path, "--conduct-contact", "a&b|c@orders.example")
    assert scaffolded.returncode == 0, scaffolded.stderr
    assert "--conduct-contact" not in scaffolded.stdout
    assert "team at **<a&b|c@orders.example>**." in _text(tmp_path / "CODE_OF_CONDUCT.md")
    done = _check_setup(tmp_path)
    assert (done.returncode, done.stdout) == (0, "")


@needs_bash
@pytest.mark.parametrize(
    "address", ["", "conduct", "conduct@meaningfy-ws", "a b@orders.example", "<a@b.example>"]
)
def test_an_address_that_cannot_work_is_refused(tmp_path, address):  # 1093
    done = _assure(tmp_path, "--conduct-contact", address)
    assert done.returncode == 2
    assert "ERROR: --conduct-contact" in done.stderr
    assert not (tmp_path / "CODE_OF_CONDUCT.md").exists()


@needs_bash
@needs_make
def test_check_setup_flags_pass_through(tmp_path):
    assert _assure(tmp_path, "--conduct-contact", "a@orders.example").returncode == 0
    manifest = ROOT / "quality/setup-manifest.json"
    done = subprocess.run(
        ["make", "check-setup", f"SETUP_MANIFEST_URL=file://{manifest}", "FAN=1", "RUBRIC=1"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert "fan: orders/commons: in 0, out 0" in done.stdout.splitlines()
    assert len([line for line in done.stdout.splitlines() if line.startswith("rubric: ")]) == 16


def test_invariants_columns():
    """DEC-8: the PLAN template and the gate checklist name the Kind and Home columns."""
    tmpl = (
        ROOT / "skills/project-setup/assets/openspec-schema/meaningfy/templates/design.md"
    ).read_text(encoding="utf-8")
    assert (
        "| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |"
        in tmpl
    )
    checklist = (ROOT / "skills/clarity-gate/references/clarity-gate-checklist.md").read_text(
        encoding="utf-8"
    )
    assert "*Kind*" in checklist
    assert "*Home*" in checklist


# ---- architecture records: the source folder and the scripts (architecture-records 3.1) ----


def _scaffold_with(target: Path, *extra: str) -> None:
    _run_shared(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Order Processing",
            "-a",
            "product",
            "--no-lock",
            "--no-infra",
            "--target",
            str(target),
            "--skip-existing",
            *extra,
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )


@needs_bash
def test_standard_scaffold_renders_the_architecture_component(tmp_path):
    _scaffold_with(tmp_path)
    desc = yaml.safe_load(_text(tmp_path / "architecture/antora.yml"))
    docs = yaml.safe_load(_text(tmp_path / "docs/antora.yml"))
    assert desc == {"name": docs["name"], "version": docs["version"]}
    assert desc["version"] is None  # a quoted "~" becomes a folder in every page address
    for script in ("check_records.py", "render_records.py"):
        assert (tmp_path / "scripts/quality" / script).is_file()


@needs_bash
@pytest.mark.parametrize(
    ("extra", "has_folder"),
    [
        (("--no-docs",), True),  # Standard, no docs
        (("--assurance", "script"), True),  # Script, with docs
        (("--assurance", "script", "--no-docs"), False),  # Script, no docs
    ],
)
def test_architecture_folder_follows_the_tier_rule(tmp_path, extra, has_folder):
    _scaffold_with(tmp_path, *extra)
    assert (tmp_path / "architecture/antora.yml").is_file() is has_folder


ARCH = TPL / "architecture/modules/architecture"


def test_architecture_pages_live_in_the_architecture_component():
    root_pages = TPL / "docs/modules/ROOT/pages"
    assert not (root_pages / "architecture").exists()
    assert not (root_pages / "adr").exists()
    index = _text(ARCH / "pages/index.adoc")
    assert "include::example$drivers.csv[]" in index
    assert "include::example$decisions.csv[]" in index
    adr = _text(ARCH / "pages/decisions/adr-0001-record-architecture-decisions.adoc")
    assert "| Status" not in adr
    assert '[cols="1,3"]' not in adr


DOCS_ROOT = TPL / "docs/modules/ROOT"
STALE_XREF = re.compile(r"xref:(architecture/|adr/)")


@pytest.mark.parametrize("rel", ["nav.adoc", "pages/index.adoc", "pages/requirements/index.adoc"])
def test_nav_home_and_requirements_link_the_architecture_component(rel):
    text = _text(DOCS_ROOT / rel)
    assert not STALE_XREF.search(text)
    assert "xref:architecture:" in text


def test_no_docs_page_links_to_the_moved_pages_by_the_old_path():
    stale = [str(p) for p in (TPL / "docs").rglob("*.adoc") if STALE_XREF.search(_text(p))]
    assert stale == []


def test_playbooks_and_workflow_carry_the_architecture_start_path():
    for name in ("antora-playbook.yml.tmpl", "antora-playbook.local.yml.tmpl"):
        text = _text(TPL / "docs" / name)
        assert text.count("start_paths: [docs, architecture]") == 1
        assert "start_path: docs" not in text
    assert _text(TPL / "ci/docs.yaml.tmpl").count("architecture/**") == 1


def _make_list(makefile: str, name: str) -> list[str]:
    return re.search(rf"^{name} = (.*)$", makefile, re.M).group(1).split()


@needs_bash
@pytest.mark.parametrize(
    ("tier", "in_checks"), [("script", False), ("standard", True), ("critical", True)]
)
def test_check_records_is_registered_by_tier(tmp_path, tier, in_checks):
    _scaffold_with(tmp_path, "--assurance", tier, "--no-docs")
    makefile = _text(tmp_path / "Makefile")
    assert ("check-records" in _make_list(makefile, "CHECKS")) is in_checks
    assert "check-records" not in _make_list(makefile, "ADVISORY")
    assert re.search(r"^check-records:", makefile, re.M)
    assert re.search(r"^records-rdf:", makefile, re.M)
    assert "RECORDS_BASE ?= https://example.org/orders/architecture/" in makefile


@needs_bash
@pytest.mark.parametrize(
    ("tier", "in_checks"), [("script", False), ("standard", True), ("critical", True)]
)
def test_check_specs_is_registered_by_tier(tmp_path, tier, in_checks):
    _scaffold_with(tmp_path, "--assurance", tier, "--no-docs")
    makefile = _text(tmp_path / "Makefile")
    assert ("check-specs" in _make_list(makefile, "CHECKS")) is in_checks
    assert "check-specs" not in _make_list(makefile, "ADVISORY")
    script = "python3 scripts/quality/project_specs.py architecture openspec"
    for target, mode in (
        ("specs-project", ""),
        ("specs-absorb", ' --absorb "$(CHANGE)"'),
        ("check-specs", " --check"),
    ):
        assert f"{script}{mode}\n" in _make_target(makefile, target) + "\n"


@needs_bash
@needs_make
@pytest.mark.skipif(shutil.which("npx") is None, reason="npx is absent")
def test_page_read_back_is_wired(tmp_path):  # artefact-governance 3.3, D-6
    repo = tmp_path / "repo"
    _scaffold_with(repo, "--assurance", "standard")
    assert (repo / "scripts/quality/check_page.py").is_file()
    # the pinned shared checks, so `quality-fetch` downloads nothing
    version = re.search(r"^QUALITY_VERSION\s*= (\S+)$", _text(repo / "Makefile"), re.M).group(1)
    (repo / ".quality/architecture-records").mkdir(parents=True)
    (repo / ".quality/.version").write_text(f"{version}\n", encoding="utf-8")
    shutil.copy(
        ROOT / "quality/architecture-records/records.yaml", repo / ".quality/architecture-records"
    )
    env = {
        **environment(),
        "PATH": f"{_uv_stub(tmp_path)}:{environment()['PATH']}",
        "DO_NOT_TRACK": "1",
        "OPENSPEC_TELEMETRY": "0",
    }

    def make(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["make", *args], cwd=repo, env=env, capture_output=True, text=True, timeout=180
        )

    def passes(*args: str) -> None:
        done = make(*args)
        assert done.returncode == 0, done.stdout + done.stderr

    passes("check-records")  # fresh, drafts only: no record
    change = repo / "openspec/changes/quick"
    change.mkdir(parents=True)
    drivers = repo / "architecture/modules/architecture/examples/drivers.csv"
    draft = _text(drivers)
    (repo / "architecture/readers.txt").write_text("Ana Pop\n", encoding="utf-8")
    row = "DR-{},Fast,planned,quick,Ana Pop,2026-12-22,reviewed,make test,,,,\n"
    # the records are checked first: a broken row hides the page's line
    drivers.write_text(draft + row.format("x"), encoding="utf-8")
    done = make("check-records")
    assert "drivers.csv: DR-x:" in done.stdout, done.stdout + done.stderr
    assert "read-back" not in done.stdout, done.stdout + done.stderr
    drivers.write_text(draft + row.format(2), encoding="utf-8")
    done = make("check-records")
    assert done.returncode != 0, done.stdout + done.stderr
    assert "architecture page: read-back:" in done.stdout, done.stdout + done.stderr
    passes("page-read", "READER=Ana Pop")
    passes("check-records")
    change.rmdir()  # an empty change is not a spine
    passes("validate-spine")


USE_CASE = ROOT / "tests/fixtures/sample-project/architecture/use-cases/process-request/spec.md"
SPECS_README = TPL / "openspec/specs-README.md.tmpl"


@needs_make
@pytest.mark.parametrize("archetype", ["product", "doc-only"])
def test_scaffold_projects_a_use_case(tmp_path, archetype):
    """use-case-requirements: "The scaffold can project a use case", "A hand-written spec stays"."""
    hand = tmp_path / "openspec/specs/legacy-billing/spec.md"
    hand.parent.mkdir(parents=True)
    hand.write_text("# Billing\n", encoding="utf-8")
    _scaffold_with(tmp_path, "-a", archetype)
    assert (tmp_path / "architecture/use-cases/.gitkeep").is_file()
    use_case = tmp_path / "architecture/use-cases/process-request/spec.md"
    use_case.parent.mkdir()
    shutil.copyfile(USE_CASE, use_case)
    table = "architecture/modules/architecture/examples/use-cases.csv"  # the rows that name it
    (tmp_path / table).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "tests/fixtures/sample-project" / table, tmp_path / table)
    for target in ("specs-project", "check-specs"):
        done = subprocess.run(["make", target], cwd=tmp_path, capture_output=True, text=True)
        assert done.returncode == 0, done.stdout + done.stderr
    assert (
        (tmp_path / "openspec/specs/process-request/spec.md")
        .read_text(encoding="utf-8")
        .endswith(_text(use_case))
    )
    assert hand.read_text(encoding="utf-8") == "# Billing\n"


@needs_bash
def test_script_scaffold_projects_nothing(tmp_path):
    _scaffold_with(tmp_path, "--assurance", "script")
    assert not (tmp_path / "scripts/quality/project_specs.py").exists()
    assert not (tmp_path / "openspec").exists()


def test_specs_readme_names_the_use_cases_as_the_truth():
    """use-case-requirements: "An agent reads which text wins"."""
    text = _text(SPECS_README)
    assert "architecture/use-cases/" in text
    assert "use-cases.csv" in text
    assert "make specs-project" in text
    assert "THE TRUTH" not in text
    assert "specs win" not in text


def test_conftest_accepts_scenario_ids():
    """use-case-requirements: "The tag needs no registered marker"."""
    # A child process: the template registers Hypothesis profiles on import.
    probe = (
        "import runpy, sys; hook = runpy.run_path(sys.argv[1])['pytest_bdd_apply_tag'];"
        "print([hook(tag) for tag in sys.argv[2:]])"
    )
    done = subprocess.run(
        [
            sys.executable,
            "-c",
            probe,
            str(TPL / "tests/conftest.py"),
            "UC-W1.E2a",
            "UC-B1.1.MS",
            "manual",
            "UC-W1",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert done.stdout.strip() == "[True, True, None, None]"


def test_requirements_page_points_to_use_cases():
    """use-case-requirements: "The scaffolded page has one pointer", "The architecture index page cites a use case id"."""
    page = _text(DOCS_ROOT / "pages/requirements/index.adoc")
    assert not re.search(r"\bFR-", page)
    assert ".Main flow" not in page
    assert "Actor::" not in page
    assert "== Non-functional requirements" in page
    assert "== Related" in page
    assert "`architecture/use-cases/`" in page
    assert "`use-cases.csv`" in page
    assert re.search(
        r"^\|_Service name_ \|_one line_ \|UC-W1$", _text(ARCH / "pages/index.adoc"), re.M
    )
    assert [
        str(p) for p in TPL.rglob("*") if p.is_file() and re.search(rb"\bUC-1\b", p.read_bytes())
    ] == []


COPY_IS_TRUTH = re.compile(
    r"openspec/specs/?`?(,| \()? ?the durable truth|truth(:| is) `?openspec/specs|specs/`? wins",
    re.I,
)


@pytest.mark.parametrize(
    "rel",
    [
        "agentic/AGENTS.md.tmpl",
        "agentic/MEMORY.md.tmpl",
        "openspec/config.yaml.tmpl",
        "openspec/changes-README.md.tmpl",
    ],
)
def test_no_template_makes_the_copy_the_truth(rel):
    """use-case-requirements: "An agent reads which text wins"."""
    text = " ".join(_text(TPL / rel).split())
    assert not COPY_IS_TRUTH.search(text)
    assert "use cases in `architecture/use-cases/`" in text
    assert "use-cases.csv" in text


@pytest.mark.parametrize(
    "rel", ["references/agentic-setup.md", "references/modernizing-existing-projects.md"]
)
def test_no_reference_makes_the_copy_the_truth(rel):
    """use-case-requirements: "An agent reads which text wins" (#836)."""
    text = " ".join(_text(ROOT / "skills/project-setup" / rel).split())
    assert not re.search(r"the specs win|`openspec/specs/` \(kept truth\)", text)
    assert "`architecture/use-cases/`" in text


@needs_bash
def test_script_no_docs_scaffold_check_records_is_silent(tmp_path):
    _scaffold_with(tmp_path, "--assurance", "script", "--no-docs")
    schema = ROOT / "quality/architecture-records/records.yaml"
    done = subprocess.run(
        [sys.executable, "scripts/quality/check_records.py", "architecture", str(schema)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


# ---- rules-to-checks 3.1 and 3.2: the edge pass and check-features (DEC-9, DEC-13) -----------

SIX_BRANCHES = (
    "def branchy(x):\n"
    + "".join(f'    if x["{n}"]:\n        return x\n' for n in "abcdef")
    + "    return None\n"
)


def _uv_stub(tmp_path: Path) -> Path:
    """A `uv` that runs the tool of the environment the tests run in: a real `uv run` here would sync the project."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    uv = bin_dir / "uv"
    uv.write_text(
        f'#!/bin/sh\nshift\nPATH="{Path(sys.executable).parent}:$PATH" exec "$@"\n',
        encoding="utf-8",
    )
    uv.chmod(0o755)
    return bin_dir


def _make_lint(tmp_path: Path, layer: str) -> subprocess.CompletedProcess:
    _scaffold(tmp_path)
    (tmp_path / "orders" / layer).mkdir(parents=True, exist_ok=True)
    (tmp_path / "orders" / layer / "branchy.py").write_text(SIX_BRANCHES, encoding="utf-8")
    env = {**environment(), "PATH": f"{_uv_stub(tmp_path)}:{environment()['PATH']}"}
    return subprocess.run(["make", "lint"], cwd=tmp_path, capture_output=True, text=True, env=env)


def test_lint_declares_the_edge_ceiling():
    text = _text(MAKEFILE)
    assert re.search(r"^EDGE_MAX_COMPLEXITY \?= 5$", text, re.M)
    assert "$(EDGE_MAX_COMPLEXITY)" in _make_target(text, "lint")


@needs_make
def test_complexity_six_fails_in_adapters(tmp_path):
    out = _make_lint(tmp_path, "adapters")
    assert out.returncode != 0
    assert "C901" in out.stdout + out.stderr


@needs_make
def test_complexity_six_passes_in_services(tmp_path):
    out = _make_lint(tmp_path, "services")
    assert out.returncode == 0, out.stdout + out.stderr


RUFF = shutil.which(
    "ruff", path=f"{Path(sys.executable).parent}{os.pathsep}{environment().get('PATH', os.defpath)}"
)
needs_ruff = pytest.mark.skipif(RUFF is None, reason="ruff not installed")


@needs_ruff
def test_the_playwright_scaffold_is_formatted(tmp_path):
    """own-code-gate D-10: `--ui-tool playwright` renders a Python file from a template."""
    _scaffold(tmp_path, "--ui-tool", "playwright")
    assert (tmp_path / "tests/e2e/conftest.py").is_file()
    out = subprocess.run(
        [RUFF, "format", "--check", "orders", "tests"], cwd=tmp_path, capture_output=True, text=True
    )
    assert out.returncode == 0, out.stdout + out.stderr


@needs_make
@needs_ruff
def test_lint_fails_on_an_unformatted_file(tmp_path):
    """own-code-gate D-6: the shipped `make lint` checks the format after Ruff."""
    repo = tmp_path / "repo"
    _scaffold(repo)
    env = {**environment(), "PATH": f"{_uv_stub(tmp_path)}:{environment()['PATH']}"}

    def lint() -> subprocess.CompletedProcess:
        return subprocess.run(["make", "lint"], cwd=repo, capture_output=True, text=True, env=env)

    clean = lint()
    assert clean.returncode == 0, clean.stdout + clean.stderr
    (repo / "orders" / "unformatted.py").write_text("x  =  1\n", encoding="utf-8")
    out = lint()
    assert out.returncode != 0, out.stdout + out.stderr
    assert "unformatted files: run make format" in out.stdout
    assert "Error 1" in out.stderr  # the recipe line exits 1; make itself exits 2


UNBOUND = (
    'Scenario "Left out" is not bound to any test in the feature "Named" in the file x.feature:5'
)
GHOST = "ERROR tests/feature/test_ghost.py - pytest_bdd.exceptions.ScenarioNotFound: S..."


def _check_features(tmp_path: Path, body: str, rc: int = 0) -> subprocess.CompletedProcess:
    _scaffold(tmp_path)
    stub = tmp_path / "pytest_stub.sh"
    stub.write_text(f"#!/bin/sh\ncat <<'END'\n{body}\nEND\nexit {rc}\n", encoding="utf-8")
    stub.chmod(0o755)
    env = {k: v for k, v in environment().items() if k not in ("MAKELEVEL", "MAKEFLAGS", "MFLAGS")}
    return subprocess.run(
        ["make", "check-features", f"PYTEST={stub}"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        env=env,
    )


@needs_make
@pytest.mark.parametrize("finding", [UNBOUND, GHOST])
def test_check_features_fails_with_one_line_per_finding(tmp_path, finding):
    out = _check_features(tmp_path, f"{finding}\ngenerated step code")
    assert out.returncode != 0
    assert out.stdout.strip() == finding


@needs_make
def test_check_features_passes_silent_on_the_example(tmp_path):
    out = _check_features(tmp_path, "generated step code")
    assert out.returncode == 0, out.stdout + out.stderr
    assert out.stdout.strip() == "", out.stdout + out.stderr


@needs_make
def test_check_features_fails_when_the_command_crashes(tmp_path):
    out = _check_features(tmp_path, "INTERNALERROR boom", rc=3)
    assert out.returncode != 0
    assert "INTERNALERROR boom" in out.stdout


# ---- architecture-coverage D-3, D-4: the page shows its tables by include ------------------------

ARCH_MODULE = "architecture/modules/architecture"
PAGE = TPL / ARCH_MODULE / "pages/index.adoc"
INCLUDED_TABLES = (
    "stakeholders.csv",
    "drivers.csv",
    "nodes.csv",
    "components.csv",
    "decisions.csv",
    "risks.csv",
    "contracts.csv",
    "rules.csv",
)


def _table_blocks(page: str) -> list[list[str]]:
    """The lines inside each CSV table of the page."""
    return [
        block.strip().splitlines()
        for block in re.findall(r"^\[%header,format=csv\]\n\|===\n(.*?)^\|===$", page, re.M | re.S)
    ]


def test_page_includes_are_shipped():
    """INV-3: every table the page includes is shipped, and no row is typed into the page."""
    blocks = _table_blocks(_text(PAGE))
    assert blocks == [[f"include::example${name}[]"] for name in INCLUDED_TABLES]
    assert [
        name for name in INCLUDED_TABLES if not (PAGE.parents[1] / "examples" / name).is_file()
    ] == []


# ---- the generated import contracts (change generated-views, D-5) -----------

DERIVE_SCRIPT = "scripts/quality/derive_importlinter.py"
COMPONENTS = f"{ARCH_MODULE}/examples/components.csv"
STALE_LINE = ".importlinter: stale; run make architecture-derive"


def _product_with_printing_uv(tmp_path: Path, *extra: str) -> tuple[Path, dict[str, str]]:
    """A scaffold, and an environment whose `uv` only prints its arguments."""
    repo, stubs = tmp_path / "repo", tmp_path / "bin"
    stubs.mkdir()
    (stubs / "uv").write_text('#!/bin/sh\necho "uv $*"\n', encoding="utf-8")
    (stubs / "uv").chmod(0o755)
    _scaffold(repo, *extra)
    env = {
        k: v
        for k, v in environment().items()
        if k not in {"OVERWRITE", "MAKEFLAGS", "MAKEFILES", "MFLAGS", "MAKELEVEL"}
    }
    return repo, {**env, "PATH": f"{stubs}{os.pathsep}{env['PATH']}"}


def _make_in(repo: Path, env: dict[str, str], *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["make", *args], cwd=repo, env=env, capture_output=True, text=True)


def _add_component(repo: Path, line: str) -> None:
    with (repo / COMPONENTS).open("a", encoding="utf-8") as handle:
        handle.write(f"{line}\n")


@needs_make
def test_check_architecture_reads_the_table(tmp_path):
    repo, env = _product_with_printing_uv(tmp_path)
    _add_component(repo, "C-1,Billing,present,,,,,,orders.billing,,")
    derived = _make_in(repo, env, "architecture-derive", "OVERWRITE=1")
    assert derived.returncode == 0, derived.stdout + derived.stderr
    good = _make_in(repo, env, "check-architecture")
    assert good.returncode == 0, good.stdout + good.stderr
    assert "uv run lint-imports" in good.stdout, good.stdout + good.stderr

    def assert_stale():
        bad = _make_in(repo, env, "check-architecture")
        assert bad.returncode != 0
        assert STALE_LINE in bad.stderr
        assert "lint-imports" not in bad.stdout + bad.stderr

    _add_component(repo, "C-2,Shipping,present,,,,,,orders.shipping,,")
    assert_stale()
    assert _make_in(repo, env, "architecture-derive").returncode == 0
    contracts = repo / ".importlinter"
    contracts.write_text(_text(contracts).replace("    requests\n", ""), encoding="utf-8")
    assert_stale()


@needs_make
@pytest.mark.parametrize(
    ("args", "from_env"),
    [
        pytest.param((), {}, id="unset"),
        pytest.param(("OVERWRITE=0",), {}, id="0"),
        pytest.param(("OVERWRITE=no",), {}, id="no"),
        pytest.param((), {"OVERWRITE": "yes"}, id="yes from the environment"),
    ],
)
def test_only_overwrite_1_replaces_a_hand_written_file(tmp_path, args, from_env):
    repo, env = _product_with_printing_uv(tmp_path)
    _add_component(repo, "C-1,Billing,present,,,,,,orders.billing,,")
    before = (repo / ".importlinter").read_bytes()
    done = _make_in(repo, {**env, **from_env}, "architecture-derive", *args)
    assert done.returncode != 0, done.stdout + done.stderr
    assert "hand-written" in done.stderr, done.stdout + done.stderr
    assert (repo / ".importlinter").read_bytes() == before


@needs_make
def test_derive_is_silent_without_rows(tmp_path):
    repo, env = _product_with_printing_uv(tmp_path)
    before = (repo / ".importlinter").read_bytes()
    done = _make_in(repo, env, "architecture-derive")
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert (repo / ".importlinter").read_bytes() == before


def _with_an_archived_change(repo: Path) -> None:
    """C-1 present, C-2 planned by the archived change add-billing."""
    _add_component(repo, "C-1,Ordering,present,,,,,,orders.ordering,,")
    _add_component(repo, "C-2,Billing,planned,add-billing,,,,,orders.billing,,")
    (repo / "openspec/changes/archive/2026-12-22-add-billing").mkdir(parents=True)


def _layers_line(repo: Path) -> list[str]:
    text = _text(repo / ".importlinter")
    block = text.split("[importlinter:contract:components]\n")[1].split("layers =\n")[1]
    return block.split("\n")[0].strip().split(" : ")


@needs_make
def test_records_flip_derives(tmp_path):
    repo, env = _product_with_printing_uv(tmp_path)
    _with_an_archived_change(repo)
    assert _make_in(repo, env, "architecture-derive", "OVERWRITE=1").returncode == 0
    assert "(billing)" in _layers_line(repo)
    done = _make_in(repo, env, "records-flip", "CHANGE=add-billing")
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.splitlines() == ["components.csv: C-2: planned -> present"]
    assert "billing" in _layers_line(repo)
    check = _make_in(repo, env, "check-architecture")
    assert check.returncode == 0, check.stdout + check.stderr


@needs_make
def test_records_flip_keeps_a_hand_written_file(tmp_path):
    repo, env = _product_with_printing_uv(tmp_path)
    _with_an_archived_change(repo)
    before = (repo / ".importlinter").read_bytes()
    done = _make_in(repo, env, "records-flip", "CHANGE=add-billing")
    assert (done.returncode, done.stderr) == (0, ""), done.stdout + done.stderr
    assert "C-2,Billing,present," in _text(repo / COMPONENTS)
    assert (repo / ".importlinter").read_bytes() == before
    check = _make_in(repo, env, "check-architecture")
    assert check.returncode != 0
    assert ".importlinter: hand-written" in check.stderr


@needs_make
def test_records_flip_in_a_doc_only_project(tmp_path):
    repo, env = _product_with_printing_uv(tmp_path, "-a", "doc-only")
    _with_an_archived_change(repo)
    before = (repo / ".importlinter").read_bytes()  # the scaffold writes one for every archetype
    done = _make_in(repo, env, "records-flip", "CHANGE=add-billing")
    assert (done.returncode, done.stderr) == (0, ""), done.stdout + done.stderr
    assert "C-2,Billing,present," in _text(repo / COMPONENTS)
    assert not (repo / DERIVE_SCRIPT).exists()
    assert (repo / ".importlinter").read_bytes() == before


@needs_bash
def test_library_holds_the_script(tmp_path):
    _scaffold(tmp_path, "-a", "library")
    assert (tmp_path / DERIVE_SCRIPT).read_bytes() == (
        TPL / "quality/derive_importlinter.py"
    ).read_bytes()


COLLECTOR = "@antora/collector-extension"


def _playbook_extensions(name: str) -> list[str]:
    playbook = yaml.safe_load(_text(TPL / "docs" / name).replace("<<", "").replace(">>", ""))
    return [extension["require"] for extension in playbook["antora"]["extensions"]]


def test_docs_package_pins_the_collector():
    package = json.loads(_text(TPL / "docs/package.json.tmpl"))
    assert package["devDependencies"][COLLECTOR] == "1.0.3"


def test_local_playbook_requires_the_collector():
    assert COLLECTOR in _playbook_extensions("antora-playbook.local.yml.tmpl")


def test_playbook_requires_the_collector():
    assert COLLECTOR in _playbook_extensions("antora-playbook.yml.tmpl")


def test_docs_workflow_installs_before_it_builds():
    workflow = yaml.safe_load(_text(TPL / "ci/docs.yaml.tmpl").replace("<<", "").replace(">>", ""))
    runs = [step["run"] for step in workflow["jobs"]["build"]["steps"] if "run" in step]
    assert runs.index("make install-antora") < runs.index("make build-docs")


@needs_bash
def test_descriptor_runs_the_copy_step(tmp_path):
    _scaffold_with(tmp_path)
    table = tmp_path / ARCH_MODULE / "examples/use-cases.csv"  # not scaffolded: the project adds it
    table.write_text(
        "id,title,status,file\nUC-W1,Order,present,architecture/use-cases/place-order/spec.md\n",
        encoding="utf-8",
    )
    use_case = tmp_path / "architecture/use-cases/place-order/spec.md"
    use_case.parent.mkdir(parents=True)
    use_case.write_text("# UC-W1 Place an order\n", encoding="utf-8")

    descriptor = yaml.safe_load(_text(tmp_path / "docs/antora.yml"))
    collector = descriptor["ext"]["collector"]
    done = subprocess.run(
        collector["run"]["command"], shell=True, cwd=tmp_path, capture_output=True, text=True
    )

    assert done.returncode == 0, done.stderr
    assert descriptor["nav"][0] == "modules/ROOT/nav.adoc"
    staged = tmp_path / collector["scan"]["dir"]
    assert all(
        (tmp_path / "docs" / entry).is_file() or (staged / entry).is_file()
        for entry in descriptor["nav"]
    )
    assert (
        staged / "modules/architecture/pages/use-cases/place-order.adoc"
    ).read_bytes() == use_case.read_bytes()


@needs_bash
def test_scaffold_without_docs_has_no_copy_step(tmp_path):
    _scaffold_with(tmp_path, "--no-docs")
    assert not (tmp_path / "docs/stage_use_cases.py").exists()


@needs_make
def test_build_docs_fails_on_a_warning(tmp_path):
    _scaffold_with(tmp_path)
    stubs = tmp_path / "bin"
    stubs.mkdir()
    (stubs / "npx").write_text(
        '#!/bin/sh\necho "npx $*" > "$NPX_LOG"\nexit "$NPX_EXIT"\n', encoding="utf-8"
    )
    (stubs / "npx").chmod(0o755)
    log = tmp_path / "npx.log"
    env = {
        **environment(),
        "PATH": f"{stubs}{os.pathsep}{environment()['PATH']}",
        "NPX_LOG": str(log),
    }

    for exit_code, fails in (("0", False), ("1", True)):
        done = subprocess.run(
            ["make", "build-docs"],
            cwd=tmp_path,
            env={**env, "NPX_EXIT": exit_code},
            capture_output=True,
            text=True,
            check=False,
        )
        assert (done.returncode != 0) is fails, done.stdout + done.stderr
        assert "--log-failure-level=warn" in _text(log).split()


def test_artefacts_page_includes_the_registry():
    """artefact-governance D-1: the site shows the registry itself, and does not promise its checks."""
    page = _text(TPL / ARCH_MODULE / "pages/artefacts.adoc")
    assert _table_blocks(page) == [["include::example$artefacts.csv[]"]]
    assert page.count("|===") == 2  # no other table, so no typed row
    assert (
        "A check runs only where `scripts/quality/assurance-tiers.tsv` exists and the project's tier "
        "sets it."
    ) in " ".join(page.split())
    assert "** xref:architecture:artefacts.adoc[" in _text(DOCS_ROOT / "nav.adoc")


# ---- artefact-governance D-7: the lane of the artefact checks --------------------------------


def _lane_repo(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    """A Standard scaffold, the shared checks already fetched, and a `uv` that runs this Python."""
    repo = tmp_path / "repo"
    _scaffold(repo)
    version = re.search(r"^QUALITY_VERSION\s*=\s*(\S+)", _text(MAKEFILE), re.M).group(1)
    records = repo / ".quality/architecture-records"
    records.mkdir(parents=True)
    shutil.copy(ROOT / "quality/architecture-records/records.yaml", records)
    (repo / ".quality/.version").write_text(f"{version}\n", encoding="utf-8")
    stubs = tmp_path / "bin"
    stubs.mkdir()
    (stubs / "uv").write_text(
        f'#!/bin/sh\n[ "$1 $2" = "run python" ] || {{ echo "stub uv: $*" >&2; exit 1; }}\n'
        f'shift 2\nexec "{sys.executable}" "$@"\n',
        encoding="utf-8",
    )
    (stubs / "uv").chmod(0o755)
    env = {k: v for k, v in environment().items() if k not in {"MAKEFLAGS", "MFLAGS", "MAKELEVEL"}}
    return repo, {**env, "PATH": f"{stubs}{os.pathsep}{env['PATH']}"}


def _lane(repo: Path, env: dict[str, str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["make", "check-artefacts", "CHECKS=lint check-records check-specs"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


@needs_make
def test_lane_runs_and_fails(tmp_path):
    repo, env = _lane_repo(tmp_path)
    done = _lane(repo, env)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "The architecture records pass" in done.stdout
    assert "The specs match the use cases" in done.stdout
    assert "Ruff" not in done.stdout

    drivers = repo / ARCH_MODULE / "examples/drivers.csv"
    drivers.write_text(
        _text(drivers) + 'DR-x,Fast,draft,,,,reviewed,"Read.",Ana,,,\n', encoding="utf-8"
    )
    bad = _lane(repo, env)
    assert bad.returncode != 0
    assert "drivers.csv" in bad.stdout + bad.stderr
    assert "DR-x" in bad.stdout + bad.stderr
    assert "The specs match the use cases" in bad.stdout  # -k: the other check still runs


@needs_make
def test_lane_fails_when_its_list_fails(tmp_path):
    repo, env = _lane_repo(tmp_path)
    (repo / ARCH_MODULE / "examples/artefacts.csv").unlink()
    bad = _lane(repo, env)
    assert bad.returncode != 0
    assert "artefact-checks: cannot read" in bad.stderr
    assert "no artefact check" not in bad.stdout


@needs_bash
def test_scaffold_ships_the_included_tables(tmp_path):
    _scaffold(tmp_path)
    module = tmp_path / ARCH_MODULE
    included = re.findall(r"include::example\$(\S+?)\[\]", _text(module / "pages/index.adoc"))
    assert included == list(INCLUDED_TABLES)
    assert [name for name in included if not (module / "examples" / name).is_file()] == []


# ---- development-styles 2.2: the --style flag and development-style.toml ---------------------------

STYLE_RECORD = "development-style.toml"
STYLE_CHECK = "scripts/quality/check_style.py"
STYLE_GATE = "scripts/quality/style-gate.tsv"
STYLE_DATA = ROOT / "skills/development-style/assets"


def _check_style(repo: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, STYLE_CHECK], cwd=repo, capture_output=True, text=True)


@needs_bash
@pytest.mark.parametrize(
    ("flags", "style", "decision"),
    [
        ((), "engineered", None),
        (("--style", "engineered"), "engineered", None),
        (("--style", "prototype-first"), "prototype-first", None),
        (("--style", "low-code:DEC-7"), "low-code", "DEC-7"),
        (("--style", "engineered:DEC-1"), "engineered", "DEC-1"),
    ],
)
def test_style_is_recorded(tmp_path, flags, style, decision):  # INV-1
    done = _assure(tmp_path, *flags)
    assert done.returncode == 0, done.stdout + done.stderr
    record = _record(tmp_path)
    assert record.get("style", "engineered") == style
    if style == "engineered" and decision is None:
        assert record == {}
    else:  # a lighter style, or a decision given with the default one (DD-15)
        [entry] = record["gate"]
        assert (entry["outcome"], entry["to"], entry.get("decision")) == ("setup", style, decision)
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", entry["date"])
    checked = _check_style(tmp_path)
    assert checked.returncode == 0, checked.stdout + checked.stderr


@needs_bash
@pytest.mark.parametrize(
    ("flags", "tier"),
    [
        ((), "standard"),
        (("--style", "engineered"), "standard"),
        (("--style", "prototype-first"), "script"),
        (("--style", "low-code"), "script"),
        (("--style", "low-code", "--assurance", "standard"), "standard"),
    ],
)
def test_default_tier_follows_the_style(tmp_path, flags, tier):  # D-4
    done = _assure(tmp_path, *flags)
    assert done.returncode == 0, done.stdout + done.stderr
    rendered = _text(tmp_path / "Makefile")
    assert (_list_of(rendered, "CHECKS"), _list_of(rendered, "ADVISORY")) == _registry_lists(tier)
    assert _record(tmp_path).get("tier") == (tier if "--assurance" in flags else None)


@needs_bash
def test_recorded_style_gives_the_tier_on_a_rerun_and_a_written_tier_wins(tmp_path):  # D-4
    assert _assure(tmp_path, "--style", "low-code").returncode == 0
    assert "tier" not in _record(tmp_path)
    assert "assurance: script" in _assure(tmp_path, "--dry-run").stdout
    conf = tmp_path / CONF
    conf.write_text('tier = "standard"\n' + _text(conf), encoding="utf-8")
    assert "assurance: standard" in _assure(tmp_path, "--dry-run").stdout


@needs_bash
def test_critical_light_style_refused(tmp_path):
    done = _assure(tmp_path, "--style", "low-code", "--assurance", "critical")
    assert done.returncode == 2, done.stdout + done.stderr
    assert "critical" in done.stderr
    assert "decision id" in done.stderr
    assert not list(tmp_path.iterdir())


@needs_bash
def test_critical_light_style_with_a_decision_id_passes_and_reruns(tmp_path):
    done = _assure(tmp_path, "--style", "low-code:DEC-9", "--assurance", "critical")
    assert done.returncode == 0, done.stdout + done.stderr
    checked = _check_style(tmp_path)
    assert checked.returncode == 0, checked.stdout + checked.stderr
    again = _assure(tmp_path, "--skip-existing")  # the record holds the decision id
    assert again.returncode == 0, again.stdout + again.stderr


@needs_bash
def test_critical_profile_refuses_a_recorded_light_style_without_a_decision(tmp_path):
    assert _assure(tmp_path, "--style", "low-code").returncode == 0
    conf = tmp_path / CONF
    conf.write_text('tier = "critical"\n' + _text(conf), encoding="utf-8")
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 2, done.stdout + done.stderr
    assert _snapshot(tmp_path) == before


@needs_bash
@pytest.mark.parametrize(
    "value",
    [
        "waterfall",
        "",
        "Low-Code",
        "low\\x2dcode",
        "low-code:",
        "low-code:DEC 1",
        'low-code:DEC-1"\nstyle = "x',
        "low-code:DEC-1:x",
        "low-code:-",
        "low-code\n",
        "low-code:DEC-1\n",
        "engineered|prototype-first",
    ],
)
def test_bad_style_value_refused(tmp_path, value):
    done = _assure(tmp_path, "--style", value)
    assert done.returncode == 2, done.stdout + done.stderr
    assert done.stderr.startswith("ERROR:")
    assert "--style" in done.stderr
    assert not list(tmp_path.iterdir())


@needs_bash
def test_style_without_a_value_refused(tmp_path):
    done = _assure(tmp_path, "--style")
    assert done.returncode == 2
    assert "--style" in done.stderr
    assert not list(tmp_path.iterdir())


@needs_bash
@pytest.mark.parametrize(
    "present",
    [
        {STYLE_RECORD: 'style = "prototype-first"\n'},
        {"openspec/config.yaml": "schema: meaningfy\n"},
        {"quality-profile.toml": 'tier = "standard"\n'},
    ],
)
@pytest.mark.parametrize("extra", [(), ("--minimal",)])
def test_style_other_than_the_recorded_one_refused(tmp_path, present, extra):
    for name, body in present.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(body, encoding="utf-8")
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, "--style", "low-code", "--skip-existing", *extra)
    assert done.returncode == 2, done.stdout + done.stderr
    assert "recorded" in done.stderr
    assert _snapshot(tmp_path) == before


@needs_bash
@pytest.mark.parametrize("body", ['style = "waterfall"\n', "nothing\n"])
def test_unreadable_or_unknown_record_refused(tmp_path, body):
    (tmp_path / STYLE_RECORD).write_text(body, encoding="utf-8")
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 2, done.stdout + done.stderr
    assert STYLE_RECORD in done.stderr
    assert _snapshot(tmp_path) == {STYLE_RECORD: body.encode()}


@needs_bash
@pytest.mark.parametrize(
    "extra",
    [
        ("--force",),
        ("--skip-existing",),
        ("--force", "--style", "prototype-first:DEC-2"),
        ("--force", "--minimal", "--style", "prototype-first"),
    ],
)
def test_rerun_keeps_the_settings_file(tmp_path, extra):  # one-config-file INV-1
    assert _assure(tmp_path, "--style", "prototype-first:DEC-1").returncode == 0
    record = tmp_path / CONF
    override = '\n[[override]]\ncheck = "tests"\nlevel = "advisory"\n# kept by hand\n'
    record.write_text(_text(record) + override, encoding="utf-8")
    before = record.read_bytes()
    done = _assure(tmp_path, *extra)
    assert done.returncode == 0, done.stdout + done.stderr
    assert record.read_bytes() == before


@needs_bash
def test_engineered_differs_only_by_the_record_and_the_check(tmp_path):
    assert _assure(tmp_path / "plain").returncode == 0
    assert _assure(tmp_path / "flag", "--style", "engineered").returncode == 0
    plain, flag = _snapshot(tmp_path / "plain"), _snapshot(tmp_path / "flag")
    assert plain == flag
    assert "Development style" not in _text(tmp_path / "plain/AGENTS.md")


@needs_bash
@pytest.mark.parametrize(
    "extra", [(), ("-a", "doc-only"), ("-a", "library", "--assurance", "script")]
)
def test_style_check_installed(tmp_path, extra):  # D-5
    done = _assure(tmp_path, *extra)
    assert done.returncode == 0, done.stdout + done.stderr
    assert (tmp_path / STYLE_CHECK).read_bytes() == (TPL / "quality/check_style.py").read_bytes()
    assert (tmp_path / STYLE_GATE).read_bytes() == (STYLE_DATA / "gate.tsv").read_bytes()
    assert "style" not in _record(tmp_path)  # engineered


@needs_bash
@pytest.mark.parametrize(
    "extra",
    [(), ("-a", "library"), ("-a", "doc-only"), ("--assurance", "script")]
    + [("--assurance", "critical")],
)
def test_settings_reader_and_style_table_installed(tmp_path, extra):  # one-config-file D-4, D-7
    done = _assure(tmp_path, *extra)
    assert done.returncode == 0, done.stdout + done.stderr
    scripts = tmp_path / "scripts/quality"
    reader = TPL / "quality/skillery_conf.py"
    assert (scripts / "skillery_conf.py").read_bytes() == reader.read_bytes()
    table = scripts / "development-styles.tsv"
    assert table.read_bytes() == (STYLE_DATA / "styles.tsv").read_bytes()


@needs_make
def test_doc_only_scaffold_runs_the_ci_style_step(tmp_path):  # development-styles 2.4, D-5
    assert _assure(tmp_path, "-a", "doc-only").returncode == 0
    done = _make_in(tmp_path, dict(environment()), "check-style")
    assert done.returncode == 0, done.stdout + done.stderr


DOC_ONLY_CHECKS = ["check-bindings", "validate-spine", "check-specs"]


@needs_make
def test_doc_only_check_all_runs_to_the_end(tmp_path):  # 934
    repo, stubs = tmp_path / "repo", tmp_path / "bin"
    assert _assure(repo, archetype="doc-only").returncode == 0
    rendered = _text(repo / "Makefile")
    assert (_list_of(rendered, "CHECKS"), _list_of(rendered, "ADVISORY")) == (DOC_ONLY_CHECKS, [])
    stubs.mkdir()
    for name, code in (("npx", 0), ("uv", 1)):  # npx needs the network; no check here may need uv
        (stubs / name).write_text(f'#!/bin/sh\necho "{name} $*"\nexit {code}\n', encoding="utf-8")
        (stubs / name).chmod(0o755)
    env = {
        k: v
        for k, v in environment().items()
        if k not in {"MAKEFLAGS", "MAKEFILES", "MFLAGS", "MAKELEVEL"}
    }
    done = _make_in(repo, {**env, "PATH": f"{stubs}{os.pathsep}{env['PATH']}"}, "check-all")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "validate --all --strict" in done.stdout
    assert "Full verification suite passed" in done.stdout


@needs_bash
def test_kept_doc_only_makefile_names_what_to_set(
    tmp_path,
):  # 934, 935: a Makefile from before the fix
    assert _assure(tmp_path, archetype="doc-only").returncode == 0
    again = _assure(tmp_path, "--skip-existing", archetype="doc-only")
    assert again.returncode == 0, again.stdout + again.stderr
    assert "WARNING" not in again.stdout, again.stdout + again.stderr
    makefile = tmp_path / "Makefile"
    trimmed = _text(makefile).replace("ADVISORY = \n", "ADVISORY =\n")  # as an editor saves it
    makefile.write_text(trimmed, encoding="utf-8")
    again = _assure(tmp_path, "--skip-existing", archetype="doc-only")
    assert "WARNING" not in again.stdout, again.stdout
    old = trimmed.replace("ARCHETYPE = doc-only\n", "")
    old = old.replace("CHECKS = " + " ".join(DOC_ONLY_CHECKS), "CHECKS = lint test")
    makefile.write_text(old, encoding="utf-8")
    again = _assure(tmp_path, "--skip-existing", archetype="doc-only")
    assert again.returncode == 0, again.stdout + again.stderr
    assert "set CHECKS = " + " ".join(DOC_ONLY_CHECKS) in again.stdout
    assert "add the line 'ARCHETYPE = doc-only'" in again.stdout


@needs_bash
@pytest.mark.parametrize(
    ("archetype", "flags", "expected"),
    [
        ("product", (), True),
        ("product", ("--no-infra",), False),
        ("library", (), False),
        ("doc-only", (), False),
        ("library", ("--infra",), True),
        ("doc-only", ("--infra",), True),
    ],
)
def test_infra_default_follows_the_archetype(tmp_path, archetype, flags, expected):  # 418
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Orders",
            "-a",
            archetype,
            "--no-lock",
            "--no-docs",
            "--target",
            str(tmp_path),
            *flags,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert (tmp_path / "infra/compose.yaml").exists() == expected


@needs_bash
def test_minimal_writes_the_record_only_with_style(tmp_path):
    assert _assure(tmp_path / "plain", "--minimal").returncode == 0
    assert not (tmp_path / "plain" / CONF).exists()
    assert _assure(tmp_path / "styled", "--minimal", "--style", "prototype-first").returncode == 0
    assert _record(tmp_path / "styled")["style"] == "prototype-first"
    added = set(_snapshot(tmp_path / "styled")) - set(_snapshot(tmp_path / "plain"))
    assert added == {CONF}


@needs_bash
def test_dry_run_with_style_writes_nothing(tmp_path):
    done = _assure(tmp_path, "--style", "low-code", "--dry-run")
    assert done.returncode == 0, done.stdout + done.stderr
    assert f"+ create {CONF}" in done.stdout
    assert not list(tmp_path.iterdir())


@needs_bash
def test_kept_makefile_without_check_style_is_warned_about(tmp_path):
    (tmp_path / "Makefile").write_text("check-all:\n", encoding="utf-8")
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    [warning] = [
        line for line in done.stdout.splitlines() if "check-style" in line and "WARNING" in line
    ]
    assert "python3 scripts/quality/check_style.py" in warning
    assert "check-all" in warning


@needs_bash
@pytest.mark.parametrize("makefile", [None, "check-style:\n"])
def test_no_check_style_warning_without_a_kept_makefile_that_lacks_it(tmp_path, makefile):
    if makefile:
        (tmp_path / "Makefile").write_text(makefile, encoding="utf-8")
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "without the style check" not in done.stdout


@needs_make
@pytest.mark.parametrize("tier", ["script", "standard", "critical"])
def test_check_all_fails_on_a_style_finding_at_every_tier(
    tmp_path, tier
):  # development-styles 2.3, D-5
    assert _assure(tmp_path, "--assurance", tier).returncode == 0
    (tmp_path / "stub.mk").write_text("ok:\n\t@true\n", encoding="utf-8")
    env = {**environment(), "MAKEFILES": "stub.mk"}
    args = ("check-all", "JOBS=1", "CHECKS=ok", "ADVISORY=")
    clean = _make_in(tmp_path, env, *args)
    assert clean.returncode == 0, clean.stdout + clean.stderr
    _settings(tmp_path, {CONF: 'style = "waterfall"\n'})
    out = _make_in(tmp_path, env, *args)
    assert out.returncode != 0
    assert "Full verification suite passed" not in out.stdout
    assert CONF in out.stdout + out.stderr


@needs_bash
@pytest.mark.parametrize("style", ["prototype-first", "low-code"])
def test_lighter_style_renders_the_agents_line(tmp_path, style):  # development-styles 2.3, D-3
    assert _assure(tmp_path, "--style", style).returncode == 0
    lines = _text(tmp_path / "AGENTS.md").splitlines()
    prefix = f"- **Development style:** {style} ({CONF}):"
    [line] = [text for text in lines if text.startswith(prefix)]
    assert lines[lines.index(line) - 1].startswith("- **Assurance tier:**")
    checked = _check_style(tmp_path)
    assert checked.returncode == 0, checked.stdout + checked.stderr


@needs_bash
@pytest.mark.parametrize("extra", [(), ("--minimal", "--style", "low-code")])
def test_missing_development_style_data_names_the_bundle(tmp_path, extra):
    skills = tmp_path / "skills"
    for name in ("project-setup", "assurance-profile"):
        shutil.copytree(ROOT / "skills" / name, skills / name)
    done = subprocess.run(
        [
            "bash",
            str(skills / "project-setup/scripts/scaffold.sh"),
            "-p",
            "orders",
            "-n",
            "Orders",
            "--no-lock",
            "--target",
            str(tmp_path / "out"),
            *extra,
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert done.returncode == 1, done.stdout + done.stderr
    assert "development-style" in done.stderr
    assert "meaningfy-building" in done.stderr
    assert not (tmp_path / "out").exists()


# ---- development-styles stage 2, adversarial: hostile input to --style and the record ---------------


@needs_bash
@pytest.mark.parametrize(
    "value",
    [
        "low-code:$(touch pwned)",
        "low-code:`id`",
        "low-code:DEC|x",
        "low-code:DEC&",
        "low-code:../x",
        "$(touch pwned)",
        "../engineered",
        "-low-code",
    ],
)
def test_adv_style_injection_writes_nothing(tmp_path, value):
    done = _assure(tmp_path, "--style", value)
    assert done.returncode == 2, done.stdout + done.stderr
    assert not list(tmp_path.iterdir())
    assert not (ROOT / "pwned").exists()


@needs_bash
@pytest.mark.parametrize(
    "body",
    [
        pytest.param('style = "low-code"\nstyle = "engineered"\n', id="two-styles"),
        pytest.param('style = ["low-code"]\n', id="list"),
        pytest.param('style = "low-code|x"\n', id="metachar"),
        pytest.param(None, id="dangling-link"),
    ],
)
def test_adv_style_hostile_record_refused(tmp_path, body):
    repo, outside = tmp_path / "repo", tmp_path / "outside.toml"
    repo.mkdir()
    if body is None:
        (repo / STYLE_RECORD).symlink_to(outside)
    else:
        (repo / STYLE_RECORD).write_text(body, encoding="utf-8")
    done = _assure(repo, "--force")
    assert done.returncode == 2, done.stdout + done.stderr
    assert not outside.exists()
    assert len(list(repo.iterdir())) == 1


@needs_bash
def test_adv_style_crlf_record_is_read(tmp_path):
    (tmp_path / STYLE_RECORD).write_bytes(b'style = "low-code"\r\n')
    done = _assure(tmp_path, "--dry-run")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "assurance: script" in done.stdout


# ---- one-config-file DD-13: AGENTS.md names a value that no settings file records -------------------

CRITICAL_LIBRARY = ("-a", "library", "--assurance", "critical")


@needs_bash
@pytest.mark.parametrize(
    ("lost", "flags", "offered"),
    [
        ([STYLE_RECORD], (), []),
        ([STYLE_RECORD, "quality-profile.toml"], (), ["--style"]),
        (["quality-profile.toml"], ("-a", "library"), []),
        (["quality-profile.toml"], ("--minimal",), []),
    ],
    ids=["lost-record", "misnamed-settings", "lost-profile", "lost-profile-minimal"],
)
def test_lost_settings_named_in_agents_stop_the_run(tmp_path, lost, flags, offered):
    setup, named = (CRITICAL_LIBRARY, "tier critical")
    if STYLE_RECORD in lost:
        setup, named = (("--style", "low-code"), "style low-code")
    _old_files(tmp_path, *setup)
    for name in lost:
        (tmp_path / name).unlink()
    if len(lost) > 1:  # a moved repository, its one settings file misnamed
        (tmp_path / "skillery_conf.toml").write_text('style = "low-code"\n', encoding="utf-8")
    agents, line = tmp_path / "AGENTS.md", "- **Development style:** "
    # every such line counts, in each form the style check reads
    agents.write_text(
        _text(agents).replace(f"{line}low-code", f"{line}engineered\n  {line}`low-code`"),
        encoding="utf-8",
    )
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, "--force", *flags)
    assert _snapshot(tmp_path) == before
    assert (done.returncode, len(done.stderr.splitlines())) == (2, 1), done.stderr
    assert f"AGENTS.md names the {named} but no settings file records it" in done.stderr
    # the hint offers a flag only where the script then accepts it
    assert [flag for flag in ("--style", "--assurance") if flag in done.stderr] == offered
    # with one old file left, the way out is the move and then the line (DD-17); older scripts refuse
    # the move, so the upgrade steps that copy the newer ones come before it (DD-23), and git is first
    kind, value = named.split()
    ways = [
        "restore it (git log",
        "copy the newer scripts",
        "references/modernizing-existing-projects.md",
        f'skillery_conf.py move {tmp_path} and add the line {kind} = "{value}"',
    ]
    places = [done.stderr.find(way) for way in ways]
    assert places[0] > 0
    if len(lost) == 1:
        assert places == sorted(places)
    else:
        assert places[1:] == [-1, -1, -1]


@needs_bash
def test_a_lone_old_file_gets_no_second_one_from_a_flag(tmp_path):  # DD-17
    _old_files(tmp_path, *CRITICAL_LIBRARY)
    (tmp_path / "quality-profile.toml").unlink()
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, *CRITICAL_LIBRARY, "--force")
    assert (done.returncode, len(done.stderr.splitlines())) == (2, 1), done.stderr
    assert 'tier = "critical" and archetype = "library"' in done.stderr
    assert "skillery_conf.py move" in done.stderr
    assert _snapshot(tmp_path) == before


@needs_bash
@pytest.mark.parametrize(
    ("setup", "flags", "tier"),
    [(CRITICAL_LIBRARY, CRITICAL_LIBRARY, "critical"), ((), (), "standard")],
    ids=["tier-given", "same-values"],
)
def test_lost_settings_with_the_value_given_or_the_default_proceed(tmp_path, setup, flags, tier):
    _old_files(tmp_path, *setup)
    for name in OLD_FILES:
        (tmp_path / name).unlink()
    agents = tmp_path / "AGENTS.md"
    agents.write_text(_text(agents) + "- **Development style:** engineered\n", encoding="utf-8")
    done = _assure(tmp_path, *flags, "--force")
    assert done.returncode == 0, done.stdout + done.stderr
    assert {**DEFAULTS, **_record(tmp_path)}["tier"] == tier


def _moved(repo: Path, *setup: str) -> Path:
    """An old repository after the real move; gives its settings file."""
    _old_files(repo, *setup)
    reader = [sys.executable, "scripts/quality/skillery_conf.py", "move"]
    subprocess.run(reader, cwd=repo, check=True, capture_output=True)
    return repo / CONF


@needs_bash
@pytest.mark.parametrize("mode", ["--force", "--minimal"])
@pytest.mark.parametrize(
    ("setup", "named"),
    [(CRITICAL_LIBRARY, "tier critical"), (("--style", "low-code"), "style low-code")],
    ids=["tier", "style"],
)
@pytest.mark.parametrize(
    "left", [None, "skillery_conf.toml", CONF], ids=["lost", "misnamed", "cut"]
)
def test_lost_new_settings_named_in_agents_stop_the_run(tmp_path, setup, named, left, mode):
    conf, flag = _moved(tmp_path, *setup), setup[-2]
    if left == CONF:  # the file is there, without the line that AGENTS.md names
        conf.write_text("# no key\n", encoding="utf-8")
    elif left:
        conf.rename(tmp_path / left)
    else:
        conf.unlink()
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, mode)
    assert (done.returncode, len(done.stderr.splitlines())) == (2, 1), done.stderr
    assert f"AGENTS.md names the {named} but no settings file records it" in done.stderr
    accepted = left != CONF and (flag, mode) != ("--assurance", "--minimal")
    assert (flag in done.stderr) == accepted
    assert _snapshot(tmp_path) == before


@needs_bash
@pytest.mark.parametrize("archetype", ["product", "library"])
@pytest.mark.parametrize("state", ["new-lost", "new-misnamed", "old-lost", "old-misnamed"])
def test_doc_only_flag_does_not_lift_the_stop_on_a_lost_tier(tmp_path, archetype, state):  # DD-19
    generation, how = state.split("-")
    setup = ("-a", archetype, "--assurance", "critical")
    if generation == "new":
        lost = [_moved(tmp_path, *setup)]
    else:
        _old_files(tmp_path, *setup)
        lost = [tmp_path / name for name in OLD_FILES]
    for path in lost:
        if how == "misnamed":
            path.rename(path.with_name(path.name.replace("-", "_")))
        else:
            path.unlink()
    before = _snapshot(tmp_path)
    done = _assure(tmp_path, "-a", "doc-only", "--force")
    assert _snapshot(tmp_path) == before
    assert (done.returncode, len(done.stderr.splitlines())) == (2, 1), done.stderr
    assert "AGENTS.md names the tier critical but no settings file records it" in done.stderr
    assert "--assurance" not in done.stderr  # refused with doc-only, so not offered


@needs_bash
def test_a_real_doc_only_repository_runs_again(tmp_path):  # DD-19
    assert _assure(tmp_path, "-a", "doc-only").returncode == 0
    assert "**Assurance tier:**" not in _text(tmp_path / "AGENTS.md")
    done = _assure(tmp_path, "-a", "doc-only", "--force")
    assert done.returncode == 0, done.stdout + done.stderr


@needs_bash
@pytest.mark.parametrize("generation", ["new", "old"])
def test_the_promotion_steps_end_in_a_scaffold_that_runs(tmp_path, generation):  # DD-20
    """The numbered steps of `development-style`, *The promotion gate*, done on a repository."""
    if generation == "new":
        assert _assure(tmp_path, "--style", "prototype-first").returncode == 0
        style_file = tmp_path / CONF
    else:  # moved first, as the text before the steps says (DD-23): older scripts need both lines
        body = " ".join(_text(ROOT / "skills/development-style/SKILL.md").split())
        moved_first = "A repository that still has the two old files is moved first"
        gate = body.index("### The promotion gate")
        assert gate < body.index(moved_first) < body.index("1. Hand over")
        style_file = _moved(tmp_path, "--style", "prototype-first")
    # step 2: the entry, the style line of the settings and the one of AGENTS.md
    entry = (
        '\n[[gate]]\noutcome = "promote"\nto = "engineered"\ndate = 2026-02-03\ndecision = "DEC-4"\n'
        'content_approved_by = "A"\npromotion_approved_by = "B"\n'
    )
    settings = _text(style_file).replace('style = "prototype-first"\n', "") + entry
    style_file.write_text(settings, encoding="utf-8")
    agents = tmp_path / "AGENTS.md"
    lines = [n for n in _text(agents).splitlines(True) if "**Development style:**" not in n]
    # step 3: no tier line is written here, and the tier line of AGENTS.md names the new default
    assert "tier =" not in settings
    old_tier, new_tier = "**Assurance tier:** script", "**Assurance tier:** standard"
    assert old_tier in "".join(lines)
    agents.write_text("".join(lines), encoding="utf-8")
    refused = _assure(tmp_path, "--skip-existing")  # what the steps gave without the tier line
    assert refused.returncode == 2, refused.stdout + refused.stderr
    agents.write_text("".join(lines).replace(old_tier, new_tier), encoding="utf-8")
    # step 4
    done = _assure(tmp_path, "--skip-existing")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "without the tier line" not in done.stdout
    assert _text(style_file) == settings
    checked = _check_style(tmp_path)
    assert checked.returncode == 0, checked.stdout + checked.stderr


@needs_bash
def test_a_lost_style_given_again_is_accepted(tmp_path):
    _moved(tmp_path, "--style", "low-code").unlink()
    done = _assure(tmp_path, "--style", "low-code", "--force")
    assert done.returncode == 0, done.stdout + done.stderr
    assert _record(tmp_path)["style"] == "low-code"


@needs_bash
def test_a_minimal_rerun_takes_the_tier_of_the_recorded_style(tmp_path):
    conf = _moved(tmp_path, "--style", "low-code")
    before = _text(conf)
    done = _assure(tmp_path, "--minimal", "--skip-existing")  # AGENTS.md names script, as it should
    assert done.returncode == 0, done.stdout + done.stderr
    assert _text(conf) == before


@needs_bash
@pytest.mark.parametrize(("decision", "code"), [('decision = "DEC-9"\n', 0), ("", 2)])
def test_critical_light_style_takes_the_decision_of_the_new_file(tmp_path, decision, code):
    gate = f'\n[[gate]]\noutcome = "setup"\nto = "low-code"\ndate = "2026-01-01"\n{decision}'
    _settings(tmp_path, {CONF: f'style = "low-code"\ntier = "critical"\n{gate}'})
    done = _assure(tmp_path, "--style", "low-code:DEC-1", "--dry-run")
    assert done.returncode == code, done.stdout + done.stderr


# --- AI attribution off from the first commit (#409) ---

ATTRIBUTION_OFF = {"commit": "", "pr": "", "sessionUrl": False}


@needs_bash
@pytest.mark.parametrize(
    "extra",
    [(), ("-a", "library"), ("-a", "doc-only"), ("--assurance", "script"), ("--minimal",)],
    ids=["product", "library", "doc-only", "script", "minimal"],
)
def test_scaffold_switches_ai_attribution_off(tmp_path, extra):
    _scaffold(tmp_path, *extra)
    settings = json.loads(_text(tmp_path / ".claude/settings.json"))
    assert settings["attribution"] == ATTRIBUTION_OFF


def _settings_run(repo: Path, content: str, mode: str) -> str:
    """The scaffolder's output over an existing settings file, which must stay as it was."""
    path = repo / ".claude/settings.json"
    path.parent.mkdir()
    path.write_text(content, encoding="utf-8")
    done = subprocess.run(
        [
            "bash",
            str(SCAFFOLD),
            "-p",
            "orders",
            "-n",
            "Order Processing",
            "--minimal",
            "--target",
            str(repo),
            mode,
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert _text(path) == content
    return done.stdout


@needs_bash
@pytest.mark.parametrize("mode", ["--dry-run", "--skip-existing", "--force"])
@pytest.mark.parametrize(
    "content",
    [
        "{}",
        "[]",
        "not json",
        '{"attribution": true}',
        '{"attribution": {"commit": "", "pr": ""}}',
        '{"attribution": {"commit": "By Claude", "pr": "", "sessionUrl": false}}',
    ],
    ids=["absent", "not an object", "unreadable", "on", "session link left on", "commit text"],
)
def test_existing_settings_that_leave_attribution_on_are_reported(tmp_path, mode, content):
    lines = [
        ln for ln in _settings_run(tmp_path, content, mode).splitlines() if "AI attribution" in ln
    ]
    assert len(lines) == 1
    assert ".claude/settings.json" in lines[0]


@needs_bash
@pytest.mark.parametrize("mode", ["--dry-run", "--skip-existing", "--force"])
@pytest.mark.parametrize("attribution", [ATTRIBUTION_OFF, False], ids=["object", "false"])
def test_existing_settings_with_attribution_off_are_not_reported(tmp_path, mode, attribution):
    content = json.dumps({"model": "opus", "attribution": attribution})
    assert "AI attribution" not in _settings_run(tmp_path, content, mode)


# SHA-256 of https://www.apache.org/licenses/LICENSE-2.0.txt
APACHE_2_0_SHA256 = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"


@needs_bash
def test_the_scaffolded_licence_is_the_official_apache_text(tmp_path: Path):
    before = time.strftime("%Y")
    _scaffold(tmp_path)
    years = {before, time.strftime("%Y")}  # two only over a change of year
    assert hashlib.sha256((tmp_path / "LICENSE").read_bytes()).hexdigest() == APACHE_2_0_SHA256
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    section = readme.split("\n## License\n", 1)[1].split("\n## ", 1)[0]
    assert any(f"\nCopyright {year} Meaningfy.\n" in section for year in years)
