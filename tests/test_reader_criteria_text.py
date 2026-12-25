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
    "2.3": {
        "skills/proposal-writing/SKILL.md": ("the owner confirms them before drafting",),
        "agents/proposal-writer.md": (
            "the criteria the owner confirmed",
            "when none were confirmed",
            "no confirmed criteria",
        ),
        "tests/features/agents/proposal-writer.feature": (
            "the criteria the owner confirmed",
            "when none were confirmed",
            "no confirmed criteria",
        ),
    },
    "2.4": {
        "skills/contract-practice/SKILL.md": ("which you propose and the owner confirms",),
        "tests/features/agents/lawyer.feature": ("drafts after the owner confirms them",),
    },
    "2.5": {
        "skills/executive-communication/SKILL.md": (
            "confirms them before you draft",
            "run gets neither",
        ),
        "agents/sales-agent.md": (
            "wait for the owner's confirmation",
            "waits for the owner's confirmation",
            "asks for no confirmation",
            "no criteria confirmation",
        ),
        "tests/features/agents/sales-agent.feature": (
            "wait for the owner's confirmation",
            "waits for the owner's confirmation",
            "asks for no confirmation",
            "no criteria confirmation",
        ),
    },
    "2.6": {
        "skills/meaningfy-voice/references/channels/linkedin.md": (
            "propose the criteria; the owner confirms",
        ),
    },
}


# file -> phrases it must keep: the caller may pass criteria, drafted on as given (D-15)
REQUIRED = {
    "agents/proposal-writer.md": ("criteria the caller passed", "as given"),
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


@pytest.mark.parametrize("name", sorted(REQUIRED))
def test_caller_passed_criteria_kept(name):
    text = _normal((ROOT / name).read_text(encoding="utf-8"))
    missing = [phrase for phrase in REQUIRED[name] if phrase not in text]
    assert not missing, f"{name} no longer lets the caller pass criteria (D-15): {missing}"
