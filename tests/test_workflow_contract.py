"""`workflow_schema` (SY-2): the two findings a fixture tree cannot carry (design D-5, INV-1); and
`workflow_refs_resolve` (SK-4): a missing or unparseable source file is one finding (D-5, INV-3)."""
import builtins
from pathlib import Path

import pytest

from tools.repo_lint.checks import workflow_contract
from tools.repo_lint.contract import Exempt

_SOURCES = {
    workflow_contract.ROLES_REL: ('{"roles": {"lead": {}}}', "{"),
    workflow_contract.DEPENDENCIES_REL: ("- name: x\n  kind: skill\n", ": ["),
    workflow_contract.ROADMAP_REL: ("initiatives:\n  - id: i\n    epics:\n      - id: e\n", "initiatives: ["),
}
_WORKFLOW = ('{"name": "w", "phases": [{"id": "a", "loads": ["x"], "proponent": "lead", '
             '"opponent": {"none_yet": "e"}}]}')


@pytest.mark.parametrize("broken", ["missing", "unparseable"])
@pytest.mark.parametrize("source", list(_SOURCES))
def test_a_missing_or_unparseable_source_is_one_finding_naming_it(tmp_path: Path, source: str, broken: str) -> None:
    (tmp_path / "skills/s/assets/workflows").mkdir(parents=True)
    (tmp_path / "skills/s/assets/workflows/w.workflow.json").write_text(_WORKFLOW, encoding="utf-8")
    for rel, (good, bad) in _SOURCES.items():
        if rel == source and broken == "missing":
            continue
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(bad if rel == source else good, encoding="utf-8")
    result = workflow_contract.workflow_refs_resolve(tmp_path)
    assert [(f.file, "missing or unparseable" in f.message) for f in result.findings] == [(source, True)]
    assert result.findings[0].fix


_BUNDLES = ("name: m\nowner: {name: M, email: m@m.ws}\ndescription: C\nbundles:\n"
            "  - {name: b-own, description: O, audience: all, skills: %s, agents: []}\n"
            "  - {name: b-other, description: X, audience: all, skills: %s, agents: []}\n")


@pytest.mark.parametrize("bundles, reason", [
    ("not: [valid", "invalid: bundle_gates reports it"),
    (_BUNDLES % ("[]", "[far]"), "owning skill in no bundle"),
    (_BUNDLES % ("[s, far]", "[s]"), "owning skill in two bundles: b-own, b-other"),
], ids=["invalid", "owner-in-no-bundle", "owner-in-two-bundles"])
def test_reach_is_skipped_when_the_owning_bundle_is_unknown(tmp_path: Path, bundles: str, reason: str) -> None:
    (tmp_path / "skills/s/assets/workflows").mkdir(parents=True)
    (tmp_path / "skills/far").mkdir(parents=True)
    (tmp_path / "skills/s/assets/workflows/w.workflow.json").write_text(
        '{"name": "w", "phases": [{"id": "a", "loads": ["far"]}]}', encoding="utf-8")
    (tmp_path / "bundles.yaml").write_text(bundles, encoding="utf-8")
    (tmp_path / workflow_contract.DEPENDENCIES_REL).write_text("- name: x\n  kind: skill\n", encoding="utf-8")
    result = workflow_contract.workflow_refs_resolve(tmp_path)
    assert result.findings == []
    assert result.exempt == [Exempt("skills/s/assets/workflows/w.workflow.json", reason)]


def test_a_missing_schema_is_one_finding(tmp_path: Path) -> None:
    result = workflow_contract.workflow_schema(tmp_path)
    assert [f.file for f in result.findings] == [workflow_contract.SCHEMA_REL]
    assert "missing" in result.findings[0].message
    assert result.findings[0].fix


def test_a_missing_jsonschema_package_is_one_finding(tmp_path: Path, monkeypatch) -> None:
    real_import = builtins.__import__

    def no_jsonschema(name, *args, **kwargs):
        if name == "jsonschema":
            raise ImportError("no jsonschema")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_jsonschema)
    result = workflow_contract.workflow_schema(tmp_path)
    assert len(result.findings) == 1
    assert result.findings[0].message == "jsonschema is not installed"
    assert "pip install -r requirements-dev.txt" in result.findings[0].fix
