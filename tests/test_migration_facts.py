"""INV-2: a migration keeps every id, task, checkbox state and no-go of its base (design.md D-9)."""

from tools.migration_facts import check, render

PROPOSAL = "## Decisions\n\n- **DEC-1** one\n\n## No-gos\n\n- No change to the gate.\n- No new agent\n  and no new skill.\n"
DESIGN = "### D-1 Budget\ntext\n\n| INV-2 | keeps | a | b | c |\n\n**RISK-1** accepted.\n"
TASKS = "- [x] 1.1 first\n- [ ] 1.2 second\n"
BASE = {"proposal.md": PROPOSAL, "design.md": DESIGN, "tasks.md": TASKS}


def test_nothing_lost_is_clean():
    assert check(BASE, dict(BASE)) == []


def test_lost_id_is_reported():
    new = {**BASE, "design.md": "### D-1 Budget\n"}
    assert "lost id INV-2" in check(BASE, new)


def test_bold_run_and_anchored_definitions_are_ids():
    base = {**BASE, "design.md": "**D-1 Title.** text\n- <a id=\"d-2\"></a>**D-2 Title.** text\n"}
    new = {**BASE, "design.md": "**D-1 Title.** text\n"}
    assert check(base, new) == ["lost id D-2"]


def test_id_only_mentioned_is_lost():
    new = {**BASE, "design.md": "### D-1 Budget\nsee INV-2 and RISK-1\n"}
    assert {"lost id INV-2", "lost id RISK-1"} <= set(check(BASE, new))


def test_logged_id_is_kept():
    new = {**BASE, "design.md": "### D-1 Budget\n",
           "evidence/decisions-log.md": "2026-12-16 · INV-2 · moved · why\n2026-12-16 · RISK-1 · moved · why\n"}
    assert check(BASE, new) == []


def test_changed_checkbox_is_reported():
    new = {**BASE, "tasks.md": "- [ ] 1.1 first\n- [ ] 1.2 second\n"}
    assert check(BASE, new) == ["task 1.1 checkbox changed: checked -> open"]


def test_lost_task_is_reported():
    assert check(BASE, {**BASE, "tasks.md": "- [x] 1.1 first\n"}) == ["lost task 1.2"]


def test_lost_no_go_is_reported():
    new = {**BASE, "proposal.md": PROPOSAL.replace("- No change to the gate.\n", "")}
    assert check(BASE, new) == ["lost no-go: No change to the gate."]


def test_wrapped_no_go_is_kept_when_rewrapped():
    new = {**BASE, "proposal.md": PROPOSAL.replace("No new agent\n  and", "No new agent and")}
    assert check(BASE, new) == []


def test_parked_change_checks_proposal_only():
    parked = "**Parked:** 2026-12-16. Resumes when X.\n" + PROPOSAL
    assert check(BASE, {"proposal.md": parked}) == []
    assert check(BASE, {"proposal.md": parked.replace("**DEC-1**", "DEC-1")}) == ["lost id DEC-1"]


def test_render_lists_losses_and_names_parked_commit():
    assert "- [ ] lost id D-1" in render("c", "main", ["lost id D-1"], False)
    assert "dropped PLAN is at commit abc1234" in render("c", "main", [], True, "abc1234")
