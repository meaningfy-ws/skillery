"""change_budget (lean-shaping-planning D-1, D-2, INV-1): the whole-change byte budget by appetite."""
from __future__ import annotations

import json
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


def _change(repo: Path, cid: str, appetite: str | None = "SMALL", *, proposal: bool = True,
            design: int | str = 0, tasks: int | str = 0, pad: int = 0) -> Path:
    folder = repo / "openspec" / "changes" / cid
    folder.mkdir(parents=True)
    if proposal:
        body = "# P\n\n## Appetite\n\n" + (f"{appetite}.\n" if appetite else "") + "x" * pad
        (folder / "proposal.md").write_text(body, encoding="utf-8")
    for name, content in (("design.md", design), ("tasks.md", tasks)):
        if content:
            (folder / name).write_text("y" * content if isinstance(content, int) else content, encoding="utf-8")
    return folder


def _size(folder: Path) -> int:
    return sum((folder / n).stat().st_size for n in ("proposal.md", "design.md", "tasks.md") if (folder / n).exists())


def test_within_budget_passes(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", "SMALL", design=1000, tasks=1000)
    assert plan_shape.change_budget(repo).findings == []


def test_over_budget_fails_with_message(tmp_path):
    repo = _repo(tmp_path)
    folder = _change(repo, "a", "TINY", design=7000)
    (finding,) = plan_shape.change_budget(repo).findings
    assert finding.message == f"a: {_size(folder)} bytes in proposal+design+tasks, over the TINY budget of 6144"
    assert finding.file == "openspec/changes/a" and finding.fix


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
    assert "a: no budget, the appetite is not found in proposal.md under ## Appetite" in finding.message


def test_archive_folder_is_skipped(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "archive", "TINY", design=99999)
    assert plan_shape.change_budget(repo).findings == []


def test_bytes_not_characters(tmp_path):
    repo = _repo(tmp_path)
    folder = _change(repo, "a", "TINY", design="é" * 3100)  # 3100 characters, 6200 bytes
    assert _size(folder) > 6144 and 3100 + folder.joinpath("proposal.md").stat().st_size < 6144
    assert len(plan_shape.change_budget(repo).findings) == 1


@pytest.mark.parametrize("delta", [-2, -1, 0, 1, 2])
@pytest.mark.parametrize("appetite", list(BUDGETS))
def test_budget_property(tmp_path, appetite, delta):
    repo = _repo(tmp_path)
    folder = _change(repo, "a", appetite)
    base = _size(folder)
    (folder / "design.md").write_text("y" * (BUDGETS[appetite] + delta - base), encoding="utf-8")
    assert _size(folder) == BUDGETS[appetite] + delta
    assert bool(plan_shape.change_budget(repo).findings) == (delta > 0)


def test_listed_id_is_skipped(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", "TINY", design=9000)
    _change(repo, "b", "TINY", design=9000)
    (repo / plan_shape.LEAN_MIGRATION_PENDING).write_text("# held\na\n", encoding="utf-8")
    findings = plan_shape.change_budget(repo).findings
    assert [f.message.split(":")[0] for f in findings] == ["b"]


def test_listed_id_without_folder_is_ignored(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "b", "TINY", design=9000)
    (repo / plan_shape.LEAN_MIGRATION_PENDING).write_text("ghost\n", encoding="utf-8")
    assert len(plan_shape.change_budget(repo).findings) == 1


def test_no_changes_folder_passes(tmp_path):
    assert plan_shape.change_budget(tmp_path).findings == []
