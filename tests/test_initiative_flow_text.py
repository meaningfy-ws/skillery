"""Text invariants of initiative-flow (openspec/changes/archive/2026-12-15-initiative-flow/design.md, D-7).

INV-1: the two branch patterns live in `meaningfy-git-workflow` only. INV-2: no merge command of the
method deletes the branch. Each task adds its own REQUIRED row with its text.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OWNER = "skills/meaningfy-git-workflow/SKILL.md"
PATTERNS = ("feature/<initiative>", "feature/<epic-id>")

REQUIRED: dict[str, tuple[str, ...]] = {
    "skills/epic-delivery/references/stage-loop.md": (
        "--ff-only",
        "a stage merge keeps the branch",
        "under *done*",
    ),
    "skills/epic-delivery/SKILL.md": (
        "on its own branch",
        "never holds the only copy",
        "reported and never cleaned up",
    ),
    "skills/epic-delivery/assets/templates/handover.md": (
        "on <branch>:",
        "only what blocks the next stage",
    ),
    "skills/meaningfy-git-workflow/SKILL.md": ("names openspec/changes/<id>",),
    "skills/epic-planning/references/initiative.md": (
        "spine files only",
        "a subagent cannot start another",
        "checks the plans together",
        "pinned openspec",
    ),
}


def _text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8").lower()


def test_branch_patterns_single_owner():
    owner = _text(OWNER)
    for pattern in PATTERNS:
        assert pattern in owner, f"{pattern} missing from {OWNER}"
    strays = []
    for top in ("skills", "agents"):
        for path in sorted((ROOT / top).rglob("*.md")):
            rel = path.relative_to(ROOT).as_posix()
            if rel == OWNER:
                continue
            text = path.read_text(encoding="utf-8").lower()
            strays += [f"{rel}: {p}" for p in PATTERNS if p in text]
    assert not strays, strays


def test_no_branch_deleting_merge():
    files = list((ROOT / "skills" / "epic-delivery").rglob("*.md"))
    files.append(ROOT / "docs/modules/ROOT/pages/development/workflows.adoc")
    hits = [
        p.relative_to(ROOT).as_posix()
        for p in files
        if "--delete-branch" in p.read_text(encoding="utf-8").lower()
    ]
    assert not hits, hits


def test_required_phrases():
    missing = [
        f"{rel}: {phrase}"
        for rel, phrases in REQUIRED.items()
        for phrase in phrases
        if phrase.lower() not in _text(rel)
    ]
    assert not missing, missing
