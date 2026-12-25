"""SK-3 `description_caps`: the pieces the shared fixture harness does not run (skill-types D-5)."""

from pathlib import Path

import yaml

from tests.test_lint_fixtures import FIXTURES, _write
from tools.repo_lint.checks.listing import description_caps

FIXTURE = yaml.safe_load((FIXTURES / "description_caps.yaml").read_text(encoding="utf-8"))


def test_the_pass_tree_reports_the_hidden_and_the_untyped_skill_exempt(tmp_path: Path) -> None:
    _write(tmp_path, FIXTURE["pass"]["files"])
    result = description_caps(tmp_path)
    assert result.findings == []
    assert sorted((e.file, e.reason) for e in result.exempt) == [
        ("skills/hidden/SKILL.md", "hidden: typed, never listed"),
        ("skills/untyped/SKILL.md", "untyped: skill_type_declared reports it"),
    ]


def test_without_bundles_yaml_the_caps_run_and_the_sum_is_exempt(tmp_path: Path) -> None:
    _write(tmp_path, FIXTURE["pass_no_bundles"]["files"])
    result = description_caps(tmp_path)
    assert result.findings == []
    assert [(e.file, e.reason) for e in result.exempt] == [
        ("bundles.yaml", "absent: sum not computed")
    ]


def test_the_caps_still_run_without_bundles_yaml(tmp_path: Path) -> None:
    files = {k: v for k, v in FIXTURE["fail"]["files"].items() if k != "bundles.yaml"}
    _write(tmp_path, files)
    result = description_caps(tmp_path)
    assert sorted(f.file for f in result.findings) == [
        "skills/over-policy/SKILL.md",
        "skills/over-practice/SKILL.md",
        "skills/was-hidden/SKILL.md",
    ]


def test_the_sum_at_the_limit_passes(tmp_path: Path) -> None:
    files = dict(FIXTURE["fail"]["files"])
    for gone in (
        "skills/over-policy/SKILL.md",
        "skills/over-practice/SKILL.md",
        "skills/was-hidden/SKILL.md",
    ):
        del files[gone]
    files["skills/s57/SKILL.md"] = files["skills/s57/SKILL.md"].replace('012345678"', '01234567"')
    _write(tmp_path, files)
    assert description_caps(tmp_path).findings == []


def test_a_template_is_capped_at_200(tmp_path: Path) -> None:
    _write(
        tmp_path,
        {
            "skills/t/SKILL.md": f'---\nname: t\ndescription: "{"x" * 201}"\nmetadata:\n  type: template\n---\n'
        },
    )
    assert [f.message for f in description_caps(tmp_path).findings] == [
        "template description is 201 characters (cap 200)"
    ]
