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
    assert [(f.file, f.message) for f in result.findings] == [("facets.yaml", "no skill_facets.type")]
    assert all(f.fix for f in result.findings)


def test_a_list_type_is_exempt_not_a_finding(tmp_path: Path) -> None:
    _write(tmp_path, FIXTURE["pass"]["files"])
    result = skill_type_declared(tmp_path)
    assert result.findings == []
    assert [(e.file, e.reason) for e in result.exempt] == [
        ("skills/multi/SKILL.md", "non-string: metadata rule reports it")
    ]
