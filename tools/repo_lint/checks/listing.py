"""SK-3 `description_caps` (skill-types D-5): a listed skill's description is within its type's cap, and
the listed lines `- <bundle>:<name>: <description>` sum to at most LISTING_CAP.

Measured 2026-12-13 (agent-runtime D-1): the session's skill listing holds 30,000 characters on Opus and
Sonnet 5.5; other plugins use 10,652 of them, leaving 19,348 for ours.
"""

from __future__ import annotations

from pathlib import Path

from tools.repo_lint import lint
from tools.repo_lint.contract import CheckResult, Exempt, Finding

BUNDLES_REL = "bundles.yaml"
LISTING_CAP = 19000
CAPS = {"policy": 200, "template": 200, "methodology": 320, "practice": 320}


def description_caps(repo: Path) -> CheckResult:
    result = CheckResult()
    repo = Path(repo)
    bundles = lint._bundle_list(repo) if (repo / BUNDLES_REL).is_file() else None
    bundle_of = {s: b["name"] for b in bundles or [] for s in b["skills"]}
    total = 0
    for name, path in sorted(lint._skill_paths(repo).items()):
        rel = path.relative_to(repo).as_posix()
        fm = lint._frontmatter(path.read_text(encoding="utf-8")) or {}
        if fm.get(lint.HIDE_KEY) is True:
            result.exempt.append(Exempt(rel, "hidden: typed, never listed"))
            continue
        meta = fm.get("metadata")
        kind = meta.get("type") if isinstance(meta, dict) else None
        desc = str(fm.get("description", ""))
        cap = CAPS.get(kind) if isinstance(kind, str) else None
        if cap is None:
            result.exempt.append(Exempt(rel, "untyped: skill_type_declared reports it"))
        elif len(desc) > cap:
            result.findings.append(
                Finding(
                    rel,
                    None,
                    f"{kind} description is {len(desc)} characters (cap {cap})",
                    f"shorten it to {cap} characters or fewer",
                )
            )
        if name in bundle_of:
            total += len(f"- {bundle_of[name]}:{name}: {desc}")
    if bundles is None:
        reason = (
            "absent: sum not computed"
            if not (repo / BUNDLES_REL).is_file()
            else "invalid: bundle_gates reports it"
        )
        result.exempt.append(Exempt(BUNDLES_REL, reason))
    elif total > LISTING_CAP:
        result.findings.append(
            Finding(
                BUNDLES_REL,
                None,
                f"listed descriptions total {total} characters (limit {LISTING_CAP})",
                "shorten listed descriptions, or hide a skill with disable-model-invocation",
            )
        )
    return result
