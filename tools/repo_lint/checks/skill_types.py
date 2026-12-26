"""SK-1 `skill_type_declared` (skill-types D-4): every skill declares one type of the vocabulary."""

from __future__ import annotations

from pathlib import Path

import yaml

from tools.repo_lint import lint
from tools.repo_lint.contract import CheckResult, Exempt, Finding

FACETS_REL = "facets.yaml"
RETIRED = ("invocation", "posture")
_TYPE_KEY = "type"
_METHODOLOGY = "methodology"  # the one type whose skill may own a workflow


def _vocabulary(repo: Path) -> list[str]:
    try:
        data = yaml.safe_load((repo / FACETS_REL).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return []
    block = data.get("skill_facets") if isinstance(data, dict) else None
    types = block.get("type") if isinstance(block, dict) else None
    return list(types) if isinstance(types, dict) else []


def _metadata(path: Path) -> dict[str, object]:
    fm = lint._frontmatter(path.read_text(encoding="utf-8")) or {}
    meta = fm.get("metadata")
    return meta if isinstance(meta, dict) else {}


def _retired(rel: str, meta: dict[str, object], result: CheckResult) -> None:
    for key in RETIRED:
        if key in meta:
            result.findings.append(
                Finding(
                    rel, None, f"retired key metadata.{key}", "remove it (skill-types DEC-2, DEC-3)"
                )
            )


def skill_type_declared(repo: Path) -> CheckResult:
    result = CheckResult()
    repo = Path(repo)
    allowed = _vocabulary(repo)
    if not allowed:
        result.findings.append(
            Finding(FACETS_REL, None, "no skill_facets.type", "add the block (D-1)")
        )
        return result
    shown = ", ".join(allowed)
    for _name, path in sorted(lint._skill_paths(repo).items()):
        rel = path.relative_to(repo).as_posix()
        meta = _metadata(path)
        _retired(rel, meta, result)
        if _TYPE_KEY not in meta:
            result.findings.append(
                Finding(rel, None, "missing metadata.type", f"add type: one of {shown}")
            )
            continue
        value = meta["type"]
        if not isinstance(value, str):
            result.exempt.append(Exempt(rel, "non-string: metadata rule reports it"))
            continue
        if value not in allowed:
            result.findings.append(
                Finding(rel, None, f"type is {value}; allowed: {shown}", "set one value")
            )
            continue
        if value != _METHODOLOGY:
            for wf in sorted((path.parent / "assets" / "workflows").glob("*.workflow.json")):
                result.findings.append(
                    Finding(
                        rel,
                        None,
                        f"owns {wf.relative_to(path.parent).as_posix()} but type is {value}",
                        "type: methodology, or move the workflow",
                    )
                )
    for path in sorted((repo / "agents").glob("*.md")):
        rel = path.relative_to(repo).as_posix()
        meta = _metadata(path)
        _retired(rel, meta, result)
        if _TYPE_KEY in meta:
            result.findings.append(
                Finding(
                    rel,
                    None,
                    "metadata.type is for skills",
                    "remove it; the agent kind is top-level type:",
                )
            )
    return result
