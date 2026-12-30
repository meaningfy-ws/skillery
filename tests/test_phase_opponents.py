"""Data invariants of phase-opponents (openspec/changes/phase-opponents, design.md D-7, INV-1 to INV-4).

INV-2 and INV-3 run over the eight default workflow files from the start, on `{role}` opponents only
(`{human}` passes). INV-1 and INV-4 run over FILLED, the workflows a stage-2 task has filled
(the test_reader_criteria_text.py pattern): each task adds its workflow name. Each check takes parsed
data and returns violations naming file, phase and role or line, so a planted case can call it.
"""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

FILLED = (
    "release",
    "documentation",
    "devops",
    "architecting",
    "modelling",
)  # workflow names (the file's `name`) filled

WORKFLOWS = sorted(ROOT.glob("skills/*/assets/workflows/*.workflow.json"))
ROLES = json.loads(
    (ROOT / "skills/guardrails/assets/role-inventory.json").read_text(encoding="utf-8")
)["roles"]
WRITE_TOOLS = {"Edit", "Write", "NotebookEdit"}
READER = "cold-reader"
READ_PHASE = "cold-read"


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _phases(data):
    return data.get("phases", [])


def check_no_placeholder(label, data):
    return [
        f"{label}: phase {p['id']!r} opponent is still a placeholder {p['opponent']}"
        for p in _phases(data)
        if "none_yet" in (p.get("opponent") or {})
    ]


def check_not_proponent(label, data):
    out = []
    for p in _phases(data):
        role = (p.get("opponent") or {}).get("role")
        if role is not None and role == p.get("proponent"):
            out.append(f"{label}: phase {p['id']!r} opponent role {role!r} is its own proponent")
    return out


def check_read_only(label, data, roles):
    out = []
    for p in _phases(data):
        role = (p.get("opponent") or {}).get("role")
        if role is None:
            continue
        allow = (roles.get(role) or {}).get("tools", {}).get("allow")
        if not allow:
            out.append(f"{label}: phase {p['id']!r} opponent role {role!r} has no tools.allow")
        elif WRITE_TOOLS & set(allow):
            out.append(
                f"{label}: phase {p['id']!r} opponent role {role!r} can write: {sorted(WRITE_TOOLS & set(allow))}"
            )
    return out


def check_read_placed(label, data, skill_text):
    reading = {
        p["id"]
        for p in _phases(data)
        if (p.get("opponent") or {}).get("role") == READER and p["id"] != READ_PHASE
    }
    if not reading:
        return []
    lines = [ln for ln in skill_text.splitlines() if "`adversarial-reader`" in ln]
    if len(lines) != 1:
        return [
            f"{label}: phases {sorted(reading)} name {READER}; SKILL.md has {len(lines)} adversarial-reader lines, expected 1"
        ]
    found = re.findall(r"at the exit of `([^`]+)`", lines[0])
    if not any(ph in reading for ph in found):
        return [
            f"{label}: line {lines[0][:80]!r} sits at {found}, not at a phase naming {READER} ({sorted(reading)})"
        ]
    return []


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_opponent_is_not_proponent(path):
    hits = check_not_proponent(path.name, _load(path))
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_opponent_is_read_only(path):
    hits = check_read_only(path.name, _load(path), ROLES)
    assert not hits, "\n".join(hits)


def _filled():
    return [p for p in WORKFLOWS if _load(p)["name"] in FILLED]


def test_eight_workflows():
    assert len(WORKFLOWS) == 8


@pytest.mark.parametrize("path", _filled(), ids=lambda p: p.name)
def test_no_placeholder(path):
    hits = check_no_placeholder(path.name, _load(path))
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize("path", _filled(), ids=lambda p: p.name)
def test_read_is_placed(path):
    skill = path.parent.parent.parent / "SKILL.md"
    hits = check_read_placed(path.name, _load(path), skill.read_text(encoding="utf-8"))
    assert not hits, "\n".join(hits)


# Planted cases: each check must return violations on a planted defect, and none on a sound one.


def _wf(*phases):
    return {"name": "planted", "phases": [dict(p) for p in phases]}


def test_planted_proponent_opposes_itself(tmp_path):
    f = tmp_path / "w.workflow.json"
    f.write_text(json.dumps(_wf({"id": "bump", "proponent": "lead", "opponent": {"role": "lead"}})))
    hits = check_not_proponent(f.name, _load(f))
    assert hits
    assert "bump" in hits[0]
    assert "lead" in hits[0]


def test_planted_opponent_that_can_write(tmp_path):
    f = tmp_path / "w.workflow.json"
    f.write_text(
        json.dumps(_wf({"id": "bump", "proponent": "lead", "opponent": {"role": "builder"}}))
    )
    hits = check_read_only(f.name, _load(f), ROLES)
    assert hits
    assert "builder" in hits[0]
    assert "bump" in hits[0]


def test_planted_opponent_without_tools(tmp_path):
    roles = {"reviewer-merged": {"model": "sonnet"}}
    f = tmp_path / "w.workflow.json"
    f.write_text(
        json.dumps(
            _wf({"id": "bump", "proponent": "lead", "opponent": {"role": "reviewer-merged"}})
        )
    )
    hits = check_read_only(f.name, _load(f), roles)
    assert hits
    assert "reviewer-merged" in hits[0]


def test_planted_human_opponent_passes(tmp_path):
    data = _wf({"id": "bump", "proponent": "lead", "opponent": {"human": "developer"}})
    assert check_not_proponent("w", data) == []
    assert check_read_only("w", data, ROLES) == []


def test_planted_placeholder():
    hits = check_no_placeholder(
        "w", _wf({"id": "bump", "opponent": {"none_yet": "phase-opponents"}})
    )
    assert hits
    assert "bump" in hits[0]
    assert check_no_placeholder("w", _wf({"id": "bump", "opponent": {"role": READER}})) == []


_READ_DATA = _wf(
    {"id": "write", "proponent": "lead", "opponent": {"role": READER}},
    {"id": "verify", "opponent": {"human": "developer"}},
)
_LINE = "The adversarial read (`adversarial-reader`, as x) runs once, at the exit of `write`, on y."


def test_planted_read_no_line():
    hits = check_read_placed("w", _READ_DATA, "nothing here\n")
    assert hits
    assert "0" in hits[0]


def test_planted_read_two_lines():
    hits = check_read_placed("w", _READ_DATA, f"{_LINE}\n{_LINE}\n")
    assert hits
    assert "2" in hits[0]


def test_planted_read_line_at_wrong_phase():
    hits = check_read_placed("w", _READ_DATA, _LINE.replace("`write`", "`verify`") + "\n")
    assert hits
    assert "verify" in hits[0]


def test_planted_read_sound_and_not_required():
    assert check_read_placed("w", _READ_DATA, f"intro\n{_LINE}\n") == []
    assert check_read_placed("w", _wf({"id": "cold-read", "opponent": {"role": READER}}), "") == []
