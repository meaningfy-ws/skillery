"""SK-2 `probe_coverage` (design D-6): every listed skill has a trigger probe, every probe names a listed skill."""

from __future__ import annotations

from pathlib import Path

import yaml

from tools.repo_lint import lint
from tools.repo_lint.contract import CheckResult, Exempt, Finding

PROBES_REL = "tests/trigger_probes.yaml"


def probe_coverage(repo: Path) -> CheckResult:
    result = CheckResult()
    skills = set(lint._skill_dirs(repo))
    procedures = lint._procedures(repo)
    result.exempt = [
        Exempt(f"skills/{p}/SKILL.md", "procedure: typed, never listed") for p in sorted(procedures)
    ]
    try:
        data = yaml.safe_load((repo / PROBES_REL).read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        result.findings.append(
            Finding(
                PROBES_REL,
                None,
                f"{PROBES_REL} missing or unparseable: {exc}",
                f"create a parseable {PROBES_REL} with a `probes:` list",
            )
        )
        return result
    probes = data.get("probes", []) if isinstance(data, dict) else []
    covered: set[str] = set()
    for entry in probes:
        expect = entry.get("expect") if isinstance(entry, dict) else None
        if expect not in skills:
            result.findings.append(
                Finding(
                    PROBES_REL,
                    None,
                    f"probe expects unknown skill '{expect}'",
                    "name an existing skill in `expect`, or remove the probe",
                )
            )
        elif expect in procedures:
            result.findings.append(
                Finding(
                    PROBES_REL,
                    None,
                    f"probe expects procedure '{expect}', which is never listed",
                    "remove the probe: procedures are typed, never listed",
                )
            )
        else:
            covered.add(expect)
    for name in sorted(skills - procedures - covered):
        result.findings.append(
            Finding(
                f"skills/{name}/SKILL.md",
                None,
                f"skill '{name}' has no trigger probe (coverage gap)",
                f"add a probe with `expect: {name}` to {PROBES_REL}",
            )
        )
    return result
