"""Contract checks beyond their fixtures: the catalogue reader's failure shapes (design D-4, A-1)."""

from pathlib import Path

import pytest

from tools.repo_lint.checks.contract_checks import check_cites_requirement, requirement_ids

CATALOGUE = "skills/guardrails/assets/requirements.yaml"
REGISTRY = "tools/repo_lint/registry.yaml"
ROW = "checks:\n  - id: a\n    function: x:y\n    requirement: SK-2\n    level: blocking\n"


def _tree(root: Path, catalogue: str | None) -> Path:
    (root / "tools/repo_lint").mkdir(parents=True)
    (root / REGISTRY).write_text(ROW, encoding="utf-8")
    if catalogue is not None:
        (root / CATALOGUE).parent.mkdir(parents=True)
        (root / CATALOGUE).write_text(catalogue, encoding="utf-8")
    return root


def test_requirement_ids_reads_the_real_catalogue() -> None:
    ids = requirement_ids(Path(__file__).resolve().parents[1])
    assert {"SK-2", "LI-2"} <= ids


@pytest.mark.parametrize(
    "catalogue",
    [None, "- id: SK-2\n", "requirements: nope\n", "requirements:\n  - SK-2\n", ": : :\n"],
    ids=["missing", "top-level list", "not a list", "entry not a mapping", "unparseable"],
)
def test_unreadable_catalogue_is_one_finding_naming_the_file(
    tmp_path: Path, catalogue: str | None
) -> None:
    findings = check_cites_requirement(_tree(tmp_path, catalogue)).findings
    assert [f.file for f in findings] == [CATALOGUE]
    assert findings[0].fix


def test_tree_without_registry_has_no_finding(tmp_path: Path) -> None:
    assert check_cites_requirement(tmp_path).findings == []
