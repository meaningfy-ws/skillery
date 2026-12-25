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
    workflow_contract.ROADMAP_REL: (
        "initiatives:\n  - id: i\n    epics:\n      - id: e\n",
        "initiatives: [",
    ),
}
_WORKFLOW = (
    '{"name": "w", "phases": [{"id": "a", "loads": ["x"], "proponent": "lead", '
    '"opponent": {"none_yet": "e"}}]}'
)


@pytest.mark.parametrize("broken", ["missing", "unparseable"])
@pytest.mark.parametrize("source", list(_SOURCES))
def test_a_missing_or_unparseable_source_is_one_finding_naming_it(
    tmp_path: Path, source: str, broken: str
) -> None:
    (tmp_path / "skills/s/assets/workflows").mkdir(parents=True)
    (tmp_path / "skills/s/assets/workflows/w.workflow.json").write_text(_WORKFLOW, encoding="utf-8")
    for rel, (good, bad) in _SOURCES.items():
        if rel == source and broken == "missing":
            continue
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(bad if rel == source else good, encoding="utf-8")
    result = workflow_contract.workflow_refs_resolve(tmp_path)
    assert [(f.file, "missing or unparseable" in f.message) for f in result.findings] == [
        (source, True)
    ]
    assert result.findings[0].fix


_BUNDLES = (
    "name: m\nowner: {name: M, email: m@m.ws}\ndescription: C\nbundles:\n"
    "  - {name: b-own, description: O, audience: all, skills: %s, agents: []}\n"
    "  - {name: b-other, description: X, audience: all, skills: %s, agents: []}\n"
)


@pytest.mark.parametrize(
    "bundles, reason",
    [
        ("not: [valid", "invalid: bundle_gates reports it"),
        (_BUNDLES % ("[]", "[far]"), "owning skill in no bundle"),
        (_BUNDLES % ("[s, far]", "[s]"), "owning skill in two bundles: b-own, b-other"),
    ],
    ids=["invalid", "owner-in-no-bundle", "owner-in-two-bundles"],
)
def test_reach_is_skipped_when_the_owning_bundle_is_unknown(
    tmp_path: Path, bundles: str, reason: str
) -> None:
    (tmp_path / "skills/s/assets/workflows").mkdir(parents=True)
    (tmp_path / "skills/far").mkdir(parents=True)
    (tmp_path / "skills/s/assets/workflows/w.workflow.json").write_text(
        '{"name": "w", "phases": [{"id": "a", "loads": ["far"]}]}', encoding="utf-8"
    )
    (tmp_path / "bundles.yaml").write_text(bundles, encoding="utf-8")
    (tmp_path / workflow_contract.DEPENDENCIES_REL).write_text(
        "- name: x\n  kind: skill\n", encoding="utf-8"
    )
    result = workflow_contract.workflow_refs_resolve(tmp_path)
    assert result.findings == []
    assert result.exempt == [Exempt("skills/s/assets/workflows/w.workflow.json", reason)]


def _tree(repo: Path, workflow: str, **sources: str) -> None:
    (repo / "skills/s/assets/workflows").mkdir(parents=True)
    (repo / "skills/s/assets/workflows/w.workflow.json").write_text(workflow, encoding="utf-8")
    (repo / "openspec").mkdir()
    (repo / workflow_contract.ROADMAP_REL).write_text(
        sources.get("roadmap", "initiatives: []\n"), encoding="utf-8"
    )


def test_a_workflow_that_loads_nothing_has_no_exempt_row(tmp_path: Path) -> None:
    """#641: no `loads` entry is reach-checked, so nothing is exempt from it, even with no bundles.yaml."""
    _tree(tmp_path, '{"name": "w", "phases": [{"id": "a"}]}')
    result = workflow_contract.workflow_refs_resolve(tmp_path)
    assert (result.findings, result.exempt) == ([], [])


@pytest.mark.parametrize("bad", ["just text", "{id: i, epics: 5}"])
def test_a_malformed_initiative_hides_no_other_one(tmp_path: Path, bad: str) -> None:
    """#641: the bad node is skipped; the epics of the other initiatives still resolve."""
    _tree(
        tmp_path,
        '{"name": "w", "phases": [{"id": "a", "opponent": {"none_yet": "e"}}, '
        '{"id": "b", "opponent": {"none_yet": "ghost"}}]}',
        roadmap=f"initiatives:\n  - {bad}\n  - {{id: j, epics: [{{id: e}}]}}\n",
    )
    findings = workflow_contract.workflow_refs_resolve(tmp_path).findings
    assert ["none_yet 'ghost'" in f.message for f in findings] == [True]


def test_a_missing_schema_is_one_finding(tmp_path: Path) -> None:
    result = workflow_contract.workflow_schema(tmp_path)
    assert [f.file for f in result.findings] == [workflow_contract.SCHEMA_REL]
    assert "missing" in result.findings[0].message
    assert result.findings[0].fix


_SOUND = "type: object\n$defs:\n  override: {type: object}\n"


@pytest.mark.parametrize(
    "schema, default, file, message",
    [
        (_SOUND, True, None, None),
        (
            "type: 3\n$defs:\n  override: {type: object}\n",
            True,
            workflow_contract.SCHEMA_REL,
            "not a valid JSON Schema",
        ),
        ("type: object\n", True, workflow_contract.SCHEMA_REL, "$defs/override"),
        ("type: object\n$defs: 3\n", True, workflow_contract.SCHEMA_REL, "not a valid JSON Schema"),
        (_SOUND + "$ref: '#/$defs/nope'\n", True, workflow_contract.SCHEMA_REL, "nope"),
        (_SOUND, False, workflow_contract.DEFAULTS_GLOB, "no default workflow file"),
    ],
    ids=[
        "sound",
        "malformed schema",
        "no override definition",
        "malformed definitions",
        "dangling reference",
        "no default file",
    ],
)
def test_a_schema_check_that_could_check_nothing_is_one_finding(
    tmp_path: Path, schema, default, file, message
) -> None:
    """#574: a schema that cannot judge, or a glob that matches nothing, must not pass in silence."""
    (tmp_path / workflow_contract.SCHEMA_REL).parent.mkdir(parents=True)
    (tmp_path / workflow_contract.SCHEMA_REL).write_text(schema, encoding="utf-8")
    if default:
        (tmp_path / "skills/s/assets/workflows").mkdir(parents=True)
        (tmp_path / "skills/s/assets/workflows/w.workflow.json").write_text(
            _WORKFLOW, encoding="utf-8"
        )
    findings = workflow_contract.workflow_schema(tmp_path).findings
    assert [f.file for f in findings] == ([file] if file else [])
    assert all(message in f.message and f.fix for f in findings)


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
