"""change_budget (lean-shaping-planning D-1, D-2, INV-1): the whole-change byte budget by appetite."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pytest

from tools.repo_lint.checks import plan_shape

BUDGETS = {"TINY": 6144, "SMALL": 14336, "MEDIUM": 22528, "LARGE": 32768, "VERY LARGE": 45056}


def _repo(tmp_path: Path) -> Path:
    asset = tmp_path / plan_shape.CHANGE_BUDGETS_FILE
    asset.parent.mkdir(parents=True)
    asset.write_text(json.dumps(BUDGETS), encoding="utf-8")
    (tmp_path / "openspec" / "changes").mkdir(parents=True)
    return tmp_path


@dataclass(frozen=True)
class _Files:
    proposal: bool = True
    design: int | str = 0
    tasks: int | str = 0
    pad: int = 0


def _change(repo: Path, cid: str, appetite: str | None = "SMALL", **files) -> Path:
    given = _Files(**files)
    folder = repo / "openspec" / "changes" / cid
    folder.mkdir(parents=True)
    if given.proposal:
        body = "# P\n\n## Appetite\n\n" + (f"{appetite}.\n" if appetite else "") + "x" * given.pad
        (folder / "proposal.md").write_text(body, encoding="utf-8")
    for name, content in (("design.md", given.design), ("tasks.md", given.tasks)):
        if content:
            (folder / name).write_text(
                "y" * content if isinstance(content, int) else content, encoding="utf-8"
            )
    return folder


def _size(folder: Path) -> int:
    return sum(
        (folder / n).stat().st_size
        for n in ("proposal.md", "design.md", "tasks.md")
        if (folder / n).exists()
    )


def test_within_budget_passes(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", "SMALL", design=1000, tasks=1000)
    assert plan_shape.change_budget(repo).findings == []


def test_over_budget_is_a_note_and_no_failure(tmp_path):
    """Rule P-0018: the budget is a strong recommendation, so lint prints it and does not fail."""
    repo = _repo(tmp_path)
    folder = _change(repo, "a", "TINY", design=8000)
    assert plan_shape.change_budget(repo).findings == []
    (finding,) = plan_shape.change_budget_note(repo).findings
    assert finding.message == (
        f"a: {_size(folder)} bytes in proposal+design+tasks, over the TINY budget of 6144 "
        "(a strong recommendation)"
    )
    assert finding.file == "openspec/changes/a"
    assert finding.fix == "stay within it, or say why in evidence/decisions-log.md"


def test_the_note_has_no_tolerance(tmp_path):
    repo = _repo(tmp_path)
    folder = _change(repo, "a", "TINY", design=6200)
    assert 6144 < _size(folder) <= 7372
    assert len(plan_shape.change_budget_note(repo).findings) == 1


def test_the_note_is_an_advisory_row_of_the_registry():
    import yaml

    root = Path(__file__).resolve().parents[1]
    rows = {
        r["id"]: r
        for r in yaml.safe_load((root / "tools/repo_lint/registry.yaml").read_text())["checks"]
    }
    assert rows["change_budget_note"]["level"] == "advisory"
    assert rows["change_budget"]["level"] == "blocking"


def test_the_note_is_silent_where_the_blocking_check_speaks(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", "HUGE", design=100)
    _change(repo, "b", None, design=100)
    _change(repo, "c", "SMALL", proposal=False, design=100)
    assert len(plan_shape.change_budget(repo).findings) == 3
    assert plan_shape.change_budget_note(repo).findings == []


def test_huge_proposal_only_passes(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", "HUGE", pad=60000)
    assert plan_shape.change_budget(repo).findings == []


@pytest.mark.parametrize("kw", [{"design": 10}, {"tasks": 10}])
def test_huge_with_plan_fails(tmp_path, kw):
    repo = _repo(tmp_path)
    _change(repo, "a", "HUGE", **kw)
    (finding,) = plan_shape.change_budget(repo).findings
    assert finding.message == "a: HUGE has no PLAN; split it"


def test_no_proposal_reports_like_design_budget(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", proposal=False, design=10)
    (finding,) = plan_shape.change_budget(repo).findings
    assert finding.message == "a: no budget, no appetite paragraph under ## Appetite in proposal.md"


def test_no_appetite_read_reports_like_design_budget(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", "BIG", design=10)
    (finding,) = plan_shape.change_budget(repo).findings
    assert (
        "a: no budget, the appetite is not found in proposal.md under ## Appetite"
        in finding.message
    )


def test_archive_folder_is_skipped(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "archive", "TINY", design=99999)
    assert plan_shape.change_budget(repo).findings == []


def test_bytes_not_characters(tmp_path):
    repo = _repo(tmp_path)
    folder = _change(repo, "a", "TINY", design="é" * 3700)  # 3700 characters, 7400 bytes
    assert _size(folder) > 6144
    assert 3700 + folder.joinpath("proposal.md").stat().st_size < 6144
    assert len(plan_shape.change_budget_note(repo).findings) == 1


@pytest.mark.parametrize("delta", [-2, -1, 0, 1, 2])
@pytest.mark.parametrize("appetite", list(BUDGETS))
def test_budget_property(tmp_path, appetite, delta):
    repo = _repo(tmp_path)
    folder = _change(repo, "a", appetite)
    base = _size(folder)
    limit = BUDGETS[appetite]
    (folder / "design.md").write_text("y" * (limit + delta - base), encoding="utf-8")
    assert _size(folder) == limit + delta
    assert bool(plan_shape.change_budget_note(repo).findings) == (delta > 0)
    assert plan_shape.change_budget(repo).findings == []


def test_no_exempt_lists():
    """INV-1: no list or old asset exempts a change from the shape checks."""
    root = Path(__file__).resolve().parents[1]
    gone = [
        "openspec/changes/.design-budget-exempt",
        "openspec/changes/.lean-migration-pending",
        "skills/clarity-gate/assets/design-budgets.json",
    ]
    assert [p for p in gone if (root / p).exists()] == []


def test_a_listed_id_is_no_longer_skipped(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", "TINY", design=9000)
    (repo / "openspec" / "changes" / ".lean-migration-pending").write_text("a\n", encoding="utf-8")
    assert len(plan_shape.change_budget_note(repo).findings) == 1


def test_no_changes_folder_passes(tmp_path):
    assert plan_shape.change_budget(tmp_path).findings == []


# plan_lint (D-3, DEC-5, DEC-8, INV-3)


def _plan(repo: Path, cid: str = "a", **files: str) -> Path:
    folder = repo / "openspec" / "changes" / cid
    (folder / "evidence").mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        target = folder / name.replace("__", "/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    return folder


def _lint(repo: Path) -> list[tuple[str, int | None, str]]:
    return [
        (f.file.rsplit("/", 1)[1], f.line, f.message.split(":")[0])
        for f in plan_shape.plan_lint(repo).findings
    ]


def test_clean_change_passes(tmp_path):
    _plan(
        tmp_path,
        **{
            "proposal.md": "**DEC-1** x\n",
            "design.md": "### D-1 A\n",
            "tasks.md": "- 1.1 · D-1 · DEC-1\n",
        },
    )
    assert _lint(tmp_path) == []


def test_no_changes_folder_lints_clean(tmp_path):
    assert plan_shape.plan_lint(tmp_path).findings == []


@pytest.mark.parametrize(
    "name, text, rule",
    [
        ("design.md", "# D\n\nSTATUS: delivered\n", "Banner"),
        ("tasks.md", "<!-- STATUS: done -->\n", "Banner"),
        ("proposal.md", "> **STATUS** x\n", "Banner"),
        ("design.md", "DEC-1 (Superseded By DEC-2)\n", "Superseded"),
        ("tasks.md", "Amended after review\n", "Amendment"),
        ("design.md", "As delivered, it changed\n", "Amendment"),
        ("design.md", "## Delivery decisions\n\n- D-9 x\n", "Log in design"),
    ],
)
def test_markers_fail(tmp_path, name, text, rule):
    _plan(tmp_path, **{name: text})
    assert any(f[0] == name and f[2] == rule for f in _lint(tmp_path))


def test_delivery_heading_only_fails_in_design(tmp_path):
    _plan(tmp_path, **{"tasks.md": "## Delivery decisions\n"})
    assert _lint(tmp_path) == []


def test_marker_in_code_span_or_fence_passes(tmp_path):
    _plan(
        tmp_path,
        **{
            "design.md": "`STATUS` and `Amended`, `superseded by`\n\n```\nSTATUS\nAs delivered\n```\n\n"
            "~~~\nsuperseded by\n~~~\n"
        },
    )
    assert _lint(tmp_path) == []


def test_code_span_across_a_line_break_is_blanked(tmp_path):
    _plan(tmp_path, **{"tasks.md": "a ``line one\nDEC-9 Amended`` b\n\nAmended\n"})
    assert _lint(tmp_path) == [("tasks.md", 4, "Amendment")]


def test_unclosed_backtick_does_not_swallow_the_next_paragraph(tmp_path):
    _plan(tmp_path, **{"tasks.md": "it`s\n\nAmended `x`\n"})
    assert _lint(tmp_path) == [("tasks.md", 3, "Amendment")]


def test_marker_in_html_comment_is_read(tmp_path):
    _plan(tmp_path, **{"design.md": "<!-- Amended later -->\n"})
    assert _lint(tmp_path) == [("design.md", 1, "Amendment")]


def test_line_numbers_survive_blanking(tmp_path):
    _plan(tmp_path, **{"design.md": "a\n```\nx\ny\n```\nb `code` c\n\nAmended\n"})
    assert _lint(tmp_path) == [("design.md", 8, "Amendment")]


def test_message_names_file_line_and_rule(tmp_path):
    _plan(tmp_path, **{"design.md": "ok\nAmended\n"})
    (finding,) = plan_shape.plan_lint(tmp_path).findings
    assert finding.file == "openspec/changes/a/design.md"
    assert finding.line == 2
    assert finding.message.startswith("Amendment:")
    assert finding.fix


def test_unresolved_id_fails_and_defined_ids_pass(tmp_path):
    _plan(
        tmp_path,
        **{
            "proposal.md": "**DEC-1** x\nsee DEC-2\n",
            "design.md": "### D-1 A\n**D-2** b\nD-3\n",
            "tasks.md": "x · D-1 · D-2 · DEC-1\n",
        },
    )
    assert _lint(tmp_path) == [
        ("proposal.md", 2, "Unresolved id"),
        ("design.md", 3, "Unresolved id"),
    ]


def test_a_bold_run_starting_with_the_id_defines_it(tmp_path):
    _plan(
        tmp_path,
        **{
            "design.md": '**D-1 Title.** text\n- <a id="d-2"></a>**D-2 Title.** text\n',
            "tasks.md": "x · D-1 · D-2\n",
        },
    )
    assert _lint(tmp_path) == []


def test_id_in_code_span_is_not_read(tmp_path):
    _plan(tmp_path, **{"tasks.md": "the `D-99` form\n"})
    assert _lint(tmp_path) == []


def test_a_log_line_defines_its_id(tmp_path):
    _plan(
        tmp_path,
        **{
            "tasks.md": "x · DEC-5\n",
            "evidence__decisions-log.md": "# Log\n\n## Shaping and planning\n\n2026-12-16 · DEC-5 · what · why\n",
        },
    )
    assert _lint(tmp_path) == []


def test_an_id_only_mentioned_in_a_log_line_is_not_defined(tmp_path):
    _plan(
        tmp_path,
        **{
            "tasks.md": "x · DEC-5\n",
            "evidence__decisions-log.md": "2026-12-16 · DEC-6 · cites DEC-5 · why\n",
        },
    )
    assert _lint(tmp_path) == [("tasks.md", 1, "Unresolved id")]


def test_task_citing_unknown_decision_fails(tmp_path):
    _plan(
        tmp_path,
        **{
            "design.md": "### D-1 A\n",
            "tasks.md": "- [ ] 1.1 Add the whole-change budget check · D-99\n",
        },
    )
    assert _lint(tmp_path) == [("tasks.md", 1, "Unresolved id")]


@pytest.mark.parametrize(
    "text",
    [
        "`stage-sessions` DEC-10, D-36\n",
        "stage-sessions design D-3\n",
        "`orca-binding` DEC-15 and D-2 to D-4\n",
    ],
)
def test_foreign_ids_are_skipped(tmp_path, text):
    _plan(tmp_path, "stage-sessions")
    _plan(tmp_path, "orca-binding")
    _plan(tmp_path, **{"tasks.md": text})
    assert _lint(tmp_path) == []


def test_archived_name_without_date_is_foreign(tmp_path):
    (tmp_path / "openspec" / "changes" / "archive" / "2026-06-18-release-lifecycle").mkdir(
        parents=True
    )
    _plan(tmp_path, **{"tasks.md": "`release-lifecycle` D-7\n"})
    assert _lint(tmp_path) == []


def test_id_after_an_unknown_name_is_not_foreign(tmp_path):
    _plan(tmp_path, **{"tasks.md": "`no-such-change` D-7\n"})
    assert _lint(tmp_path) == [("tasks.md", 1, "Unresolved id")]


def test_chain_needs_a_foreign_head(tmp_path):
    _plan(tmp_path, "other")
    _plan(tmp_path, **{"tasks.md": "D-1, D-2 and `other` D-3\n"})
    assert _lint(tmp_path) == [("tasks.md", 1, "Unresolved id")] * 2


# issue #613: findings of the stage 1 review


def test_the_name_lookback_does_not_cross_a_line_break(tmp_path):
    _plan(tmp_path, "other")
    _plan(tmp_path, **{"tasks.md": "see `other`\nD-7\n"})
    assert _lint(tmp_path) == [("tasks.md", 2, "Unresolved id")]


def test_the_changes_own_name_is_not_foreign(tmp_path):
    _plan(tmp_path, "a", **{"tasks.md": "`a` D-7\n"})
    assert _lint(tmp_path) == [("tasks.md", 1, "Unresolved id")]


@pytest.mark.parametrize(
    "text",
    ["DEC-1 superseded\nby DEC-2\n", "As\ndelivered it moved\n", "Seen: SUPERSEDED  \n by x\n"],
)
def test_a_marker_wrapped_over_a_line_break_is_read(tmp_path, text):
    _plan(tmp_path, **{"design.md": text})
    assert any(rule in ("Superseded", "Amendment") for _f, _n, rule in _lint(tmp_path))


def test_a_fence_closes_only_on_its_own_marker(tmp_path):
    text = "````\nAmended\n```\nAmended\n````\nAmended\n"
    _plan(tmp_path, **{"design.md": text})
    assert _lint(tmp_path) == [("design.md", 6, "Amendment")]


def test_a_closing_fence_has_no_info_string(tmp_path):
    _plan(tmp_path, **{"design.md": "```\nAmended\n```python\nAmended\n```\nAmended\n"})
    assert _lint(tmp_path) == [("design.md", 6, "Amendment")]


def test_a_folder_with_no_plan_file_has_no_budget_check(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "shaping", None, pad=99999)
    _change(repo, "none", proposal=False)
    assert plan_shape.change_budget(repo).findings == []


def test_a_listed_change_is_linted_like_any_other(tmp_path):
    _plan(tmp_path, "a", **{"design.md": "Amended\n"})
    (tmp_path / "openspec" / "changes" / ".lean-migration-pending").write_text(
        "a\n", encoding="utf-8"
    )
    assert [f.file for f in plan_shape.plan_lint(tmp_path).findings] == [
        "openspec/changes/a/design.md"
    ]


def test_archive_folder_is_not_linted(tmp_path):
    _plan(tmp_path, "archive", **{"design.md": "Amended\n"})
    assert plan_shape.plan_lint(tmp_path).findings == []
