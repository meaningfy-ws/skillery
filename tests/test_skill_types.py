"""SK-1 `skill_type_declared`: the pieces the shared fixture harness does not run (skill-types D-4)."""

from pathlib import Path

import yaml

from tests.test_lint_fixtures import FIXTURES, _write
from tools.repo_lint.checks.skill_types import skill_type_declared

FIXTURE = yaml.safe_load((FIXTURES / "skill_type_declared.yaml").read_text(encoding="utf-8"))


def test_without_facets_yaml_the_single_facets_finding_is_the_whole_run(tmp_path: Path) -> None:
    tree = FIXTURE["fail_no_facets"]
    _write(tmp_path, tree["files"])
    result = skill_type_declared(tmp_path)
    assert [(f.file, f.message) for f in result.findings] == [
        ("facets.yaml", "no skill_facets.type")
    ]
    assert all(f.fix for f in result.findings)


REPO = Path(__file__).resolve().parent.parent


def test_the_check_is_blocking_with_no_waiver() -> None:
    rows = yaml.safe_load((REPO / "tools/repo_lint/registry.yaml").read_text(encoding="utf-8"))[
        "checks"
    ]
    row = next(r for r in rows if r["id"] == "skill_type_declared")
    assert row["level"] == "blocking"
    assert "owner" not in row
    assert "due" not in row


def test_the_skill_template_passes_the_check(tmp_path: Path) -> None:
    template = (REPO / "docs/modules/ROOT/examples/skill-template.md").read_text(encoding="utf-8")
    assert template.startswith("---\n"), "a copy must open with its frontmatter"
    front = template.split("---\n")[1].replace("type: <type>", "type: practice")
    assert "type: practice" in front
    assert "posture" not in front
    files = dict(FIXTURE["pass"]["files"])
    files["skills/new/SKILL.md"] = f"---\n{front}---\n"
    _write(tmp_path, files)
    assert skill_type_declared(tmp_path).findings == []


def test_a_list_type_is_exempt_not_a_finding(tmp_path: Path) -> None:
    _write(tmp_path, FIXTURE["pass"]["files"])
    result = skill_type_declared(tmp_path)
    assert result.findings == []
    assert [(e.file, e.reason) for e in result.exempt] == [
        ("skills/multi/SKILL.md", "non-string: metadata rule reports it")
    ]
