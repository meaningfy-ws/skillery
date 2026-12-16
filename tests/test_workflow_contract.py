"""`workflow_schema` (SY-2): the two findings a fixture tree cannot carry (design D-5, INV-1)."""
import builtins
from pathlib import Path

from tools.repo_lint.checks import workflow_contract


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
