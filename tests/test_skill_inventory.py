"""Codegen-freshness gate for docs/skill-inventory.md — same pattern as
tools/bundle_gen's gate: regenerate and diff against the committed
file, so a skill/bundle change without regeneration fails the build."""

from pathlib import Path

import pytest

from tools import skill_inventory

REPO = Path(__file__).resolve().parents[1]


def test_real_repo_generation_is_noop():
    assert skill_inventory.drift_errors(REPO) == []


def test_first_sentence_trims_dense_description():
    description = 'Use to do X. Trigger on "a", "b", "c". Not a greenfield skill.'
    assert skill_inventory._first_sentence(description) == "Use to do X."


def test_related_extracts_backticked_names_across_lines():
    body = (
        "## Boundary & Related Skills\n\n"
        "**Owns:** something.\n\n"
        "**Related:** `foo`, `bar`,\n`baz` (aside).\n\n"
        "## Next Section\n"
    )
    assert skill_inventory._related(body) == ["foo", "bar", "baz"]


def test_tolerant_frontmatter_survives_unquoted_colon():
    text = '---\nname: x\ndescription: A: b, C: d\n---\nbody\n'
    fm = skill_inventory._frontmatter(text)
    assert fm["name"] == "x"
    assert "description" in fm


def test_facet_gaps_names_missing_and_unknown_values():
    facets = {"purpose": {"writing": "x"}, "stage": {"any": "y"}}
    bundles = [{"skills": ["a", "ext"], "agents": ["ag"]}]
    skills = {"a": {"facets": {"purpose": "writing"}}}
    agents = {"ag": {"facets": {"purpose": "writing", "stage": "nope"}}}
    assert skill_inventory.facet_gaps(bundles, skills, agents, facets) == [
        "a: missing metadata.stage",
        "ag: metadata.stage 'nope' is not in facets.yaml",
    ]


def test_use_cases_render_groups_by_area_in_facet_order():
    facets = {"area": {"coding": "c", "personal": "p", "legal": "l"}}
    ucs = [
        {"id": "UC-W2", "title": "B", "area": "coding", "status": "partial", "file": "UC-W2-b.md",
         "primary_actor": "dev", "served_by": {"skills": ["x"]}, "change": "add-x",
         "confidence": "high", "question": "Which repo?"},
        {"id": "UC-W1", "title": "A", "area": "personal", "status": "missing", "file": "UC-W1-a.md",
         "primary_actor": "owner", "served_by": {}, "confidence": "high / low", "question": ""},
    ]
    text = skill_inventory.render_use_cases(ucs, facets)
    assert text.index("## coding") < text.index("## personal")
    assert "## legal" not in text  # an area with no use case gets no table
    assert "| [UC-W2](../use-cases/UC-W2-b.md) B | dev | `partial` | `x` | `add-x` | high |" in text
    assert "| [UC-W1](../use-cases/UC-W1-a.md) A | owner | `missing` | — | — | high / low |" in text
    assert "| [UC-W2](../use-cases/UC-W2-b.md) | high | Which repo? |" in text
    assert "| `coding` | 0 | 1 | 0 |" in text


_DEP = {"name": "stream-coding", "kind": "skill", "summary": "doc-first method", "used_by": "clarity-gate",
        "claude_install": "plugin"}
_COMPAT = "docs/environment/external-dependencies.md"


def test_plugins_table_has_the_claude_columns_only():
    table = skill_inventory.render_dependencies([_DEP], "plugins")
    assert table.splitlines()[0] == "| Dependency | Used by | Claude install |"
    assert "| **stream-coding** (doc-first method) | clarity-gate | plugin |" in table


def test_dependency_register_edit_without_regeneration_is_drift(tmp_path, monkeypatch):
    import yaml
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    (tmp_path / skill_inventory.OUTPUT).parent.mkdir(parents=True)
    (tmp_path / skill_inventory.OUTPUT).write_text("", encoding="utf-8")
    (tmp_path / _COMPAT).parent.mkdir(parents=True)
    (tmp_path / _COMPAT).write_text(
        "intro\n<!-- GENERATED:dependencies:plugins -->\nold table\n<!-- /GENERATED -->\noutro\n",
        encoding="utf-8")
    (tmp_path / "dependencies.yaml").write_text(yaml.safe_dump([_DEP]), encoding="utf-8")
    assert skill_inventory.drift_errors(tmp_path) == [
        f"{_COMPAT} is stale — regenerate with `make skill-inventory`"]


def test_unreleased_section_lists_wip_skills_and_agents():
    text = skill_inventory.render_unreleased({"draft-skill": {"summary": "Drafts things."}}, ["draft-agent"])
    assert text.startswith("## Unreleased (WIP)")
    assert "| `draft-skill` | skill | Drafts things. |" in text and "| `draft-agent` | agent |" in text
    assert skill_inventory.render_unreleased({}, []) == ""


def test_confidence_and_first_question_are_read_from_open_points():
    body = ("## Open Points\n\n**Confidence:** high for year to day; low for the life plan.\n\n"
            "- What shape does the life plan take?\n- Another?\n")
    assert skill_inventory._open_points(body) == ("high / low", "What shape does the life plan take?")
    assert skill_inventory._open_points("no section") == ("—", "")


_EXT = {"name": "x", "kind": "skill", "bundle": "meaningfy-core", "skills": ["technical-documentation"],
        "claude_install": "`claude cmd`"}


def test_tc4_external_skills_claude_table_renders_bundle_skills_install():
    entries = [_EXT, {**_EXT, "bundle": "meaningfy-devops", "skills": ["a", "b"], "claude_install": "`c2`"},
               {**_EXT, "name": "plain", "bundle": None}]
    entries[2].pop("bundle")
    assert skill_inventory.render_dependencies(entries, "external-skills-claude") == (
        "| Bundle | Skills | Install |\n|---|---|---|\n"
        "| meaningfy-core | technical-documentation | `claude cmd` |\n"
        "| meaningfy-devops | a, b | `c2` |\n")


def test_tc5_external_skills_claude_table_is_header_only_without_bundles():
    plain = {k: v for k, v in _EXT.items() if k != "bundle"}
    assert skill_inventory.render_dependencies([plain], "external-skills-claude") == (
        "| Bundle | Skills | Install |\n|---|---|---|\n")


_INSTALL = "`DO_NOT_TRACK=1 npx skills@1.8.1 add o/r#" + "a" * 40 + " --skill {} --agent claude-code --global --yes`"


def test_oes_tc12_external_skills_install_table_has_one_row_per_skill():
    entries = [{**_EXT, "name": "w/dev", "bundle": "meaningfy-devops", "skills": ["a", "b"],
                "claude_install": _INSTALL.format("a b")},
               {**_EXT, "name": "plain", "claude_install": _INSTALL.format("z")}]
    entries[1].pop("bundle")
    assert skill_inventory.render_dependencies(entries, "external-skills-install") == (
        "| Bundle | Skill | Install |\n|---|---|---|\n"
        f"| meaningfy-devops | a | {_INSTALL.format('a')} |\n"
        f"| meaningfy-devops | b | {_INSTALL.format('b')} |\n")


def test_oes_tc18_install_field_without_skill_raises_naming_the_entry():
    entry = {**_EXT, "name": "w/dev", "claude_install": "`npx skills add o/r --agent claude-code`"}
    with pytest.raises(ValueError, match="w/dev"):
        skill_inventory.render_dependencies([entry], "external-skills-install")
