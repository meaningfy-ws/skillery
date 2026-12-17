"""The portfolio facts adapters read the replayed fixture (epic-portfolio-review D-2, D-4, D-7, D-11)."""
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "skills/epic-portfolio-review/scripts"))
sys.path.insert(0, str(Path(__file__).parent))

from test_portfolio_facts import replay_into  # noqa: E402

from portfolio.adapters.spine import SpineAdapter  # noqa: E402


@pytest.fixture(scope="module")
def repo(tmp_path_factory):
    folder = tmp_path_factory.mktemp("fixture")
    assert replay_into(folder).returncode == 0
    return folder / "repo"


def tree_digest(root):
    """One digest of every file under root, `.git` included."""
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        digest.update(str(path.relative_to(root)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


# --- SpineAdapter ---

def test_changes_and_folders_without_proposal(repo):
    spine = SpineAdapter(repo)
    changes = spine.changes()
    assert changes == sorted(changes)
    assert {"evidence-scope", "orca-binding", "control-clean"} <= set(changes)
    assert "archive" not in changes and "stage-sessions" not in changes
    assert spine.folders_without_proposal() == ["stage-sessions"]


def test_ticks_count_numbered_sections_only(repo, tmp_path):
    ticks = SpineAdapter(repo).ticks("evidence-scope")
    assert ticks["1.5"] is True and ticks["2.1"] is False
    folder = tmp_path / "openspec/changes/c"
    folder.mkdir(parents=True)
    (folder / "proposal.md").write_text("# c\n")
    (folder / "tasks.md").write_text("## 1. S\n\n- [x] 1.1 a\n- [ ] 1.2 b\n\n## Open todos\n\n- [x] OQ-1 c\n")
    assert SpineAdapter(tmp_path).ticks("c") == {"1.1": True, "1.2": False}
    (folder / "tasks.md").unlink()
    assert SpineAdapter(tmp_path).ticks("c") == {}


def test_last_run_line_has_its_file_and_line(repo, tmp_path):
    spine = SpineAdapter(repo)
    line = spine.last_run_line("evidence-scope")
    assert line.path == "openspec/changes/evidence-scope/evidence/clarity-gate.md"
    assert line.number == 13 and line.text.startswith("run 3, 2026-12-12, 9.1/10, pass")
    assert spine.last_run_line("nonexistent") is None


def test_header_is_the_lines_before_the_first_section(repo):
    lines = SpineAdapter(repo).header("control-clean")
    assert lines and lines[0].where == "openspec/changes/control-clean/proposal.md:1"
    assert all(not line.text.startswith("## ") for line in lines)
    assert any("PLAN gated" in line.text for line in lines)


def test_handover_next_and_recommendation_lines(repo):
    spine = SpineAdapter(repo)
    assert [line.text for line in spine.handover_next("control-clean") if line.text] == ["Task 1.1"]
    found = spine.recommendation_lines("orca-binding")
    assert found and all("by recommendation" in line.text.lower() for line in found)


def test_scope_text_reads_the_four_files(repo):
    paths = {line.path for line in SpineAdapter(repo).scope_text("evidence-scope")}
    assert paths == {f"openspec/changes/evidence-scope/{n}.md" for n in ("proposal", "design", "tasks", "handover")}


def test_archive_and_name_lists(repo):
    spine = SpineAdapter(repo)
    assert ("ui-testing-skill", "2026-11-22") in spine.archived()
    assert "epic-planning" in spine.skill_names() and "epic-planner" in spine.agent_names()
    assert "navigator" in spine.mod_names()


def test_spine_reads_change_no_byte(repo):
    before = tree_digest(repo)
    spine = SpineAdapter(repo)
    for change in spine.changes():
        spine.header(change), spine.ticks(change), spine.last_run_line(change)
        spine.recommendation_lines(change), spine.scope_text(change), spine.handover_next(change)
    spine.folders_without_proposal(), spine.archived(), spine.skill_names(), spine.agent_names(), spine.mod_names()
    assert tree_digest(repo) == before
