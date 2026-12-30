"""Text invariant of economy-rules stage 2 (openspec/changes/economy-rules, design.md D-13, INV-3).

No profile home, agent or feature asks the owner to confirm the criteria before drafting, or skips
the adversarial reader in an unattended run. One phrase list per stage-2 task; each task clears its
own list.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# task -> {file: forbidden phrases}; matched case-insensitively with whitespace collapsed
FORBIDDEN = {
    "2.1": {
        "skills/guardrails/references/adversarial-reader.md": (
            "the owner confirms the criteria before drafting",
            "a scheduled run does neither step",
            "confirmed by the owner on date",
        ),
    },
    "2.2": {
        "tests/features/agents/adversarial-reader.feature": ("the confirmed criteria",),
    },
    "2.5": {
        "skills/executive-communication/SKILL.md": (
            "confirms them before you draft",
            "run gets neither",
        ),
    },
    "2.6": {
        "skills/meaningfy-voice/references/channels/linkedin.md": (
            "propose the criteria; the owner confirms",
        ),
    },
}


def _normal(text):
    return re.sub(r"\s+", " ", text).lower()


@pytest.mark.parametrize("task", sorted(FORBIDDEN))
def test_task_phrases_cleared(task):
    hits = []
    for name, phrases in FORBIDDEN[task].items():
        text = _normal((ROOT / name).read_text(encoding="utf-8"))
        hits += [f"{name}: {phrase!r}" for phrase in phrases if phrase in text]
    assert not hits, (
        f"task {task}: a text still waits for criteria confirmation (INV-3):\n" + "\n".join(hits)
    )
