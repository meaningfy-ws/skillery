"""INV-3: every hand-over note the template and the lead produce is resumable.

One property (`check_handover`) over every lifecycle state of a note: created from the template,
edited, re-committed as last, removed. Fixtures are built in tmp_path; the real template is checked
once for its five-heading shape.
"""

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "skills/epic-delivery/assets/templates/handover.md"

HEADINGS = ["Done", "Decided since the PLAN", "Open", "Next", "Prompt"]
CHANGE_ID = "demo-change"
TASKS = "# Tasks\n\n- [ ] 1.1 first\n- [x] 1.2 second\n- [ ] 2.1 third\n"
DESIGN = "# Design\n\n- **D-1 one.** a\n- **D-2 two.** b\n"


def headings(text: str) -> list[str]:
    return re.findall(r"^## (.+?)\s*$", text, flags=re.M)


def section(text: str, name: str) -> str:
    m = re.search(rf"^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    return m.group(1) if m else ""


def check_handover(change_dir: Path) -> list[str]:
    """Return the problems of the change's hand-over note; empty means INV-3 holds."""
    note = change_dir / "handover.md"
    if not note.is_file():
        return [f"missing hand-over note: {note}"]
    text = note.read_text()
    problems = []
    if headings(text) != HEADINGS:
        problems.append(f"headings {headings(text)} are not {HEADINGS}")
    task_ids = set(re.findall(r"^- \[[ x]\] (\d+\.\d+)\b", (change_dir / "tasks.md").read_text(), re.M))
    named = re.findall(r"\btask (\d+\.\d+)\b", section(text, "Next"))
    if not named or not set(named) <= task_ids:
        problems.append(f"Next names no existing task: {named}")
    if f"openspec/changes/{change_dir.name}" not in section(text, "Prompt"):
        problems.append("Prompt does not name the change folder")
    design = (change_dir / "design.md").read_text()
    for d in sorted(set(re.findall(r"\bD-\d+\b", text))):
        if f"**{d} " not in design:
            problems.append(f"{d} is not in design.md")
    return problems


def good_note(next_task="1.2", decided="D-1, D-2") -> str:
    return (
        f"# Hand-over: {CHANGE_ID}, after stage 1\n\n"
        "## Done\nStage 1, PR #5.\n\n"
        f"## Decided since the PLAN\n{decided} (design.md).\n\n"
        "## Open\nnone\n\n"
        f"## Next\nStage 2, task {next_task}. Read first: design.md D-1.\n\n"
        f"## Prompt\nStart on sonnet. Deliver stage 2 of openspec/changes/{CHANGE_ID} from handover.md.\n"
    )


@pytest.fixture
def change(tmp_path) -> Path:
    d = tmp_path / "openspec/changes" / CHANGE_ID
    d.mkdir(parents=True)
    (d / "tasks.md").write_text(TASKS)
    (d / "design.md").write_text(DESIGN)
    return d


def write(change: Path, text: str) -> None:
    (change / "handover.md").write_text(text)


@pytest.mark.parametrize("next_task", ["1.1", "1.2", "2.1"])
@pytest.mark.parametrize("decided", ["none", "D-1", "D-1, D-2"])
def test_created_note_holds(change, next_task, decided):
    write(change, good_note(next_task, decided))
    assert check_handover(change) == []


def test_edited_then_recommitted_as_last_holds(change):
    write(change, good_note("1.1"))
    assert check_handover(change) == []
    write(change, good_note("1.1").replace("Stage 1, PR #5.", "Stage 1, PR #5, edited."))
    assert check_handover(change) == []
    write(change, good_note("2.1", "D-2"))  # replaced by the next stage's note
    assert check_handover(change) == []


def test_removed_note_refuses_and_names_it(change):
    write(change, good_note())
    (change / "handover.md").unlink()
    problems = check_handover(change)
    assert len(problems) == 1 and str(change / "handover.md") in problems[0]


@pytest.mark.parametrize(
    ("mutate", "fragment"),
    [
        (lambda t: t.replace("## Open\nnone\n\n", ""), "headings"),
        (lambda t: t.replace("## Open", "## Extra\nx\n\n## Open"), "headings"),
        (lambda t: t.replace("## Done", "## Zzz", 1), "headings"),
        (lambda t: t.replace("task 1.2", "task 9.9"), "Next names no existing task"),
        (lambda t: t.replace("task 1.2", "the next task"), "Next names no existing task"),
        (lambda t: t.replace(f"openspec/changes/{CHANGE_ID}", "somewhere"), "Prompt"),
        (lambda t: t.replace("D-1, D-2", "D-1, D-7"), "D-7 is not in design.md"),
    ],
)
def test_broken_note_is_named(change, mutate, fragment):
    write(change, mutate(good_note()))
    problems = check_handover(change)
    assert problems and any(fragment in p for p in problems)


def test_headings_order_matters(change):
    t = good_note()
    swapped = t.replace("## Open", "## TMP").replace("## Next", "## Open").replace("## TMP", "## Next")
    write(change, swapped)
    assert any("headings" in p for p in check_handover(change))


def test_real_template_has_the_five_headings():
    assert headings(TEMPLATE.read_text()) == HEADINGS
