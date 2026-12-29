"""`lint_skills` (#690): skillery's skill checks on one skills folder of any repository.

How it fails: a folder it cannot read passes, a check is skipped without a word, or its verdict on a
skill differs from the one of skillery's own lint.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tools.repo_lint import contract, lint, skills
from tools.repo_lint.contract import CheckResult, Exempt
from tools.repo_lint.skills import lint_skills

REPO = Path(__file__).resolve().parents[1]
FACETS, PROBES, BUDGET = "facets.yaml", "tests/trigger_probes.yaml", "skill-budget.yaml"
SUPPORT = {"facets": REPO / FACETS, "probes": REPO / PROBES, "budget": REPO / BUDGET}
GOOD = (
    "---\nname: {name}\ndescription: Use to do {name}.\nmetadata:\n  type: practice\n---\n"
    "# {name}\n\n{extra}\n\n## Boundary & Related Skills\n\n**Owns:** {name}.\n"
)
# What the first caller ran by name before this function existed: each must stay in it.
FIRST_CALLER = {
    "frontmatter_present_errors",
    "frontmatter_strict_yaml",
    "frontmatter_keys",
    "name_mismatch",
    "description_too_long",
    "prose_budget",
    "reference_pointers",
    "boundary_section_present",
    "body_agnosticism",
    "facets_declared",
    "broken_links",
    "description_caps",
    "probe_coverage",
}


def _skill(folder: Path, name: str, extra: str = "") -> Path:
    path = folder / name / "SKILL.md"
    path.parent.mkdir(parents=True)
    path.write_text(GOOD.format(name=name, extra=extra), encoding="utf-8")
    return path


def _file(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def _messages(result: CheckResult) -> list[str]:
    return [f.message for f in result.findings]


def _check_names(result: CheckResult) -> set[str]:
    return {m.split(":")[0] for m in _messages(result)}


# ------------------------------------------------------------------ the four traps
def test_a_folder_with_any_name_is_checked(tmp_path):
    _skill(tmp_path / "plugin-skills", "a").write_text("no frontmatter", encoding="utf-8")
    assert "frontmatter_present_errors: a: SKILL.md has no top-of-file YAML frontmatter" in (
        _messages(lint_skills(tmp_path / "plugin-skills"))
    )


@pytest.mark.parametrize("make", [False, True], ids=["missing", "empty"])
def test_a_folder_without_a_skill_is_a_finding(tmp_path, make):
    folder = tmp_path / "skills"
    if make:
        folder.mkdir()
    result = lint_skills(folder)
    assert [(f.file, f.message) for f in result.findings] == [(str(folder), "no skill found")]


def test_a_linked_skill_is_read_like_a_real_one(tmp_path):
    links = "[gone](gone.md) [out](../../out.md) [linked](linked.md)"
    source = _skill(tmp_path / "source", "a", links).parent
    _file(source / "real.md", "# Real\n")
    (source / "linked.md").symlink_to("real.md")
    (tmp_path / "skills").mkdir()
    (tmp_path / "skills/a").symlink_to("../source/a")  # relative, as git keeps it
    messages = _messages(lint_skills(tmp_path / "skills"))
    assert [m for m in messages if m.startswith("broken_links")] == [
        "broken_links: skills/a/SKILL.md -> gone.md",
        "broken_links: skills/a/SKILL.md -> ../../out.md",
    ]
    assert [m for m in messages if m.startswith("cross_skill_paths: skills/a/SKILL.md: links out")]
    assert not [m for m in messages if "check crashed" in m]


def test_a_link_that_leads_nowhere_is_a_finding(tmp_path):
    _skill(tmp_path / "skills", "a")
    link = tmp_path / "skills/b"
    link.symlink_to("../no-such-skill")
    result = lint_skills(tmp_path / "skills")
    assert [f.file for f in result.findings] == [str(link)]
    assert result.findings[0].message.startswith("cannot be read: ")


def test_links_that_lead_back_up_are_not_followed(tmp_path):
    for name in ("a", "b"):
        _skill(tmp_path / "skills", name)
        (tmp_path / "skills" / name / "all").symlink_to("..")
    assert lint_skills(tmp_path / "skills").findings == []
    up = tmp_path / "skills/up"
    up.symlink_to("..")
    assert [(f.file, f.message) for f in lint_skills(tmp_path / "skills").findings] == [
        (str(up), "cannot be read: it leads back to a folder that holds it")
    ]


@pytest.mark.skipif(os.geteuid() == 0, reason="root reads every folder")
def test_a_folder_that_cannot_be_read_is_a_finding(tmp_path):
    folder = tmp_path / "skills"
    _skill(folder, "a")
    folder.chmod(0)
    try:
        messages = _messages(lint_skills(folder))
    finally:
        folder.chmod(0o755)
    assert messages[0].startswith("cannot be read: ")


def test_a_link_to_a_page_of_skillery_is_checked_in_skillery(tmp_path):
    address = "https://github.com/meaningfy-ws/skillery/blob/develop"
    _skill(tmp_path / "skills", "a", f"[good]({address}/AGENTS.md) [bad]({address}/NO-SUCH.md)")
    assert _messages(lint_skills(tmp_path / "skills")) == [
        f"broken_links: skills/a/SKILL.md -> {address}/NO-SUCH.md"
    ]


# ------------------------------------------------------------------ the arguments
def test_a_clean_folder_has_no_finding_and_names_what_was_not_run(tmp_path):
    _skill(tmp_path / "skills", "a")
    assert lint_skills(tmp_path / "skills") == CheckResult(
        [],
        [
            Exempt("bundles.yaml", "description_caps: absent: sum not computed"),
            Exempt("facets.yaml", "facets_declared, skill_type_declared not run: no facets given"),
            Exempt("tests/trigger_probes.yaml", "probe_coverage not run: no probes given"),
        ],
    )


def test_an_exception_of_the_budget_file_is_honoured(tmp_path):
    _skill(tmp_path / "skills", "a", "word " * 6000)
    budget = _file(tmp_path / "any-name.yaml", 'over_budget:\n  a: "a recorded reason"\n')
    assert _check_names(lint_skills(tmp_path / "skills")) == {"prose_budget"}
    assert _messages(lint_skills(tmp_path / "skills", budget=budget)) == []


@pytest.mark.parametrize("argument", ["facets", "probes", "budget"])
def test_a_given_file_that_does_not_exist_is_a_finding(tmp_path, argument):
    _skill(tmp_path / "skills", "a")
    gone = tmp_path / "gone.yaml"
    result = lint_skills(tmp_path / "skills", **{argument: gone})
    assert [(f.file, f.message) for f in result.findings] == [
        (str(gone), f"the {argument} file does not exist")
    ]


def test_facets_without_skill_types_run_the_facets_check_only(tmp_path):
    _skill(tmp_path / "skills", "a")
    facets = _file(tmp_path / "f.yaml", "facets:\n  area:\n    legal: contracts\n")
    result = lint_skills(tmp_path / "skills", facets=facets)
    assert _messages(result) == ["facets_declared: a: missing facet 'metadata.area'"]
    reason = "skill_type_declared not run: no skill_facets.type"
    assert Exempt("facets.yaml", reason) in result.exempt


@pytest.mark.parametrize("text", ["", "facet:\n  area:\n    legal: contracts\n"])
def test_facets_without_a_vocabulary_are_named_as_not_checked(tmp_path, text):
    _skill(tmp_path / "skills", "a")
    result = lint_skills(tmp_path / "skills", facets=_file(tmp_path / "f.yaml", text))
    assert Exempt("facets.yaml", "facets_declared not run: no facets in the file") in result.exempt


def test_a_link_out_of_the_folder_is_looked_up_beside_the_real_folder(tmp_path):
    _skill(tmp_path / "plug", "a")
    _file(tmp_path / "beside.md", "# Beside\n")
    _file(
        tmp_path / "plug/README.md",
        "[a](../beside.md) [b](../skills/a/SKILL.md) [c](../facets.yaml)\n",
    )
    facets = _file(tmp_path / "f.yaml", "facets: {}\n")
    assert _messages(lint_skills(tmp_path / "plug", facets=facets)) == [
        "broken_links: skills/README.md -> ../skills/a/SKILL.md",
        "broken_links: skills/README.md -> ../facets.yaml",
    ]


def test_a_check_that_crashes_is_a_finding_and_the_others_run(tmp_path):
    _skill(tmp_path / "skills", "a", "[gone](gone.md)")
    result = lint_skills(
        tmp_path / "skills", facets=_file(tmp_path / "f.yaml", "- a list, not a mapping\n")
    )
    assert _check_names(result) == {"broken_links", "facets_declared"}
    assert [m for m in _messages(result) if m.startswith("facets_declared: check crashed: ")]


def test_the_folder_is_left_as_it_was(tmp_path):
    _skill(tmp_path / "skills", "a")
    lint_skills(tmp_path / "skills")
    assert [p.name for p in tmp_path.rglob("*")] == ["skills", "a", "SKILL.md"]


# ------------------------------------------------------------------ the same verdict as skillery's lint
def _own_lint(root: Path) -> set[str]:
    """What skillery's lint says about the skills of `root`, by the checks `lint_skills` runs."""
    report = contract.run(root, legacy=lint.ALL_CHECKS)
    names = {check.__name__ for check in skills.CHECKS}
    assert names <= {e.id for e in report.entries}, "a check that skillery's own lint does not run"
    return {
        f"{e.id}: {f.message}"
        for e in report.entries
        if e.id in names
        for f in e.result.findings
        if e.id != "broken_links" or f.message.startswith("skills/")
    }


def test_skillerys_own_skills_get_the_verdict_of_its_own_lint():
    result = lint_skills(REPO / "skills", **SUPPORT)
    assert set(_messages(result)) == _own_lint(REPO)


def _break(folder: Path) -> None:
    """At least one defect for every check, in copies of skillery's own skills."""

    def edit(name: str, old: str, new: str) -> None:
        path = folder / name / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        assert old in text, f"{name}: {old!r}"
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    (folder / "bdd-gherkin/SKILL.md").write_text("no frontmatter\n", encoding="utf-8")
    edit("clarity-gate", "name: clarity-gate", "name: other")
    edit("cosmic-python", "\ndescription:", "\nunknown-key: x\ndescription:")
    edit("test-strategy", "\ndescription:", f"\ndescription: {'<b> ' * 300}\nwas:")
    edit("rulebook", "\ndescription:", "\ndescription: a: b: c\nwas:")
    edit("contract-practice", "## Boundary", "## Borders")
    edit("contract-practice", "area:", "area-was:")
    edit("rule-learner", "type:", "type-was:")
    address = "https://github.com/meaningfy-ws/skillery/blob/develop/NO-SUCH.md"
    # `../../AGENTS.md` exists beside the folder: a link out of the skill, not a broken one.
    links = f"[a](gone.md) [b](../../AGENTS.md) [c](../../gone.md) [d]({address})"
    with (folder / "live-conversation/SKILL.md").open("a", encoding="utf-8") as file:
        file.write(f"\n{links}\nSee `.claude/settings.json`.\n\nSee `references/unnamed.md`.\n\n")
        file.write("word " * 6000 + "\nline" * 700)
    (folder / "README.md").write_text("[a](../AGENTS.md) [b](../gone.md)\n", encoding="utf-8")
    skill = folder / "epic-planning"
    (skill / "shared.md").symlink_to("../../AGENTS.md")
    (skill / "other").symlink_to("../clarity-gate")
    (skill / "own.md").symlink_to("SKILL.md")
    with (skill / "SKILL.md").open("a", encoding="utf-8") as file:
        file.write("\n[a](shared.md) [b](other/SKILL.md) [c](own.md)\n")
    page = "../docs/modules/ROOT/pages/development/index.adoc"
    (folder / "page.adoc").write_text(f"xref:{page}#no-such-anchor[a]\n", encoding="utf-8")
    (folder / "live-conversation/references").mkdir(exist_ok=True)
    (folder / "live-conversation/references/unnamed.md").write_text("# x\n", encoding="utf-8")
    _skill(folder, "no-probe")


def test_broken_skills_get_the_verdict_of_skillerys_own_lint(tmp_path):
    for entry in REPO.iterdir():
        if entry.name not in ("skills", ".git", ".gates"):
            (tmp_path / entry.name).symlink_to(entry)
    shutil.copytree(REPO / "skills", tmp_path / "skills")
    _break(tmp_path / "skills")
    result = lint_skills(tmp_path / "skills", **SUPPORT)
    assert set(_messages(result)) == _own_lint(tmp_path)
    assert _check_names(result) == {check.__name__ for check in skills.CHECKS}


def test_no_check_is_dropped():
    assert {check.__name__ for check in skills.CHECKS} == FIRST_CALLER | {
        "frontmatter_errors",
        "skill_too_long",
        "description_angle_brackets",
        "cross_skill_paths",
        "skill_type_declared",
    }


# ------------------------------------------------------------------ from another repository
def test_another_repository_calls_it_from_its_own_folder(tmp_path):
    _skill(tmp_path / "skills", "a", "[gone](gone.md)")
    code = (
        "from pathlib import Path\n"
        "from tools.repo_lint.skills import lint_skills\n"
        "for f in lint_skills(Path('skills')).findings: print(f.message)\n"
    )
    run = subprocess.run(
        [sys.executable, "-c", code],
        cwd=tmp_path,
        env={"PYTHONPATH": str(REPO), "PATH": os.defpath},
        capture_output=True,
        text=True,
    )
    assert (run.returncode, run.stdout, run.stderr) == (
        0,
        "broken_links: skills/a/SKILL.md -> gone.md\n",
        "",
    )
