"""INV-2: the script, the helper and the CLI agree on every hand-over note (D-1, D-12).

One property (`check_handover` of `skills/epic-delivery/scripts/check-handover.py`) over every
lifecycle state of a note: created from the template, edited, re-committed as last, removed, the
last stage's `Accept` note. The CLI must print what the function returns. Scenario: "The hand-over
check names what is wrong" (`tests/features/stage-automation.feature`). Fixtures are built in
tmp_path; the real template is checked once for its five-heading shape.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "skills/epic-delivery/assets/templates/handover.md"
SCRIPT = REPO / "skills/epic-delivery/scripts/check-handover.py"

_spec = importlib.util.spec_from_file_location("check_handover_script", SCRIPT)
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

HEADINGS = script.HEADINGS
headings = script.headings
check_handover = script.check_handover

CHANGE_ID = "demo-change"
TASKS = "# Tasks\n\n- [ ] 1.1 first\n- [x] 1.2 second\n- [ ] 2.1 third\n"
DESIGN = "# Design\n\n- **D-1 one.** a\n- **D-2 two.** b\n"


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
    (d / "tasks.md").write_text(TASKS, encoding="utf-8")
    (d / "design.md").write_text(DESIGN, encoding="utf-8")
    return d


def write(change: Path, text: str) -> None:
    (change / "handover.md").write_text(
        text, encoding="utf-8"
    )  # as git checks it out, whatever the locale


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
    assert len(problems) == 1
    assert str(change / "handover.md") in problems[0]


@pytest.mark.parametrize(
    ("mutate", "fragment"),
    [
        (lambda t: t.replace("## Open\nnone\n\n", ""), "headings"),
        (lambda t: t.replace("## Open", "## Extra\nx\n\n## Open"), "headings"),
        (lambda t: t.replace("## Done", "## Zzz", 1), "headings"),
        (lambda t: t.replace("task 1.2", "task 9.9"), "Next names no existing task"),
        (lambda t: t.replace("task 1.2", "the next task"), "Next names no existing task"),
        (lambda t: t.replace(f"openspec/changes/{CHANGE_ID}", "somewhere"), "Prompt"),
        (
            lambda t: t.replace("D-1, D-2", "D-1, D-7"),
            "D-7 is in neither design.md nor evidence/decisions-log.md",
        ),
    ],
)
def test_broken_note_is_named(change, mutate, fragment):
    write(change, mutate(good_note()))
    problems = check_handover(change)
    assert problems
    assert any(fragment in p for p in problems)


LOG = "# Decisions log\n\n## Delivery decisions\n\n- 2026-12-17 · D-9 · took the recommendation · Undo: revert\n"


def test_delivery_decision_in_the_log_holds(change):
    """#679: a delivery D-n lives in evidence/decisions-log.md, not in design.md."""
    (change / "evidence").mkdir()
    (change / "evidence/decisions-log.md").write_text(LOG, encoding="utf-8")
    write(change, good_note(decided="D-1, D-9"))
    assert check_handover(change) == []
    write(change, good_note(decided="D-1, D-8"))
    assert check_handover(change) == ["D-8 is in neither design.md nor evidence/decisions-log.md"]


def test_plan_decision_written_as_the_template_heading_holds(change):
    """#1089: the design template writes `### D-n <title>`; D-1 is not D-10 and prose defines nothing."""
    design = "# Design\n\n### D-1 One\n\n### D-2: two\n\n### D-10 Ten\n\nSee ### D-3 there.\n"
    (change / "design.md").write_text(design, encoding="utf-8")
    write(change, good_note(decided="D-1, D-2, D-10"))
    assert check_handover(change) == []
    (change / "design.md").write_text(design.replace("### D-1 One", ""), encoding="utf-8")
    write(change, good_note(decided="D-2, D-3"))
    assert check_handover(change) == [
        f"{d} is in neither design.md nor evidence/decisions-log.md" for d in ("D-1", "D-3")
    ]


def test_headings_order_matters(change):
    t = good_note()
    swapped = (
        t.replace("## Open", "## TMP").replace("## Next", "## Open").replace("## TMP", "## Next")
    )
    write(change, swapped)
    assert any("headings" in p for p in check_handover(change))


def test_real_template_has_the_five_headings():
    assert headings(TEMPLATE.read_text()) == HEADINGS


def accept_note() -> str:
    return good_note().replace(
        "Stage 2, task 1.2. Read first: design.md D-1.", "Accept, docs and archive in this session."
    )


def test_last_stage_accept_note_holds(change):
    """Scenario: the last stage's note names the acceptance, no task."""
    write(change, accept_note())
    assert check_handover(change) == []


def test_accept_must_open_the_next_section(change):
    write(change, good_note().replace("Stage 2, task 1.2.", "Then Accept, docs."))
    assert any("Next names no existing task" in p for p in check_handover(change))


DELIVERED = "# Tasks\n\n## 1. One\n\n- [x] 1.1 first\n\n## 2. Two\n\n- [x] 2.1 second\n\n## Roadmap\n\n- [ ] 1.1 → 2.1\n"


@pytest.mark.parametrize(
    "next_text", ["The archive follows.", "The close: write the report.", "Docs stage decided."]
)
def test_a_delivered_change_needs_no_task_in_next(change, next_text):
    """#750: once every build box is ticked, Next names a step after the build, not a task."""
    (change / "tasks.md").write_text(DELIVERED, encoding="utf-8")
    write(change, good_note().replace("Stage 2, task 1.2. Read first: design.md D-1.", next_text))
    assert check_handover(change) == []


@pytest.mark.parametrize(
    "tasks", [TASKS, DELIVERED.replace("- [x] 2.1", "  - [ ] 2.1"), "# Tasks\n\nno stages\n"]
)
def test_an_undelivered_change_still_needs_a_task_in_next(change, tasks):
    (change / "tasks.md").write_text(tasks, encoding="utf-8")
    write(change, good_note().replace("Stage 2, task 1.2.", "The archive follows."))
    assert any("Next names no existing task" in p for p in check_handover(change))


def run_cli(*args) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True
    )


@pytest.mark.parametrize(
    "text",
    [
        good_note(),
        accept_note(),
        good_note().replace("task 1.2", "task 9.9"),
        good_note().replace("D-1, D-2", "D-1, D-7"),
        good_note().replace("## Open\nnone\n\n", ""),
        None,  # removed note
    ],
)
def test_cli_agrees_with_function(change, text):
    """INV-2: one problem per line on stdout, exit 0 when clean and 1 otherwise."""
    if text is not None:
        write(change, text)
    result = run_cli(change)
    problems = check_handover(change)
    assert result.stdout.splitlines() == problems
    assert result.returncode == (1 if problems else 0)


def test_cli_usage_error_exits_2(tmp_path):
    assert run_cli().returncode == 2
    assert run_cli(tmp_path / "missing").returncode == 2


def test_cli_exits_2_without_tasks_md(change):
    write(change, good_note())
    (change / "tasks.md").unlink()
    assert run_cli(change).returncode == 2


# --- Open lists blockers only (DEC-18): the stage's own merge and tasks.md todos are not blockers ----


def with_open(open_text: str) -> str:
    return good_note().replace("## Open\nnone\n", f"## Open\n{open_text}\n")


@pytest.mark.parametrize(
    "line",
    [
        "- Stage 1 is not merged: open its PR before stage 2 starts.",
        "Open its PR before stage 2.",
        "Owner items stay in `tasks.md` *Open todos* (OQ-1 to OQ-4).",
    ],
)
def test_open_refuses_lines_that_are_not_blockers(change, line):
    write(change, with_open(line))
    problems = check_handover(change)
    assert len(problems) == 1
    assert problems[0].startswith("Open holds a line that is not a blocker")


@pytest.mark.parametrize(
    "open_text",
    [
        "none",
        "- Waits on PR #12, not merged: owner decides.",
        "- Which of the two schemas should stage 2 keep? Owner decides.",
    ],
)
def test_open_accepts_none_and_a_real_owner_question(change, open_text):
    write(change, with_open(open_text))
    assert check_handover(change) == []


# --- Held until: the next stage waits for another change, this stage merges (#971) ----


def with_hold(hold: str) -> str:
    return good_note().replace("## Next\n", f"## Held until\n{hold}\n\n## Next\n")


@pytest.mark.parametrize(
    "hold", ["- other-change archived (DEC-4)", "`other-change` archived", "none"]
)
def test_a_note_may_hold_the_next_stage(change, hold):
    write(change, with_hold(hold))
    assert check_handover(change) == []


@pytest.mark.parametrize(
    "hold",
    [
        "- Waits for other-change to be archived.",
        "- the owner's answer",
        "- other-change archived, third archived",
        "- other-change archived and third archived",
    ],
)
def test_a_hold_that_names_no_change_to_archive_is_refused(change, hold):
    write(change, with_hold(hold))
    problems = check_handover(change)
    assert len(problems) == 1
    assert problems[0].startswith("Held until holds a line that is not")


def test_the_hold_stands_right_after_open(change):
    write(change, good_note() + "\n## Held until\n- other-change archived\n")
    assert any("headings" in p for p in check_handover(change))
