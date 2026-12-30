"""Generate quality/setup-manifest.json: what a scaffold lays down, per archetype and tier.

``make check-setup`` in a scaffolded repository compares itself to this file (conformance-and-drift
D-3). ``write`` is called last by ``bundle_gen.write``; ``render`` is what the freshness test compares.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import re
import subprocess
import tempfile
from pathlib import Path

MANIFEST = "quality/setup-manifest.json"
SCAFFOLD = "skills/project-setup/scripts/scaffold.sh"
MAKEFILE_TEMPLATE = "skills/project-setup/assets/templates/root/Makefile.tmpl"
AGENTS_TEMPLATE = "skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl"
ARCHETYPES = ("product", "library")
TIERS = ("script", "standard", "critical")
DOC_ONLY = "doc-only"  # no tier: one key of its own
EXCLUDED_ROOTS = ("pkg", "tests", ".git")
# check-setup downloads the newest manifest: an unmoved repository must not miss the new file.
SETTINGS_FILES = ("skillery-conf.toml", "development-style.toml", "quality-profile.toml")
SCRIPTS = "scripts/quality"


def _scaffold(repo: Path, archetype: str, tier: str | None, target: Path) -> None:
    subprocess.run(
        [
            "bash",
            str(repo / SCAFFOLD),
            "-p",
            "pkg",
            "-n",
            "Pkg",
            "-a",
            archetype,
            *(("--assurance", tier) if tier else ()),
            "--no-docs",
            "--no-infra",
            "--no-ci",
            "--no-lock",
            "--target",
            str(target),
        ],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )


def _pin(text: str, name: str) -> str:
    found = re.search(rf"^{name}\s*=\s*(\S+)$", text, re.MULTILINE)
    if not found:
        raise ValueError(f"{name} not found in the Makefile template")
    return found.group(1)


def _files(target: Path) -> list[str]:
    return sorted(
        p.relative_to(target).as_posix()
        for p in target.rglob("*")
        if p.is_file()
        and p.relative_to(target).parts[0] not in EXCLUDED_ROOTS
        and p.relative_to(target).as_posix() not in SETTINGS_FILES
    )


def build(repo: Path) -> dict[str, object]:
    """The manifest as data: seven scaffold runs into temporary folders."""
    repo = Path(repo)
    makefile = (repo / MAKEFILE_TEMPLATE).read_text(encoding="utf-8")
    template = re.search(
        r"meaningfy-template-version:\s*(\S+)", (repo / AGENTS_TEMPLATE).read_text(encoding="utf-8")
    )
    if not template:
        raise ValueError("meaningfy-template-version not found in the AGENTS.md template")
    files: dict[str, list[str]] = {}
    scripts: dict[str, str] = {}
    openspec = _pin(makefile, "OPENSPEC_VERSION")
    for archetype, tier in (*itertools.product(ARCHETYPES, TIERS), (DOC_ONLY, None)):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "repo"
            _scaffold(repo, archetype, tier, target)
            files[f"{archetype}/{tier}" if tier else archetype] = _files(target)
            scaffolded = (target / "Makefile").read_text(encoding="utf-8")
            openspec = _pin(scaffolded, "OPENSPEC_VERSION")
            for path in sorted((target / SCRIPTS).glob("*")):
                if path.is_file():
                    scripts[f"{SCRIPTS}/{path.name}"] = hashlib.sha256(
                        path.read_bytes()
                    ).hexdigest()
    return {
        "version": (repo / "VERSION").read_text(encoding="utf-8").strip(),
        "quality_version": _pin(makefile, "QUALITY_VERSION"),
        "template_version": template.group(1),
        "openspec_version": openspec,
        "files": files,
        "scripts": dict(sorted(scripts.items())),
    }


def render(repo: Path) -> bytes:
    return (json.dumps(build(repo), indent=2, sort_keys=True) + "\n").encode("utf-8")


def write(repo: Path) -> str:
    repo = Path(repo)
    (repo / MANIFEST).parent.mkdir(parents=True, exist_ok=True)
    (repo / MANIFEST).write_bytes(render(repo))
    return MANIFEST
