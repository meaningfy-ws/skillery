"""SY-2 `workflow_schema` (workflow-contract design D-5): every workflow file is valid against the one schema."""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from tools.repo_lint.contract import CheckResult, Finding

SCHEMA_REL = "skills/guardrails/assets/schemas/workflow.schema.yaml"
DEFAULTS_GLOB = "skills/*/assets/workflows/*.workflow.json"
OVERRIDES_GLOB = "docs/navigator/*.workflow.json"


def _json_path(path) -> str:
    out = "$"
    for part in path:
        out += f"[{part}]" if isinstance(part, int) else f".{part}"
    return out


def workflow_schema(repo: Path) -> CheckResult:
    result = CheckResult()
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        result.findings.append(Finding(SCHEMA_REL, None, "jsonschema is not installed",
                                       "pip install -r requirements-dev.txt"))
        return result
    try:
        schema = yaml.safe_load((repo / SCHEMA_REL).read_text(encoding="utf-8"))
        if not isinstance(schema, dict):
            raise ValueError("not a mapping")
    except (OSError, ValueError, yaml.YAMLError) as exc:
        result.findings.append(Finding(SCHEMA_REL, None, f"{SCHEMA_REL} missing or unparseable: {exc}",
                                       f"create {SCHEMA_REL}, the one workflow schema"))
        return result
    defs = schema.get("$defs", {})
    validators = {
        "default": Draft202012Validator(schema),
        # A repository override is checked against $defs/override when the schema has one.
        "repo": Draft202012Validator({"$ref": "#/$defs/override", "$defs": defs} if "override" in defs else schema),
    }
    files = [(p, "default") for p in sorted(repo.glob(DEFAULTS_GLOB))]
    files += [(p, "repo") for p in sorted(repo.glob(OVERRIDES_GLOB))]
    for path, origin in files:
        rel = path.relative_to(repo).as_posix()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            result.findings.append(Finding(rel, None, f"not valid JSON: {exc}", "make the file one valid JSON object"))
            continue
        error = next(iter(sorted(validators[origin].iter_errors(data), key=lambda e: [str(p) for p in e.path])), None)
        if error is not None:
            result.findings.append(Finding(rel, None, f"{_json_path(error.absolute_path)}: {error.message}",
                                           f"fix the file to match {SCHEMA_REL}"))
    return result
