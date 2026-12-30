"""Codegen-freshness gate for the catalogue map and the other generated views — same pattern as
tools/bundle_gen's gate: regenerate and diff against the committed
file, so a skill/bundle change without regeneration fails the build."""

from pathlib import Path

import pytest
import yaml

from tools import skill_inventory

REPO = Path(__file__).resolve().parents[1]


def test_real_repo_generation_is_noop():
    assert skill_inventory.drift_errors(REPO) == []


def test_nav_lists_every_page_once_with_sections_in_a_fixed_order(tmp_path):
    docs = (
        "index",
        "use-cases/index",
        "later",
        "bundles/glossary",
        "new-area/page",
        "development/index",
        "environment/setup",
        "practice/index",
        "practice/ai-sales/services/x",
        "bundles/index",
        "bundles/b/index",
        "bundles/b/guide",
        "use-cases/more",
    )
    architecture = (
        "index",
        "artefacts",
        "catalogue-map",
        "decisions/adr-0002-b",
        "decisions/adr-0001-a",
    )
    for root, pages in (
        (skill_inventory.PAGES_DIR, docs),
        (skill_inventory.ARCHITECTURE_PAGES_DIR, architecture),
    ):
        for page in pages:
            path = tmp_path / root / f"{page}.adoc"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("= T\n", encoding="utf-8")
    entries = [
        line for line in skill_inventory.render_nav(tmp_path).splitlines() if line.startswith("*")
    ]
    assert entries == [
        "* xref:index.adoc[]",
        "* xref:bundles/index.adoc[]",
        "** xref:bundles/glossary.adoc[]",
        "** xref:bundles/b/index.adoc[]",
        "*** xref:bundles/b/guide.adoc[]",
        "* xref:practice/index.adoc[]",
        "** AI sales",
        "*** Services",
        "**** xref:practice/ai-sales/services/x.adoc[]",
        "* Environment",
        "** xref:environment/setup.adoc[]",
        "* xref:development/index.adoc[]",
        "* New area",
        "** xref:new-area/page.adoc[]",
        "* xref:later.adoc[]",
        "* xref:architecture:index.adoc[]",
        "** xref:architecture:artefacts.adoc[]",
        "** xref:architecture:catalogue-map.adoc[]",
        "** Decisions",
        "*** xref:architecture:decisions/adr-0001-a.adoc[]",
        "*** xref:architecture:decisions/adr-0002-b.adoc[]",
        "* xref:use-cases/index.adoc[]",
        "** xref:use-cases/more.adoc[]",
    ]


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
    text = "---\nname: x\ndescription: A: b, C: d\n---\nbody\n"
    fm = skill_inventory._frontmatter(text)
    assert fm["name"] == "x"
    assert "description" in fm


def test_table_renders_asciidoc_with_one_line_per_cell():
    assert skill_inventory._table(["A", "B"], [["1", ""], ["3", "4"]]) == [
        "|===",
        "| A | B",
        "",
        "| 1",
        "|",
        "",
        "| 3",
        "| 4",
        "|===",
        "",
    ]


def test_mermaid_is_a_literal_block():
    assert (
        skill_inventory._mermaid(["flowchart LR", "  a --> b"])
        == "[mermaid]\n....\nflowchart LR\n  a --> b\n...."
    )


@pytest.mark.parametrize(
    "markdown,asciidoc",
    [
        ("plain `name` here", "plain `name` here"),
        ("`mcp__serena__*`", "`+mcp__serena__*+`"),
        ("set `DO_NOT_TRACK=1`, then", "set `+DO_NOT_TRACK=1+`, then"),
        ("**bold** and *italic*", "*bold* and _italic_"),
        ("a | b", "a \\| b"),
        ("[w](https://example.org)", "https://example.org[w]"),
        ("[s](../environment/setup.md#y)", "xref:environment/setup.adoc#y[s]"),
        ("[b](../bundles/x/README.md)", "xref:bundles/x/index.adoc[b]"),
        ("[here](#a-part)", "<<a-part,here>>"),
        (
            "[f](../../../../facets.yaml)",
            f"link:{skill_inventory.GITHUB}/blob/develop/docs/facets.yaml[f]",
        ),
    ],
)
def test_inline_markdown_becomes_asciidoc(markdown, asciidoc):
    assert skill_inventory._adoc(markdown) == asciidoc


def test_splice_picks_the_marker_of_the_file_type():
    adoc = skill_inventory._splice_bundle_page(
        "p.adoc", "a\n// GENERATED:bundle:k\n\nold\n\n// /GENERATED\nz\n", {"k": "new\n"}
    )
    assert adoc == "a\n// GENERATED:bundle:k\n\nnew\n\n// /GENERATED\nz\n"
    markdown = skill_inventory._splice_bundle_page(
        "p.md", "<!-- GENERATED:bundle:k -->\nold\n<!-- /GENERATED -->\n", {"k": "new\n"}
    )
    assert markdown == "<!-- GENERATED:bundle:k -->\nnew\n<!-- /GENERATED -->\n"


def test_dependency_blocks_of_an_asciidoc_page_are_asciidoc_tables():
    text = "// GENERATED:dependencies:plugins\n\nold\n\n// /GENERATED\n"
    assert skill_inventory.splice_dependencies(text, [_DEP]) == (
        "// GENERATED:dependencies:plugins\n\n|===\n| Dependency | Used by | Claude install\n\n"
        "| *stream-coding* (doc-first method)\n| clarity-gate\n| plugin\n|===\n\n// /GENERATED\n"
    )


def test_facet_gaps_names_missing_and_unknown_values():
    facets = {"purpose": {"writing": "x"}, "stage": {"any": "y"}}
    bundles = [{"skills": ["a", "ext"], "agents": ["ag"]}]
    skills = {"a": {"facets": {"purpose": "writing"}}}
    agents = {"ag": {"facets": {"purpose": "writing", "stage": "nope"}}}
    assert skill_inventory.facet_gaps(bundles, skills, agents, facets) == [
        "a: missing metadata.stage",
        "ag: metadata.stage 'nope' is not in facets.yaml",
    ]


def _plant_use_case(root, folder, ident, extra=""):
    home = root / "architecture/use-cases" / folder
    home.mkdir(parents=True)
    (home / "catalogue.yaml").write_text(
        "area: coding\nstatus: partial\nchange: add-x\nserved_by:\n  skills:\n  - x\n",
        encoding="utf-8",
    )
    (home / "spec.md").write_text(
        f"# {ident} The {folder}\n\n## Purpose\n\n**Trigger:** a moment\ncomes due\n\n**Open Points:**\n\n"
        f"**Confidence:** medium.{extra}\n\n## Requirements\n\n### Requirement: {ident} The {folder}\n"
        "The catalogue SHALL ensure that a plan, e.g. a weekly one, exists.\n"
        "**Level:** White · **Primary actor:** the owner, away · **Scope:** the catalogue\n\n"
        "#### Scenario: x\n- **WHEN** y\n",
        encoding="utf-8",
    )


def test_use_cases_are_read_from_catalogue_yaml_and_the_body_in_number_order(tmp_path):
    _plant_use_case(tmp_path, "later", "UC-W10")
    _plant_use_case(tmp_path, "sooner", "UC-W2", "\n\n- What shape\n  has it?")
    first, second = skill_inventory.collect_use_cases(tmp_path)
    assert first == {
        "id": "UC-W2",
        "title": "The sooner",
        "file": "sooner/spec.md",
        "primary_actor": "the owner, away",
        "trigger": "a moment comes due",
        "success_guarantee": "a plan, e.g. a weekly one, exists",
        "area": "coding",
        "status": "partial",
        "change": "add-x",
        "served_by": {"skills": ["x"]},
        "confidence": "medium",
        "question": "What shape has it?",
    }
    assert second["id"] == "UC-W10"
    assert second["question"] == ""  # the requirements' bullets are not Open Points


def test_a_use_case_without_a_field_fails_naming_it(tmp_path):
    _plant_use_case(tmp_path, "broken", "UC-W1")
    spec = tmp_path / "architecture/use-cases/broken/spec.md"
    spec.write_text(
        spec.read_text(encoding="utf-8").replace("**Trigger:**", "Trigger:"), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="broken/spec.md: cannot read trigger"):
        skill_inventory.collect_use_cases(tmp_path)


def test_use_cases_render_groups_by_area_in_facet_order():
    facets = {"area": {"coding": "c", "personal": "p", "legal": "l"}}
    ucs = [
        {
            "id": "UC-W2",
            "title": "B",
            "area": "coding",
            "status": "partial",
            "file": "UC-W2-b.md",
            "primary_actor": "dev",
            "served_by": {"skills": ["x"]},
            "change": "add-x",
            "confidence": "high",
            "question": "Which repo?",
        },
        {
            "id": "UC-W1",
            "title": "A",
            "area": "personal",
            "status": "missing",
            "file": "UC-W1-a.md",
            "primary_actor": "owner",
            "served_by": {},
            "confidence": "high / low",
            "question": "",
        },
    ]
    text = skill_inventory.render_gap_map(ucs, facets)
    assert text.index("== coding") < text.index("== personal")
    assert "== legal" not in text  # an area with no use case gets no table
    home = f"link:{skill_inventory.GITHUB}/blob/develop/architecture/use-cases"
    assert f"| {home}/UC-W2-b.md[UC-W2] B\n| dev\n| `partial`\n| `x`\n| `add-x`\n| high\n" in text
    assert f"| {home}/UC-W1-a.md[UC-W1] A\n| owner\n| `missing`\n| —\n| —\n| high / low\n" in text
    assert f"| {home}/UC-W2-b.md[UC-W2]\n| high\n| Which repo?\n" in text
    assert "| `coding`\n| 0\n| 1\n| 0\n" in text


_DEP = {
    "name": "stream-coding",
    "kind": "skill",
    "summary": "doc-first method",
    "used_by": "clarity-gate",
    "claude_install": "plugin",
}
_COMPAT = "docs/modules/ROOT/pages/development/external-dependencies.adoc"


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
        "intro\n// GENERATED:dependencies:plugins\n\nold table\n\n// /GENERATED\noutro\n",
        encoding="utf-8",
    )
    (tmp_path / "dependencies.yaml").write_text(yaml.safe_dump([_DEP]), encoding="utf-8")
    assert skill_inventory.drift_errors(tmp_path) == [
        f"{_COMPAT} is stale — regenerate with `make skill-inventory`"
    ]


_INV = {
    "models": {"opus": "claude-opus-9", "sonnet": "claude-sonnet-9"},
    "runs": {"hard-call": "opus"},
    "roles": {
        "builder": {
            "model": "sonnet",
            "effort": "medium",
            "agents": ["implementer"],
            "played_by": [],
            "spawn": "named",
            "activity": "coding",
            "tools": {"allow": ["Read", "mcp__serena__*"]},
            "bypass": ["git-write", "test-run"],
        },
        "fixer": {
            "model": "sonnet",
            "agents": [],
            "played_by": ["implementer"],
            "spawn": "named",
            "bypass": [],
        },
        "general": {
            "model": None,
            "agents": ["general-purpose"],
            "played_by": [],
            "spawn": "model",
            "bypass": [],
        },
    },
    "activities": [
        {
            "activity": "Find references",
            "agents": ["implementer", "code-reviewer"],
            "use": "`mcp__serena__find_referencing_symbols`",
            "fallback": "`Grep` for the name",
        },
    ],
}


def _inventory_repo(root, activity_body="old", roles_page=None):
    import json

    (root / skill_inventory.OUTPUT).parent.mkdir(parents=True)
    (root / skill_inventory.OUTPUT).write_text("", encoding="utf-8")
    inv = root / skill_inventory.ROLE_INVENTORY
    inv.parent.mkdir(parents=True)
    inv.write_text(json.dumps(_INV), encoding="utf-8")
    act = root / skill_inventory.ACTIVITY_DOC
    act.parent.mkdir(parents=True)
    act.write_text(
        "intro\n<!-- GENERATED:inventory:activities -->\n"
        + activity_body
        + "<!-- /GENERATED -->\noutro\n",
        encoding="utf-8",
    )
    page = root / skill_inventory.ROLES_DOC
    page.parent.mkdir(parents=True)
    page.write_text(
        roles_page if roles_page is not None else skill_inventory.render_roles_page(_INV),
        encoding="utf-8",
    )
    return root


def test_activity_table_renders_the_inventory_rows():
    assert skill_inventory.render_activities(_INV["activities"]).splitlines() == [
        "| Activity | Agents | Claude Code | Fallback |",
        "|---|---|---|---|",
        "| Find references | implementer, code-reviewer | `mcp__serena__find_referencing_symbols` "
        "| `Grep` for the name |",
    ]


def test_role_table_renders_one_row_per_role_with_played_by_in_brackets():
    table = skill_inventory.render_roles(_INV["roles"])
    assert table.startswith(
        "|===\n| Role | Agents (played by) | Model | Effort | Spawn | Activity | Tools allowed "
        "| Bypass\n"
    )
    assert (
        "\n\n| `builder`\n| implementer\n| sonnet\n| medium\n| named\n| coding\n"
        "| Read, `+mcp__serena__*+`\n| git-write, test-run\n"
    ) in table
    assert "\n\n| `fixer`\n| (implementer)\n| sonnet\n|\n| named\n|\n|\n|\n" in table
    assert "\n\n| `general`\n| general-purpose\n| null\n|\n| model\n|\n|\n|\n" in table


def test_roles_page_says_it_is_rendered_and_holds_the_table():
    page = skill_inventory.render_roles_page(_INV)
    assert "make skill-inventory" in page
    assert "by hand" in page
    assert skill_inventory.render_roles(_INV["roles"]) in page
    assert "| Model | Pinned id\n\n| opus\n| claude-opus-9\n" in page
    assert "| Work | Model\n\n| `hard-call`\n| opus\n" in page


def test_both_tables_are_rendered_by_the_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    _inventory_repo(tmp_path)
    outs = dict(skill_inventory._outputs(tmp_path))
    assert (
        skill_inventory.render_activities(_INV["activities"]) in outs[skill_inventory.ACTIVITY_DOC]
    )
    assert outs[skill_inventory.ROLES_DOC] == skill_inventory.render_roles_page(_INV)


def test_a_hand_edit_of_the_activity_table_is_drift(tmp_path, monkeypatch):
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    _inventory_repo(tmp_path, activity_body=skill_inventory.render_activities(_INV["activities"]))
    assert skill_inventory.drift_errors(tmp_path) == []
    path = tmp_path / skill_inventory.ACTIVITY_DOC
    path.write_text(
        path.read_text(encoding="utf-8").replace("Find references", "Find usages"), encoding="utf-8"
    )
    assert skill_inventory.drift_errors(tmp_path) == [
        f"{skill_inventory.ACTIVITY_DOC} is stale — regenerate with `make skill-inventory`"
    ]


def test_a_hand_edit_of_the_role_table_is_drift(tmp_path, monkeypatch):
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    page = skill_inventory.render_roles_page(_INV).replace(
        "| sonnet\n| medium\n", "| opus\n| medium\n"
    )
    _inventory_repo(
        tmp_path,
        activity_body=skill_inventory.render_activities(_INV["activities"]),
        roles_page=page,
    )
    assert skill_inventory.drift_errors(tmp_path) == [
        f"{skill_inventory.ROLES_DOC} is stale — regenerate with `make skill-inventory`"
    ]


def test_unreleased_section_lists_wip_skills_and_agents():
    text = skill_inventory.render_unreleased(
        {"draft-skill": {"summary": "Drafts things."}}, ["draft-agent"]
    )
    assert text.startswith("== Unreleased (WIP)")
    assert "| `draft-skill`\n| skill\n| Drafts things.\n" in text
    assert "| `draft-agent`\n| agent\n|\n" in text
    assert skill_inventory.render_unreleased({}, []) == ""


def test_confidence_and_first_question_are_read_from_open_points():
    body = (
        "**Open Points:**\n\n**Confidence:** high for year to day; low for the life plan.\n\n"
        "- What shape does the life plan take?\n- Another?\n"
    )
    assert skill_inventory._open_points(body) == (
        "high / low",
        "What shape does the life plan take?",
    )
    assert skill_inventory._open_points("no section") == ("—", "")


_EXT = {
    "name": "x",
    "kind": "skill",
    "bundle": "meaningfy-core",
    "skills": ["technical-documentation"],
    "claude_install": "`claude cmd`",
}


def test_tc4_external_skills_claude_table_renders_bundle_skills_install():
    entries = [
        _EXT,
        {**_EXT, "bundle": "meaningfy-devops", "skills": ["a", "b"], "claude_install": "`c2`"},
        {**_EXT, "name": "plain", "bundle": None},
    ]
    entries[2].pop("bundle")
    assert skill_inventory.render_dependencies(entries, "external-skills-claude") == (
        "| Bundle | Skills | Install |\n|---|---|---|\n"
        "| meaningfy-core | technical-documentation | `claude cmd` |\n"
        "| meaningfy-devops | a, b | `c2` |\n"
    )


def test_tc5_external_skills_claude_table_is_header_only_without_bundles():
    plain = {k: v for k, v in _EXT.items() if k != "bundle"}
    assert skill_inventory.render_dependencies([plain], "external-skills-claude") == (
        "| Bundle | Skills | Install |\n|---|---|---|\n"
    )


_INSTALL = (
    "`DO_NOT_TRACK=1 npx skills@1.8.1 add o/r#"
    + "a" * 40
    + " --skill {} --agent claude-code --global --yes`"
)


def test_oes_tc12_external_skills_install_table_has_one_row_per_skill():
    entries = [
        {
            **_EXT,
            "name": "w/dev",
            "bundle": "meaningfy-devops",
            "skills": ["a", "b"],
            "claude_install": _INSTALL.format("a b"),
        },
        {**_EXT, "name": "plain", "claude_install": _INSTALL.format("z")},
    ]
    entries[1].pop("bundle")
    assert skill_inventory.render_dependencies(entries, "external-skills-install") == (
        "| Bundle | Skill | Install |\n|---|---|---|\n"
        f"| meaningfy-devops | a | {_INSTALL.format('a')} |\n"
        f"| meaningfy-devops | b | {_INSTALL.format('b')} |\n"
    )


def test_oes_tc18_install_field_without_skill_raises_naming_the_entry():
    entry = {**_EXT, "name": "w/dev", "claude_install": "`npx skills add o/r --agent claude-code`"}
    with pytest.raises(ValueError, match="w/dev"):
        skill_inventory.render_dependencies([entry], "external-skills-install")


# skill-types 1.1: the skill `type` facet, read from `skill_facets`, and the type work list.
_FACETS = (
    "skill_facets:\n  type:\n    methodology: m\n    practice: p\n    policy: o\n    template: t\n"
    "facets:\n  purpose:\n    content: c\n"
)


def _plant_skill(root, name, type_=None, workflow=False, templates=None):
    meta = "  purpose: content\n" + (f"  type: {type_}\n" if type_ else "")
    skill = root / "skills" / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: D {name}.\nmetadata:\n{meta}---\nbody\n", encoding="utf-8"
    )
    if workflow:
        (skill / "assets/workflows").mkdir(parents=True)
        (skill / "assets/workflows/w.workflow.json").write_text("{}", encoding="utf-8")
    if templates:
        (skill / templates).mkdir(parents=True)


def _plant_repo(root, monkeypatch, skills):
    (root / "facets.yaml").write_text(_FACETS, encoding="utf-8")
    for name, kwargs in skills:
        _plant_skill(root, name, **kwargs)
    bundle = {
        "name": "b",
        "description": "d",
        "skills": [n for n, _ in skills],
        "agents": [],
        "requires": [],
        "mods": [],
    }
    monkeypatch.setattr(skill_inventory, "_bundles", lambda repo: [bundle])
    return root


def test_type_work_list_names_mixed_skills_and_methodologies_without_workflow(
    tmp_path, monkeypatch
):
    repo = _plant_repo(
        tmp_path,
        monkeypatch,
        [
            ("mixed", {"type_": "practice", "templates": "assets/templates"}),
            ("pure-template", {"type_": "template", "templates": "templates"}),
            ("bare-method", {"type_": "methodology"}),
            ("flow-method", {"type_": "methodology", "workflow": True}),
        ],
    )
    text = skill_inventory.generate(repo)
    work = text.split("\n== Type work list", 1)[1].split("\n== ", 1)[0]
    assert "| `mixed`\n| `practice`\n| `assets/templates`\n" in work
    assert "pure-template" not in work
    assert "flow-method" not in work
    assert "| `bare-method`\n| b\n" in work


def test_untyped_skill_renders_dash_and_generation_succeeds(tmp_path, monkeypatch):
    repo = _plant_repo(tmp_path, monkeypatch, [("loose", {})])
    text = skill_inventory.generate(repo)
    link = f"link:{skill_inventory.GITHUB}/blob/develop/skills/loose/SKILL.md[`loose`]"
    assert f"| {link}\n| D loose.\n| `content`\n| `—`\n" in text


def test_unknown_skill_type_fails_generation(tmp_path, monkeypatch):
    repo = _plant_repo(tmp_path, monkeypatch, [("odd", {"type_": "nonsense"})])
    with pytest.raises(ValueError, match="odd: metadata.type 'nonsense'"):
        skill_inventory.generate(repo)


def test_type_table_lists_skills_by_type(tmp_path, monkeypatch):
    repo = _plant_repo(tmp_path, monkeypatch, [("a", {"type_": "policy"})])
    text = skill_inventory.generate(repo)
    assert "=== type" in text
    assert "| `policy`\n| o\n| `a`\n" in text
    assert "=== purpose" in text  # the `facets:` tables are unchanged


# Bundle pages: the generated blocks of pages/bundles/<bundle>/index.adoc and the chooser.
def _bundle_repo(root, pages=()):
    """core (two skills, two agents, a workflow), `mid`, `top` requiring it, and a mods-only bundle."""
    import json

    import yaml

    (root / "facets.yaml").write_text(_FACETS, encoding="utf-8")
    for name, extra in (
        ("write", ""),
        ("typed", "disable-model-invocation: true\n"),
        ("mid-skill", ""),
    ):
        skill = root / "skills" / name
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: Does {name}. Trigger words.\n{extra}metadata:\n  purpose: content\n"
            "---\nbody\n",
            encoding="utf-8",
        )
    flows = root / "skills/write/assets/workflows"
    flows.mkdir(parents=True)
    (flows / "w.workflow.json").write_text(
        json.dumps(
            {
                "title": "Writing",
                "owner": "write",
                "activate": {"agents": ["helper", "writer"]},
                "phases": [{"id": "draft"}, {"id": "verify"}],
            }
        ),
        encoding="utf-8",
    )
    (root / "mods/nav").mkdir(parents=True)
    (root / "mods/nav/hooks.json").write_text("{}", encoding="utf-8")
    (root / "agents").mkdir()
    for name, type_ in (("writer", "lead"), ("helper", "delegated")):
        (root / "agents" / f"{name}.md").write_text(
            f"---\ntype: {type_}\ndescription: {name} helps. More.\nskills:\n  - write\n"
            "metadata:\n  purpose: content\n---\nbody\n",
            encoding="utf-8",
        )
    bundle = {"audience": "technical", "skills": [], "agents": []}
    (root / "bundles.yaml").write_text(
        yaml.safe_dump(
            {
                "name": "market",
                "owner": {"name": "o", "email": "o@x"},
                "description": "d",
                "bundles": [
                    {
                        **bundle,
                        "name": "meaningfy-core",
                        "description": "The basics",
                        "skills": ["write", "typed"],
                        "agents": ["writer", "helper"],
                    },
                    {**bundle, "name": "mid", "description": "Middle", "skills": ["mid-skill"]},
                    {**bundle, "name": "top", "description": "Top.", "requires": ["mid"]},
                    {**bundle, "name": "modded", "description": "Only a mod", "mods": ["nav"]},
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (root / "dependencies.yaml").write_text(
        yaml.safe_dump(
            [
                {
                    "name": "by-name",
                    "kind": "plugin",
                    "used_by": "`write` only",
                    "summary": "a [page](setup.md#x)",
                    "claude_install": "see [web](https://example.org)",
                },
                {
                    "name": "by-field",
                    "kind": "skill",
                    "bundle": "mid",
                    "used_by": "write",
                    "claude_install": "`add`",
                },
                {
                    "name": "nobody",
                    "kind": "plugin",
                    "used_by": "typed-more, rewrite",
                    "claude_install": "x",
                },
            ]
        ),
        encoding="utf-8",
    )
    for name in pages:
        page = root / skill_inventory.BUNDLES_DIR / name / "index.adoc"
        page.parent.mkdir(parents=True)
        page.write_text(
            f"= {name}\n\n// GENERATED:bundle:summary\n// /GENERATED\n\n"
            "== What it is for\n\nBy hand.\n\n// GENERATED:bundle:install\n// /GENERATED\n\n"
            "// GENERATED:bundle:verify\n// /GENERATED\n\n"
            "== First use\n\nType it.\n\n// GENERATED:bundle:reference\nold\n"
            "// /GENERATED\n\n== Way of working\n\nIn order.\n",
            encoding="utf-8",
        )
    return root


_ALL = ("meaningfy-core", "mid", "top", "modded")
_CHOOSER = f"{skill_inventory.BUNDLES_DIR}/index.adoc"
_GH = f"link:{skill_inventory.GITHUB}"


def _bundle_outs(root):
    return dict(skill_inventory._bundle_outputs(_bundle_repo(root, _ALL)))


def _page(outs, name):
    return outs[f"{skill_inventory.BUNDLES_DIR}/{name}/index.adoc"]


def test_bundle_page_lists_skills_agents_workflows_and_keeps_hand_text(tmp_path):
    page = _page(_bundle_outs(tmp_path), "meaningfy-core")
    assert "By hand." in page
    assert "\nold\n" not in page
    assert "The basics." in page
    write = f"{_GH}/blob/develop/skills/write/SKILL.md[`write`]"
    typed = f"{_GH}/blob/develop/skills/typed/SKILL.md[`typed`]"
    assert f"| {write}\n| Does write.\n| —\n" in page
    assert f"| {typed}\n| Does typed.\n| yes\n" in page
    assert f"| {_GH}/blob/develop/agents/writer.md[`writer`]\n| `lead`\n| writer helps.\n" in page
    assert f"| Writing\n| {write}\n| `writer`\n| draft → verify\n" in page
    assert "Needs no other bundle." in page


def test_bundle_page_installs_the_requirements_first(tmp_path):
    page = _page(_bundle_outs(tmp_path), "top")
    install = [
        line.split("@")[0].rsplit(" ", 1)[1]
        for line in page.splitlines()
        if line.startswith("/plugin install")
    ]
    assert install == ["meaningfy-core", "mid", "top"]
    assert "/plugin marketplace add meaningfy-ws/skillery#releases" in page
    assert "Top.." not in page


def test_bundle_page_names_its_external_dependencies_and_rebases_their_links(tmp_path):
    outs = _bundle_outs(tmp_path)
    core = _page(outs, "meaningfy-core")
    assert (
        "| *by-name*\n| a xref:development/setup.adoc#x[page]\n| see https://example.org[web]\n"
    ) in core
    assert "by-field" not in core
    assert "nobody" not in core
    assert "| *by-field*\n| —\n| `add`\n" in _page(outs, "mid")
    assert "External dependencies" not in _page(outs, "top")


def test_bundle_page_omits_empty_sections(tmp_path):
    page = _page(_bundle_outs(tmp_path), "modded")
    assert f"* {_GH}/tree/develop/mods/nav[`nav`]" in page
    for heading in ("== Skills", "== Agents", "== Workflows"):
        assert heading not in page


def test_chooser_lists_every_bundle_with_requirements(tmp_path):
    text = _bundle_outs(tmp_path)[_CHOOSER]
    # as on the bundle's page: core leads, although no bundle declares it
    assert "| xref:bundles/top/index.adoc[`top`]\n| Top.\n| `meaningfy-core`, `mid`\n| —\n" in text
    assert (
        "| xref:bundles/meaningfy-core/index.adoc[`meaningfy-core`]\n| The basics.\n| —\n| by-name\n"
        in text
    )
    assert "b_top --> b_mid" in text
    assert "\n// GENERATED: by `make skill-inventory`" in text


def test_home_page_lists_every_bundle_by_the_head_of_its_description(tmp_path):
    repo = _bundle_repo(tmp_path, _ALL)
    (repo / skill_inventory.HOME_PAGE).write_text(
        "Intro.\n\n// GENERATED:bundle:roles\nold\n// /GENERATED\n", encoding="utf-8"
    )
    home = dict(skill_inventory._bundle_outputs(repo))[skill_inventory.HOME_PAGE]
    assert home.startswith("Intro.")
    assert "\nold\n" not in home
    assert "* xref:bundles/top/index.adoc[`top`]: Top (also needs `mid`)\n" in home
    assert "* xref:bundles/modded/index.adoc[`modded`]: Only a mod (not a role)\n" in home
    role = {
        "description": "The role: much, detail.",
        "audience": "technical",
        "requires": [],
        "skills": ["s"],
        "mods": [],
    }
    mod = {**role, "description": "Do this: with hooks, and more.", "skills": [], "mods": ["m"]}
    assert skill_inventory.render_home_roles({"a": role, "b": mod}) == (
        ".Technical\n"
        "* xref:bundles/a/index.adoc[`a`]: The role\n"
        "* xref:bundles/b/index.adoc[`b`]: Do this: with hooks (not a role)\n"
    )


def _groups(text, technical, business):
    """The parts of `text` under the technical and the business heading."""
    head, _, rest = text.partition(technical)
    first, _, second = rest.partition(business)
    assert rest, text
    assert second, text
    return first, second


def _audiences(root):
    """_bundle_repo with core for all, `mid` business and the rest technical."""
    repo = _bundle_repo(root, _ALL)
    register = repo / "bundles.yaml"
    doc = yaml.safe_load(register.read_text(encoding="utf-8"))
    doc["bundles"][0]["audience"], doc["bundles"][1]["audience"] = "all", "business"
    register.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return repo


@pytest.mark.parametrize(
    "output, technical, business",
    [
        (skill_inventory.HOME_PAGE, ".Technical\n", ".Business and operations\n"),
        (
            f"{skill_inventory.BUNDLES_DIR}/index.adoc",
            "== Technical\n",
            "== Business and operations\n",
        ),
        (skill_inventory.NAV_OUTPUT, "** Technical\n", "** Business and operations\n"),
    ],
)
def test_bundle_lists_group_by_audience(tmp_path, monkeypatch, output, technical, business):
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    repo = _audiences(tmp_path)
    (repo / skill_inventory.HOME_PAGE).write_text(
        "// GENERATED:bundle:roles\n// /GENERATED\n", encoding="utf-8"
    )
    text = dict(skill_inventory._outputs(repo))[output].split("== Requirements")[0]
    first, second = _groups(text, technical, business)
    for name, groups in (
        ("meaningfy-core", (True, True)),
        ("mid", (False, True)),
        ("top", (True, False)),
        ("modded", (True, False)),
    ):
        link = f"xref:bundles/{name}/index.adoc"
        assert (first.count(link), second.count(link)) == tuple(map(int, groups)), name


_AREAS = {"area": {"coding": "c", "sales": "s"}}
_AGENTS = {"boss": {"type": "lead"}, "hand": {"type": "delegated"}}
_AUDIENCE_BUNDLES = [
    {"name": "tech", "audience": "technical", "skills": ["x"], "agents": ["boss", "hand"]},
    {"name": "biz", "audience": "business", "skills": ["y"], "agents": []},
    {"name": "base", "audience": "all", "skills": ["z"], "agents": []},
]


def _uc(title, status="covered", area="coding", **served):
    return {
        "id": "UC-W1",
        "title": title,
        "area": area,
        "status": status,
        "file": f"{title}/spec.md",
        "trigger": f"the {title} moment",
        "success_guarantee": f"the {title} result",
        "served_by": served,
    }


def test_use_case_view_groups_by_audience():
    ucs = [
        _uc("led", agents=["boss"], skills=["y"]),
        _uc("handed", agents=["hand"]),
        _uc("sold", area="sales", skills=["y"]),
        _uc("shared", skills=["z"]),
        _uc("absent", "missing", skills=["x"]),
        _uc("orphan", "missing", area="sales"),
    ]
    text = skill_inventory.render_use_case_view(ucs, _AREAS, _AUDIENCE_BUNDLES, _AGENTS)
    technical, rest = _groups(text, "\n== Technical\n", "\n== Business and operations\n")
    business, unserved = rest.split("\n== Not yet served\n")
    assert [u in technical for u in ("led", "handed", "sold", "shared", "absent", "orphan")] == [
        True,
        True,
        False,
        True,
        True,
        False,
    ]
    assert [u in business for u in ("led", "handed", "sold", "shared", "absent", "orphan")] == [
        False,
        False,
        True,
        True,
        False,
        False,
    ]
    assert "orphan" in unserved
    assert "=== sales" in unserved
    assert "| The led moment\n| The led result\n| `+claude --agent tech:boss+`\n" in technical
    assert "| the `hand` agent of `tech`\n" in technical
    assert "| the `y` skill of `biz`\n" in business
    assert "| The absent moment\n| The absent result\n| not yet available\n" in technical
    assert "| not yet available\n" in unserved


def test_a_scheduled_agent_is_started_by_name():
    text = skill_inventory.render_use_case_view(
        [_uc("nightly", agents=["clock"])],
        _AREAS,
        [{**_AUDIENCE_BUNDLES[0], "agents": ["clock"]}],
        {"clock": {"type": "scheduled"}},
    )
    assert "| The nightly result\n| `+claude --agent tech:clock+`\n" in text


def test_use_case_view_omits_an_audience_with_no_use_case():
    text = skill_inventory.render_use_case_view(
        [_uc("sold", skills=["y"])], _AREAS, _AUDIENCE_BUNDLES, _AGENTS
    )
    assert "== Business and operations" in text
    assert "== Technical" not in text
    assert "== Not yet served" not in text


def test_use_case_view_marks_a_partly_served_use_case():
    ucs = [
        _uc("led", "partial", agents=["boss"]),
        _uc("sold", "partial", skills=["y"]),
        _uc("whole", skills=["y"]),
        _uc("orphan", "partial"),
    ]
    text = skill_inventory.render_use_case_view(ucs, _AREAS, _AUDIENCE_BUNDLES, _AGENTS)
    assert "| `+claude --agent tech:boss+` (`partial`)\n" in text
    assert "| the `y` skill of `biz` (`partial`)\n" in text
    assert "| The whole result\n| the `y` skill of `biz`\n" in text
    assert "| The orphan result\n| not yet available\n" in text
    assert "`partial`" in text.split("\n== ")[0]


def test_use_case_view_says_what_start_leaves_out():
    text = skill_inventory.render_use_case_view([], _AREAS, _AUDIENCE_BUNDLES, _AGENTS)
    assert "names the first agent" in text
    assert "xref:development/use-case-gap-map.adoc[" in text


def test_a_server_that_no_bundle_ships_starts_nothing():
    ucs = [_uc("next", agents=["wip"], skills=["y"]), _uc("alone", skills=["wip"])]
    text = skill_inventory.render_use_case_view(ucs, _AREAS, _AUDIENCE_BUNDLES, _AGENTS)
    served, unserved = text.split("\n== Not yet served\n")
    assert "| The next result\n| the `y` skill of `biz`\n" in served
    assert "| The alone result\n| not yet available\n" in unserved


def test_catalogue_map_draws_one_small_diagram_per_bundle():
    bundles = skill_inventory._bundles(REPO)
    text = skill_inventory.generate(REPO)
    diagrams = [block.split("\n....")[0] for block in text.split("[mermaid]\n....\n")[1:]]
    assert len(diagrams) == len(bundles) + 1  # and the requirements
    assert all(
        sum("-->" in line or "-.->" in line or "==>" in line for line in d.splitlines()) <= 40
        for d in diagrams
    )
    assert "== Relations" not in text
    assert "== Map" not in text
    assert "== By facet" in text


def test_practice_page_draws_one_diagram_per_workflow_file():
    files = list((REPO / "skills").glob("*/assets/workflows/*.workflow.json"))
    page = dict(skill_inventory._bundle_outputs(REPO))[skill_inventory.PRACTICE_PAGE]
    assert page.count("[mermaid]") == len(files)
    assert 'n0["drivers"] --> n1["use-cases"]' in page


def test_a_bundle_without_a_page_fails_the_drift_gate(tmp_path, monkeypatch):
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    repo = _bundle_repo(tmp_path, ("meaningfy-core", "mid", "top"))
    missing = f"{skill_inventory.BUNDLES_DIR}/modded/index.adoc"
    for rel, text in skill_inventory._outputs(repo):
        if rel != missing:
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(text, encoding="utf-8")
    assert skill_inventory.drift_errors(repo) == [f"missing generated file: {missing}"]


def test_a_bundle_page_without_its_markers_fails_generation(tmp_path):
    repo = _bundle_repo(tmp_path, _ALL)
    rel = f"{skill_inventory.BUNDLES_DIR}/mid/index.adoc"
    (repo / rel).write_text("= mid\n", encoding="utf-8")
    with pytest.raises(ValueError, match=rel):
        skill_inventory._bundle_outputs(repo)


def test_bundle_page_keeps_first_use_between_install_and_skills(tmp_path):
    page = _page(_bundle_outs(tmp_path), "meaningfy-core")
    order = [
        page.index(h) for h in ("== Install", "== First use", "== Skills", "== Way of working")
    ]
    assert order == sorted(order)


def test_verify_has_its_own_block_after_every_install_command(tmp_path):
    page = _page(_bundle_outs(tmp_path), "meaningfy-core")
    order = [page.index(t) for t in ("== Install", "== Verify", "step-6-verify", "== First use")]
    assert order == sorted(order)
    assert page.count("step-6-verify") == 1


def test_an_optional_need_shows_in_both_bundle_tables(tmp_path, monkeypatch):
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    monkeypatch.setitem(skill_inventory._OPTIONAL_NEEDS, "modded", "optional: `top`, for records")
    repo = _bundle_repo(tmp_path, _ALL)
    (repo / "README.md").write_text(
        "<!-- GENERATED:bundle:table -->\n<!-- /GENERATED -->\n", encoding="utf-8"
    )
    outs = dict(skill_inventory._outputs(repo))
    assert "| Only a mod. | `meaningfy-core`; optional: `top`, for records |" in outs["README.md"]
    assert "| Only a mod.\n| `meaningfy-core`; optional: `top`, for records\n" in outs[_CHOOSER]


def test_an_optional_dependency_is_marked(tmp_path):
    repo = _bundle_repo(tmp_path, _ALL)
    register = repo / "dependencies.yaml"
    register.write_text(
        register.read_text(encoding="utf-8").replace(
            "name: by-name", "name: by-name\n  optional: true"
        ),
        encoding="utf-8",
    )
    outs = dict(skill_inventory._bundle_outputs(repo))
    assert "| *by-name* (optional)\n" in _page(outs, "meaningfy-core")
    assert "| by-name (optional)\n" in outs[_CHOOSER]
    assert "*by-field* (optional)" not in _page(outs, "mid")


def test_bundle_page_groups_its_dependencies_by_who_installs_them(tmp_path):
    repo = _bundle_repo(tmp_path, _ALL)
    register = repo / "dependencies.yaml"
    extra = "".join(
        f"- {{name: {n}, kind: plugin, used_by: write, claude_install: x, {flag}: true}}\n"
        for n, flag in (("extra", "optional"), ("tool", "per_project"))
    )
    register.write_text(register.read_text(encoding="utf-8") + extra, encoding="utf-8")
    outs = dict(skill_inventory._bundle_outputs(repo))
    core = _page(outs, "meaningfy-core")
    order = [
        core.index(t)
        for t in (
            "==== Required",
            "*by-name*",
            "==== Optional",
            "*extra*",
            "==== Installed by a project's own commands",
            "*tool*",
        )
    ]
    assert order == sorted(order)
    assert "====" not in _page(outs, "mid")  # one required group needs no heading


def test_readme_table_lists_each_bundle_with_skills_and_requirements(tmp_path, monkeypatch):
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    repo = _bundle_repo(tmp_path, _ALL)
    (repo / "README.md").write_text(
        "Intro.\n<!-- GENERATED:bundle:table -->\nold\n<!-- /GENERATED -->\n", encoding="utf-8"
    )
    text = dict(skill_inventory._outputs(repo))["README.md"]
    assert text.startswith("Intro.\n")
    assert "\nold\n" not in text
    pages = skill_inventory.BUNDLES_DIR
    assert (
        f"| [**meaningfy-core**]({pages}/meaningfy-core/index.adoc) | `write` *(workflow)* · `typed` "
        "| The basics. | — |"
    ) in text
    assert f"| [**top**]({pages}/top/index.adoc) | — | Top. | `meaningfy-core`, `mid` |" in text
    assert (
        f"| [**modded**]({pages}/modded/index.adoc) | the `nav` mod | Only a mod. | `meaningfy-core` |"
        in text
    )


def test_practice_page_lists_every_workflow_and_agent(tmp_path, monkeypatch):
    monkeypatch.setattr(skill_inventory, "generate", lambda r: "")
    repo = _bundle_repo(tmp_path, _ALL)
    page = repo / skill_inventory.PRACTICE_PAGE
    page.parent.mkdir(parents=True)
    page.write_text("By hand.\n// GENERATED:bundle:catalogue\n// /GENERATED\n", encoding="utf-8")
    text = dict(skill_inventory._outputs(repo))[skill_inventory.PRACTICE_PAGE]
    core = "xref:bundles/meaningfy-core/index.adoc[`meaningfy-core`]"
    write = f"{_GH}/blob/develop/skills/write/SKILL.md[`write`]"
    assert f"| Writing\n| {core}\n| {write}\n| `writer`\n| draft → verify\n" in text
    assert (
        f"| {_GH}/blob/develop/agents/helper.md[`helper`]\n| {core}\n| `delegated`\n| helper helps.\n"
        in text
    )


def test_every_bundle_of_the_catalogue_has_a_page():
    names = [b["name"] for b in skill_inventory._bundles(REPO)]
    assert [
        n for n in names if not (REPO / skill_inventory.BUNDLES_DIR / n / "index.adoc").is_file()
    ] == []
