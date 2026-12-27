"""Role inventory contract checks (agent-contract D-7)."""

from __future__ import annotations

from pathlib import Path

from tools.repo_lint import lint
from tools.repo_lint.contract import CheckResult, Finding


def role_agent_or_reason(repo: Path) -> CheckResult:
    """BU-4 (agent-contract D-7, INV-5): a role row no `agents/*.md` declares as `metadata.role` carries a
    non-empty `no_agent_reason`. An unreadable inventory is `role_inventory`'s to report: no finding here."""
    result = CheckResult()
    if not (repo / "agents").exists():
        return result
    doc, errors = lint._role_inventory(repo)
    if doc is None or errors:
        return result
    used = {role for _, role, _, _ in lint._agent_roles(repo) if isinstance(role, str)}
    for rid, row in doc.get("roles", {}).items():
        if rid in used:
            continue
        reason = row.get("no_agent_reason")  # a row is an object: the schema errors return above
        if not (isinstance(reason, str) and reason.strip()):
            result.findings.append(
                Finding(
                    lint.ROLE_INVENTORY,
                    None,
                    f"role '{rid}' is declared by no catalogue agent and has no `no_agent_reason`",
                    f"add a non-empty `no_agent_reason` to row '{rid}', or give an agent `metadata.role: {rid}`",
                )
            )
    return result
