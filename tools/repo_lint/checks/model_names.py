"""SK-12 `model_named_once` (only-opus-and-sonnet D-5): the role inventory is the one file that names a
model. A skill, an agent, a page or a workflow names the role, so a change of model is one edit."""

from __future__ import annotations

import re
from pathlib import Path

from tools.bundle_gen import gen
from tools.repo_lint.contract import CheckResult, Exempt, Finding
from tools.repo_lint.reading import ROLE_INVENTORY

_FOLDERS = ("skills", "agents", "docs/modules", ".github/workflows")
_SUFFIXES = (
    *(".md", ".adoc", ".html", ".json", ".yaml", ".yml", ".toml"),
    *(".py", ".sh", ".js", ".ts", ".tsx", ".hbs", ".j2", ".tmpl", ".template"),
)
_NAME = re.compile(
    rf"(?<![\w-])(?:claude-[\d-]*)?({'|'.join(gen.MODEL_ALIASES)})(?!\w)", re.IGNORECASE
)
_ASSETS = "skills/guardrails/assets"
# A file, or a folder with a closing slash, that names a model for another reason than to choose one.
_EXEMPT = {
    ROLE_INVENTORY: "the one place that states a model",
    f"{_ASSETS}/schemas/agent.schema.yaml": "the names Claude Code accepts",
    f"{_ASSETS}/schemas/workflow.schema.yaml": "the names Claude Code accepts",
    f"{_ASSETS}/session-thresholds.json": "the order of the models by size, to compare two of them",
    "docs/modules/ROOT/pages/development/agent-roles.adoc": "generated from the role inventory",
    "docs/modules/ROOT/pages/environment/token-setup.adoc": "dated measurements, each with its model",
    "skills/session-retrospective/": "reads the model names in recorded sessions",
}


def _exempt_reason(rel: str) -> str | None:
    return next(
        (
            why
            for name, why in _EXEMPT.items()
            if rel == name or (name.endswith("/") and rel.startswith(name))
        ),
        None,
    )


def _without_copies(rel: str, text: str) -> str:
    """The text with each model that `make bundles` writes blanked out; the gate holds those copies."""
    lines = [pin.line for pin in gen.MODEL_PINS if pin.path == rel]
    if rel.startswith(f"{gen.AGENTS_DIR}/"):
        lines.append(gen.AGENT_MODEL)
    for line in lines:
        text = line.sub(lambda m: m.group(1), text, count=1)
    return text


def model_named_once(repo: Path) -> CheckResult:
    """SK-12: no file but the role inventory names a model."""
    result = CheckResult()
    for folder in _FOLDERS:
        for path in sorted((repo / folder).rglob("*")):
            if path.suffix not in _SUFFIXES or not path.is_file():
                continue
            rel = path.relative_to(repo).as_posix()
            text = _without_copies(rel, path.read_text(encoding="utf-8"))
            hits = [
                (n, m.group(1))
                for n, line in enumerate(text.splitlines(), 1)
                for m in _NAME.finditer(line)
            ]
            why = _exempt_reason(rel)
            if hits and why:
                result.exempt.append(Exempt(rel, why))
                continue
            result.findings += [
                Finding(
                    rel,
                    n,
                    f"names the model '{name}'",
                    f"name the role, or a run of {ROLE_INVENTORY}, which alone states its model",
                )
                for n, name in hits
            ]
    return result
