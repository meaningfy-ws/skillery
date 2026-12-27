"""shape_kind (shape-kinds D-5, INV-1, INV-2): every active proposal names a kind from the plan-shapes table."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tools.repo_lint.checks import plan_shape

REPO = Path(__file__).resolve().parent.parent
TABLE = "| Kind | Going in | Done when | Runs it |\n|---|---|---|---|\n"
ROWS = ("architecture", "modelling", "development", "general")
TEMPLATE = REPO / "skills/project-setup/assets/openspec-schema/meaningfy/templates/proposal.md"


def _repo(tmp_path: Path, kinds=ROWS) -> Path:
    table = tmp_path / plan_shape.KINDS_FILE
    table.parent.mkdir(parents=True)
    rows = "".join(f"| `{k}` | a | b | c |\n" for k in kinds)
    table.write_text(
        f"# Shapes\n\n## Kinds\n\n{TABLE}{rows}\n## Next\n\n| x | y |\n|---|---|\n| `other` | z |\n",
        encoding="utf-8",
    )
    (tmp_path / "openspec" / "changes").mkdir(parents=True)
    return tmp_path


def _change(repo: Path, cid: str, kind_section: str | None) -> None:
    folder = repo / "openspec" / "changes" / cid
    folder.mkdir(parents=True)
    body = "# P\n\n## Appetite\n\nSMALL.\n\n"
    if kind_section is not None:
        body += f"## Kind\n{kind_section}\n"
    (folder / "proposal.md").write_text(body + "## Solution outline\n\nx\n", encoding="utf-8")


def _msgs(repo: Path) -> list[str]:
    return [f.message for f in plan_shape.shape_kind(repo).findings]


@pytest.mark.parametrize(
    "section",
    [
        "\nmodelling",
        "\n`modelling`: a model change",
        "\n**Architecture.** text",
        "\ngeneral.",
        "\nDevelopment, then more",
        "\n<!-- one kind,\nspanning lines -->\n\n`general`",
        "  \n\ngeneral",
    ],
)
def test_each_known_kind_passes(tmp_path, section):
    repo = _repo(tmp_path)
    _change(repo, "c1", section)
    assert _msgs(repo) == []


def test_missing_kind_fails(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "c1", None)
    findings = plan_shape.shape_kind(repo).findings
    assert [f.message for f in findings] == ["c1: no `## Kind` section"]
    assert findings[0].file == "openspec/changes/c1/proposal.md"
    assert findings[0].line is None


def test_empty_kind_fails(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "c1", "\n<!-- One kind, as the first word. -->\n")
    findings = plan_shape.shape_kind(repo).findings
    assert [f.message for f in findings] == ["c1: `## Kind` is empty"]
    assert findings[0].line == 7


def test_unknown_kind_fails(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "c1", "\nresearch.")
    assert _msgs(repo) == [
        "c1: unknown kind 'research'; known: architecture, modelling, development, general"
    ]


def test_each_change_reported(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "a", "\nresearch")
    _change(repo, "b", None)
    _change(repo, "c", "\ngeneral")
    assert len(_msgs(repo)) == 2


def test_archive_and_proposal_less_folders_skipped(tmp_path):
    repo = _repo(tmp_path)
    old = repo / "openspec" / "changes" / "archive" / "2026-01-01-old"
    old.mkdir(parents=True)
    (old / "proposal.md").write_text("# P\n", encoding="utf-8")
    _change(repo, "c1", "\ngeneral")
    (repo / "openspec" / "changes" / "c2").mkdir()
    assert _msgs(repo) == []


def test_kinds_come_from_table(tmp_path):
    repo = _repo(tmp_path, kinds=("model", "general"))
    _change(repo, "c1", "\nmodel")
    assert _msgs(repo) == []
    _change(repo, "c2", "\nresearch")
    assert _msgs(repo) == ["c2: unknown kind 'research'; known: model, general"]


def test_removed_kind_fails(tmp_path):
    repo = _repo(tmp_path, kinds=("architecture", "modelling", "development"))
    _change(repo, "c1", "\ngeneral")
    assert "unknown kind 'general'" in _msgs(repo)[0]


def test_header_and_rule_rows_are_not_kinds(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "c1", "\nkind")
    _change(repo, "c2", "\n---")
    assert len(_msgs(repo)) == 2


def test_missing_table_gives_one_finding(tmp_path):
    repo = _repo(tmp_path, kinds=())
    _change(repo, "c1", "\ngeneral")
    findings = plan_shape.shape_kind(repo).findings
    assert [f.file for f in findings] == [plan_shape.KINDS_FILE]


def test_no_changes_folder_passes(tmp_path):
    assert plan_shape.shape_kind(tmp_path).findings == []


def test_templates_list_no_kind():
    """INV-1: the proposal template's Kind section names no kind of its own."""
    kinds = plan_shape._kinds(REPO)
    text = TEMPLATE.read_text(encoding="utf-8")
    section = re.search(r"^## Kind[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M).group(1)
    assert kinds
    assert not [k for k in kinds if re.search(rf"\b{k}\b", section, re.I)]


def test_kind_rows_cite_their_skill():
    """The architecture and modelling rows cite the paragraph of the skill that states the proof."""
    rows = {
        r.split("|")[1].strip(" `"): r
        for r in (REPO / plan_shape.KINDS_FILE).read_text(encoding="utf-8").splitlines()
        if r.startswith("| `")
    }
    for kind, skill, heading in (
        ("architecture", "architecture", "The architecture shape"),
        ("modelling", "conceptual-modelling", "The modelling shape"),
    ):
        assert f"`{skill}`, *{heading}*" in rows[kind]
        assert f"**{heading}.**" in (REPO / "skills" / skill / "SKILL.md").read_text(
            encoding="utf-8"
        )


def test_real_changes_all_name_a_kind():
    assert plan_shape.shape_kind(REPO).findings == []
