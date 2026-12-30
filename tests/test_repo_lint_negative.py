"""Proves the guardrail BITES: each check must flag a deliberately broken repo.

A check that never fails is worse than no check. We build minimal synthetic
repos in tmp_path and assert each function reports the planted defect.
"""

import json
import subprocess
from pathlib import Path

import pytest
import yaml

from tools import skill_inventory
from tools.repo_lint import contract, lint


def _skill(root: Path, name: str, frontmatter_name: str | None = "USE_NAME", body: str = "body"):
    d = root / "skills" / name
    d.mkdir(parents=True)
    fm = ""
    if frontmatter_name is not None:
        nm = name if frontmatter_name == "USE_NAME" else frontmatter_name
        fm = f"---\nname: {nm}\ndescription: x\n---\n\n"
    (d / "SKILL.md").write_text(fm + body + "\n", encoding="utf-8")


def _bundles(root: Path, bundles: list[dict]):
    """Write a schema-valid bundles.yaml; each bundle is {name, skills[, agents]}."""
    doc = {
        "name": "m",
        "owner": {"name": "o", "email": "o@x"},
        "description": "d",
        "bundles": [
            {
                "name": b["name"],
                "description": "d",
                "skills": b.get("skills", []),
                "audience": "technical",
                "agents": b.get("agents", []),
            }
            for b in bundles
        ],
    }
    (root / "bundles.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")


def _agent(root: Path, name: str, fm: dict | None = None, body: str = "body"):
    """An agents/<name>.md; without `fm`, the minimal name+description frontmatter."""
    (root / "agents").mkdir(exist_ok=True)
    fm = {"name": name, "description": "x"} if fm is None else fm
    (root / "agents" / f"{name}.md").write_text(
        f"---\n{yaml.safe_dump(fm, sort_keys=False, allow_unicode=True)}---\n{body}\n",
        encoding="utf-8",
    )


def _feature(root: Path, name: str, skills: list[str], outline: bool = True):
    d = root / "tests" / "features" / "agents"
    d.mkdir(parents=True, exist_ok=True)
    named = ", ".join(f"`{s}`" for s in skills)
    scenario = (
        "Scenario Outline: one run\n    When it runs <x>\n\n    Examples:\n      | x |\n      | 1 |\n"
        if outline
        else "Scenario: one run\n    When it runs\n"
    )
    (d / f"{name}.feature").write_text(
        f"Feature: {name}\n  Background:\n    Given the {name} agent is installed with skills {named}\n\n"
        f"  {scenario}",
        encoding="utf-8",
    )


def test_missing_skill_dir_is_flagged(tmp_path):
    # TC-11: listed in bundles.yaml but the dir is absent.
    _bundles(tmp_path, [{"name": "meaningfy-building", "skills": ["cosmic-python"]}])
    assert any("cosmic-python" in e for e in lint.missing_skill_dirs(tmp_path))


def test_unbundled_skill_is_wip_and_passes(tmp_path):
    # rebundle-by-activity D-14: listed in no bundle = work in progress, allowed on develop.
    _skill(tmp_path, "cosmic-python")
    _bundles(tmp_path, [{"name": "meaningfy-core", "skills": []}])
    assert lint.expected_bundle_membership(tmp_path) == []
    assert lint.wip_isolation(tmp_path) == []


def test_missing_frontmatter_is_flagged(tmp_path):
    _skill(tmp_path, "architecture", frontmatter_name=None, body="# no frontmatter here")
    assert lint.frontmatter_present_errors(tmp_path)


def test_name_mismatch_is_flagged(tmp_path):
    _skill(tmp_path, "cosmic-python", frontmatter_name="wrong-name")
    assert lint.name_mismatch(tmp_path)


def test_skill_in_multiple_bundles_is_flagged(tmp_path):
    # TC-08 single-home invariant: a skill registered in two bundles is an error.
    _skill(tmp_path, "cosmic-python")
    _bundles(
        tmp_path,
        [
            {"name": "meaningfy-core", "skills": ["cosmic-python"]},
            {"name": "meaningfy-building", "skills": ["cosmic-python"]},
        ],
    )
    # sibling review finding 7: same "a, b" form (file order) as the agent message
    assert lint.expected_bundle_membership(tmp_path) == [
        "skill 'cosmic-python' is in multiple bundles: meaningfy-core, meaningfy-building"
    ]


def test_released_skill_delegating_to_wip_is_flagged(tmp_path):
    _skill_fm(
        tmp_path,
        "a",
        {"name": "a", "description": "x"},
        body="## Boundary & Related Skills\n\n**Delegates:** drafts → `b`.",
    )
    _skill(tmp_path, "b")
    _bundles(tmp_path, [{"name": "core", "skills": ["a"]}])
    assert lint.wip_isolation(tmp_path) == [
        "skills/a is released but delegates to WIP skill 'b' (in no bundle); release 'b' or drop the hand-off"
    ]


def test_released_agent_loading_wip_skill_is_flagged(tmp_path):
    _skill(tmp_path, "a")
    _skill(tmp_path, "b")
    _agent(tmp_path, "ag", {"name": "ag", "description": "x", "skills": ["a", "b", "ext:thing"]})
    _bundles(tmp_path, [{"name": "core", "skills": ["a"], "agents": ["ag"]}])
    assert lint.wip_isolation(tmp_path) == [
        "agents/ag is released but loads WIP skill 'b' (in no bundle); release 'b' or drop it"
    ]


def test_new_bundle_name_is_not_flagged(tmp_path):
    # TC-12: bundle names are not pinned — a new bundle needs no lint edit.
    _bundles(tmp_path, [{"name": "meaningfy-devops", "skills": []}])
    assert lint.expected_bundle_membership(tmp_path) == []


def test_agent_bundle_membership_messages(tmp_path):
    # TC-10: the three exact messages (design.md D5).
    for a in ("lonely", "twice"):
        _agent(tmp_path, a)
    _bundles(
        tmp_path,
        [{"name": "b1", "agents": ["twice", "ghost"]}, {"name": "b2", "agents": ["twice"]}],
    )
    assert sorted(lint.agent_bundle_membership(tmp_path)) == sorted(
        [
            "agent 'twice' is in multiple bundles: b1, b2",
            "bundles.yaml lists agent 'ghost' but agents/ghost.md does not exist",
        ]
    )


def test_agent_in_one_bundle_passes(tmp_path):
    _agent(tmp_path, "solo")
    _bundles(tmp_path, [{"name": "b1", "agents": ["solo"]}])
    assert lint.agent_bundle_membership(tmp_path) == []


def test_broken_link_is_flagged(tmp_path):
    (tmp_path / "doc.md").write_text("see [x](missing-file.md)", encoding="utf-8")
    assert lint.broken_links(tmp_path)


# ------------------------------------------------ AsciiDoc pages (architecture-as-docs D-13)
_PAGES = "docs/modules/ROOT/pages"


def _page(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_adoc_xref_to_a_missing_page_is_flagged(tmp_path):
    _page(tmp_path, f"{_PAGES}/a.adoc", "see xref:gone.adoc[x]\n")
    assert lint.broken_links(tmp_path) == [f"{_PAGES}/a.adoc -> gone.adoc"]


def test_adoc_page_naming_a_dropped_agent_is_flagged(tmp_path):
    _page(tmp_path, f"{_PAGES}/a.adoc", "ask the implementer\n")
    assert lint.orphan_agent_references(tmp_path) == [
        f"{_PAGES}/a.adoc references dropped agent 'implementer'"
    ]


def test_adoc_setup_page_may_name_a_dropped_agent(tmp_path):
    _page(tmp_path, f"{_PAGES}/environment/setup.adoc", "ask the implementer\n")
    assert lint.orphan_agent_references(tmp_path) == []


def test_adoc_page_mentioning_a_removed_name_is_flagged(tmp_path):
    _page(tmp_path, f"{_PAGES}/a.adoc", "see MEANINGFY_PROMPT.md\n")
    assert lint.orphan_path_mentions(tmp_path, ["MEANINGFY_PROMPT.md"])


def test_adoc_page_is_a_duplicate_fact_candidate(tmp_path):
    _page(tmp_path, f"{_PAGES}/a.adoc", "we keep 80% coverage\n")
    assert lint.duplicate_fact_candidates(tmp_path) == [f"[80% coverage] {_PAGES}/a.adoc"]


@pytest.mark.parametrize(
    "markdown, ok",
    [
        ("[x](docs/modules/ROOT/pages/a.adoc)", True),
        ("[x](docs/modules/ROOT/pages/a.adoc#part)", True),
        ("[x](docs/modules/ROOT/pages/gone.adoc)", False),
    ],
)
def test_markdown_link_to_an_adoc_page(tmp_path, markdown, ok):
    _page(tmp_path, f"{_PAGES}/a.adoc", "= A\n\n== Part\n")
    (tmp_path / "README.md").write_text(markdown, encoding="utf-8")
    assert (lint.broken_links(tmp_path) == []) is ok


_TARGET = """= Target

[#verb-roster]
== The verbs

== Lifecycle — `skills` & *agents*

== Lifecycle — `skills` & *agents*

== Move to OpenSpec 2.4.2

A [[inline-anchor]] here.

----
== Not a heading
----
"""


@pytest.mark.parametrize(
    "fragment",
    [
        "verb-roster",
        "lifecycle-skills-agents",
        "lifecycle-skills-agents-2",
        "move-to-openspec-2-4-2",
        "inline-anchor",
    ],
)
def test_adoc_xref_to_an_anchor_the_page_has_passes(tmp_path, fragment):
    _page(tmp_path, f"{_PAGES}/d/target.adoc", _TARGET)
    _page(tmp_path, f"{_PAGES}/a.adoc", f"see xref:d/target.adoc#{fragment}[x]\n")
    assert lint.broken_links(tmp_path) == []


@pytest.mark.parametrize("fragment", ["gone", "the-verbs", "not-a-heading", "target"])
def test_adoc_xref_to_an_anchor_the_page_lacks_fails(tmp_path, fragment):
    _page(tmp_path, f"{_PAGES}/d/target.adoc", _TARGET)
    _page(tmp_path, f"{_PAGES}/a.adoc", f"see xref:d/target.adoc#{fragment}[x]\n")
    assert lint.broken_links(tmp_path) == [f"{_PAGES}/a.adoc -> d/target.adoc#{fragment}"]


def test_adoc_in_page_reference_is_checked(tmp_path):
    _page(tmp_path, f"{_PAGES}/a.adoc", "== Here\n\n<<here,ok>> xref:#here[ok] <<gone,no>>\n")
    assert lint.broken_links(tmp_path) == [f"{_PAGES}/a.adoc -> #gone"]


def test_adoc_xref_across_components_and_relative(tmp_path):
    _page(tmp_path, f"{_PAGES}/d/target.adoc", _TARGET)
    _page(tmp_path, f"{_PAGES}/d/near.adoc", "xref:./target.adoc#verb-roster[x]\n")
    _page(
        tmp_path,
        "architecture/modules/architecture/pages/index.adoc",
        "xref:ROOT:d/target.adoc#verb-roster[x] xref:ROOT:d/target.adoc#nope[x]\n",
    )
    assert lint.broken_links(tmp_path) == [
        "architecture/modules/architecture/pages/index.adoc -> ROOT:d/target.adoc#nope"
    ]


def test_adoc_code_and_comments_hold_no_links(tmp_path):
    _page(
        tmp_path,
        f"{_PAGES}/a.adoc",
        "`+xref:gone.adoc[]+`\n// xref:gone.adoc[]\n----\nxref:gone.adoc[]\n----\n////\n<<gone,x>>\n////\n",
    )
    assert lint.broken_links(tmp_path) == []


def test_adoc_template_placeholder_is_no_reference(tmp_path):
    _page(tmp_path, f"{_PAGES}/a.adoc", "= <<PROJECT_NAME>>\n\nPython <<PYTHON_VERSION>>\n")
    assert lint.broken_links(tmp_path) == []


_REPO_URL = "https://github.com/meaningfy-ws/skillery"


@pytest.mark.parametrize(
    "path, ok",
    [
        ("blob/develop/docs/a%20b.md", True),
        ("blob/develop/docs/a%20b.md#part", True),
        ("tree/develop/docs", True),
        ("tree/develop/docs/", True),
        ("blob/develop/docs/gone.md", False),
        ("tree/develop/gone", False),
        ("blob/develop/docs", False),
        ("blob/v5.0.0/docs/gone.md", True),
        ("issues/1", True),
    ],
)
def test_link_to_a_file_of_this_repository_on_github(tmp_path, path, ok):
    _page(tmp_path, "docs/a b.md", "x\n")
    _page(tmp_path, f"{_PAGES}/a.adoc", f"link:{_REPO_URL}/{path}[x] and {_REPO_URL}/{path}[y]\n")
    _page(tmp_path, "README.md", f"[x]({_REPO_URL}/{path})\n")
    target = f"{_REPO_URL}/{path}"
    assert sorted(lint.broken_links(tmp_path)) == (
        [] if ok else [f"README.md -> {target}", *[f"{_PAGES}/a.adoc -> {target}"] * 2]
    )


@pytest.mark.parametrize(
    "sentence",
    [
        "See {}.",
        "{}, then",
        "<{}>",
        "*{}*",
        "{}#part.",
        '"{}"',
        "{}<path>",
        "_{}_",
        "|{}|next",
        "_{}#part_",
    ],
)
def test_repository_address_in_a_sentence_ends_before_its_punctuation(tmp_path, sentence):
    _page(tmp_path, "docs/a.md", "x\n")
    _page(
        tmp_path, f"{_PAGES}/a.adoc", sentence.format(f"{_REPO_URL}/blob/develop/docs/a.md") + "\n"
    )
    assert lint.broken_links(tmp_path) == []


def test_adoc_relative_link_to_a_missing_file_is_flagged(tmp_path):
    _page(tmp_path, f"{_PAGES}/a.adoc", "link:gone.pdf[x] link:https://x.org/gone[y]\n")
    assert lint.broken_links(tmp_path) == [f"{_PAGES}/a.adoc -> gone.pdf"]


def test_too_long_skill_is_flagged(tmp_path):
    _skill(tmp_path, "cosmic-python", body="\n".join(str(i) for i in range(600)))
    assert lint.skill_too_long(tmp_path, limit=500)


def test_orphan_agent_reference_is_flagged(tmp_path):
    # implementer has no agents/ file here but a doc mentions it -> orphan
    (tmp_path / "guide.md").write_text("ask the implementer to write code", encoding="utf-8")
    assert any("implementer" in e for e in lint.orphan_agent_references(tmp_path))


def test_orphan_path_mention_is_flagged(tmp_path):
    (tmp_path / "guide.md").write_text("see references/MEANINGFY_PROMPT.md", encoding="utf-8")
    assert lint.orphan_path_mentions(tmp_path, ["MEANINGFY_PROMPT.md"])


def test_claude_dir_excluded_from_prose_checks(tmp_path):
    # .claude/ is agent/tool working-state, not the catalogue: content there that
    # would otherwise trip prose checks (orphan agents, broken links) must be ignored.
    claude = tmp_path / ".claude"
    claude.mkdir()
    (claude / "EPIC-x.md").write_text("ask the implementer and code-reviewer", encoding="utf-8")
    (claude / "notes.md").write_text("see [x](missing-file.md)", encoding="utf-8")
    assert lint.orphan_agent_references(tmp_path) == []
    assert lint.broken_links(tmp_path) == []


def test_worktrees_dir_excluded_but_repo_inside_one_is_linted(tmp_path):
    # A git worktree under .worktrees/ is another checkout, not this repo's content;
    # a repo that itself lives under .worktrees/ is still linted in full.
    nested = tmp_path / ".worktrees" / "stage-4"
    nested.mkdir(parents=True)
    (nested / "notes.md").write_text("see [x](missing-file.md)", encoding="utf-8")
    assert lint.broken_links(tmp_path) == []
    assert lint.broken_links(nested)


def _nested_skill(root: Path, phase: str, name: str):
    d = root / "skills" / phase / name
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: x\n---\nbody\n", encoding="utf-8")


def test_nested_skill_is_discovered(tmp_path):
    # EPIC-04: a phase-nested skill must be found and keyed by basename.
    _nested_skill(tmp_path, "engineering", "cosmic-python")
    assert "cosmic-python" in lint._skill_paths(tmp_path)
    assert lint._skill_dirs(tmp_path) == ["cosmic-python"]


def test_ownership_tripwire_flags_a_non_owner_claim(tmp_path):
    # A non-owner skill that re-specifies an owned capability must be flagged.
    _nested_skill(tmp_path, "ai-coding", "clarity-gate")
    _nested_skill(tmp_path, "engineering", "impostor")
    (tmp_path / "skills" / "engineering" / "impostor" / "SKILL.md").write_text(
        "---\nname: impostor\ndescription: x\n---\nWe use a 6-criterion rubric here.\n",
        encoding="utf-8",
    )
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "ownership.yaml").write_text(
        "capabilities:\n  - tag: clarity-rubric\n    owner: clarity-gate\n"
        '    claim_patterns: ["6-criterion rubric"]\n',
        encoding="utf-8",
    )
    notes = lint.ownership_claim_report(tmp_path)
    assert any("impostor" in n and "clarity-gate" in n for n in notes)


def test_missing_boundary_section_is_flagged(tmp_path):
    # DEC-12: a SKILL.md without a Boundary section must be flagged.
    _skill(tmp_path, "cosmic-python", body="# body, no boundary heading")
    assert lint.boundary_section_present(tmp_path)


def test_boundary_section_present_passes(tmp_path):
    _skill(tmp_path, "cosmic-python", body="## Boundary & Related Skills\n**Owns:** x.")
    assert lint.boundary_section_present(tmp_path) == []


def test_agent_unknown_skill_is_flagged(tmp_path):
    # DEC-12: an agent listing a non-existent, non-external, non-namespaced skill is flagged.
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "implementer.md").write_text(
        "---\nname: implementer\nskills:\n  - cosmic-python\n  - ghost-skill\n"
        "  - superpowers:tdd\n  - stream-coding\n---\nbody\n",
        encoding="utf-8",
    )
    _skill(tmp_path, "cosmic-python")
    out = lint.agent_skill_alignment(tmp_path)
    assert any("ghost-skill" in e for e in out)
    assert not any(
        "superpowers:tdd" in e or "stream-coding" in e or "cosmic-python" in e for e in out
    )


def test_reciprocal_related_asymmetry_is_flagged(tmp_path):
    # DEC-12 advisory: A lists B as Related but B does not list A back.
    _skill(tmp_path, "clarity-gate", body="## Boundary\n**Related:** `bdd-gherkin`.")
    _skill(tmp_path, "bdd-gherkin", body="## Boundary\n**Related:** `epic-planning`.")
    notes = lint.reciprocal_related_report(tmp_path)
    assert any("clarity-gate" in n and "bdd-gherkin" in n for n in notes)


def test_reciprocal_related_symmetry_passes(tmp_path):
    _skill(tmp_path, "clarity-gate", body="## Boundary\n**Related:** `bdd-gherkin`.")
    _skill(tmp_path, "bdd-gherkin", body="## Boundary\n**Related:** `clarity-gate`.")
    assert lint.reciprocal_related_report(tmp_path) == []


# ---- foundation invariants (DEC-12/13) ----
def test_agents_symlink_is_flagged(tmp_path):
    (tmp_path / "AGENTS.md").write_text("canonical manual\n", encoding="utf-8")
    (tmp_path / "CLAUDE.md").symlink_to("AGENTS.md")  # the forbidden symlink
    assert any("symlink" in e for e in lint.agents_canonical_invariant(tmp_path))


def test_claude_not_pointing_to_agents_is_flagged(tmp_path):
    (tmp_path / "AGENTS.md").write_text("canonical\n", encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text("# unrelated, no pointer\n", encoding="utf-8")
    assert any("point to AGENTS" in e for e in lint.agents_canonical_invariant(tmp_path))


def test_claude_gitnexus_block_is_flagged(tmp_path):
    # TC-26: the GitNexus block lives in AGENTS.md only (D14).
    (tmp_path / "AGENTS.md").write_text("canonical\n", encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text(
        "Read AGENTS.md.\n<!-- gitnexus:start -->\nx\n", encoding="utf-8"
    )
    assert (
        "CLAUDE.md contains a gitnexus block (it lives in AGENTS.md only)"
        in lint.agents_canonical_invariant(tmp_path)
    )


def test_agents_canonical_clean_passes(tmp_path):
    (tmp_path / "AGENTS.md").write_text("canonical\n", encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text("Read AGENTS.md first.\n", encoding="utf-8")
    assert lint.agents_canonical_invariant(tmp_path) == []


def test_hooks_inventory_bad_mechanism_is_flagged(tmp_path):
    (tmp_path / "VERSION").write_text("9.9.9\n", encoding="utf-8")
    (tmp_path / "hooks.yaml").write_text(
        'version: "9.9.9"\nhooks:\n'
        "  - id: h1\n    intent: x\n    provenance: {skill: s}\n"
        "    bindings: [{mechanism: nope, phase: quality}]\n",
        encoding="utf-8",
    )
    assert any("bad mechanism" in e for e in lint.hooks_inventory_shape(tmp_path))


def test_hooks_inventory_version_mismatch_is_flagged(tmp_path):
    (tmp_path / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    (tmp_path / "hooks.yaml").write_text(
        'version: "2.0.0"\nhooks:\n'
        "  - id: h1\n    intent: x\n    provenance: {skill: s}\n"
        "    bindings: [{mechanism: git, phase: quality}]\n",
        encoding="utf-8",
    )
    assert any("!= VERSION" in e for e in lint.hooks_inventory_shape(tmp_path))


def _mod_hooks(tmp_path, ids, rules):
    (tmp_path / "VERSION").write_text("9.9.9\n", encoding="utf-8")
    hooks = "".join(
        f"  - id: {i}\n    intent: x\n    provenance: {{skill: s}}\n"
        f"    bindings: [{{mechanism: mod, phase: phase-gate}}]\n"
        for i in ids
    )
    (tmp_path / "hooks.yaml").write_text(f'version: "9.9.9"\nhooks:\n{hooks}', encoding="utf-8")
    lib = tmp_path / "mods" / "navigator" / "lib"
    lib.mkdir(parents=True)
    (lib / "strict.ts").write_text(
        "".join(f"  {{ id: '{r}', check }},\n" for r in rules), encoding="utf-8"
    )


def test_mod_mechanism_is_accepted_and_bindings_match(tmp_path):
    _mod_hooks(tmp_path, ["navigator-strict-commit"], ["navigator-strict-commit"])
    assert lint.hooks_inventory_shape(tmp_path) == []
    assert lint.mod_bindings_match(tmp_path) == []


def test_mod_bindings_mismatch_is_flagged_both_ways(tmp_path):
    _mod_hooks(tmp_path, ["navigator-strict-commit"], ["navigator-strict-archive"])
    assert lint.mod_bindings_match(tmp_path) == [
        "hooks.yaml: mod hook 'navigator-strict-commit' has no rule in mods/*/lib/strict.ts",
        "mods/*/lib/strict.ts: rule 'navigator-strict-archive' has no mod hook in hooks.yaml",
    ]


def _plain_mod(tmp_path, name, hooks_json='{"hooks": {}}'):
    (tmp_path / "mods" / name).mkdir(parents=True, exist_ok=True)
    (tmp_path / "mods" / name / "hooks.json").write_text(hooks_json, encoding="utf-8")


def test_mod_hook_named_like_a_plain_mod_needs_no_strict_rule(tmp_path):
    _mod_hooks(tmp_path, ["no-poll-loops"], [])
    _plain_mod(tmp_path, "no-poll-loops")
    assert lint.mod_bindings_match(tmp_path) == []


def test_plain_mod_without_a_mod_hook_is_flagged(tmp_path):
    _mod_hooks(tmp_path, ["navigator-strict-commit"], ["navigator-strict-commit"])
    _plain_mod(tmp_path, "no-poll-loops")
    assert lint.mod_bindings_match(tmp_path) == [
        "mods/no-poll-loops: plain mod has no mod hook 'no-poll-loops' in hooks.yaml"
    ]


def test_mod_hook_named_like_a_modules_mod_is_not_a_plain_mod(tmp_path):
    _mod_hooks(tmp_path, ["navigator"], [])
    _plain_mod(tmp_path, "navigator", '{"hooks": {}, "modules": ["./register.tsx"]}')
    assert lint.mod_bindings_match(tmp_path) == [
        "hooks.yaml: mod hook 'navigator' has no rule in mods/*/lib/strict.ts"
    ]


def test_mod_hook_with_neither_rule_nor_mod_folder_is_flagged(tmp_path):
    _mod_hooks(tmp_path, ["no-poll-loops"], [])
    assert lint.mod_bindings_match(tmp_path) == [
        "hooks.yaml: mod hook 'no-poll-loops' has no rule in mods/*/lib/strict.ts"
    ]


def test_body_agnosticism_new_claude_ism_is_flagged(tmp_path):
    _skill(tmp_path, "cosmic-python", body="Run /opsx:apply then edit .claude/settings.json")
    assert lint.body_agnosticism(tmp_path)  # not in the allowlist → flagged


def test_body_agnosticism_allowlisted_skill_passes(tmp_path):
    _skill(tmp_path, "epic-planning", body="Shape via /opsx:propose")  # allowlisted
    assert lint.body_agnosticism(tmp_path) == []


def test_body_agnosticism_openspec_skill_invocation_is_flagged(tmp_path):
    _skill(tmp_path, "cosmic-python", body="Run `/openspec-propose` first")
    assert lint.body_agnosticism(tmp_path)


def test_body_agnosticism_openspec_paths_pass(tmp_path):
    body = "See skills/openspec-x/ and ../openspec-x, [runbook](docs/openspec-runbook.md) and /openspec-runbook.md"
    _skill(tmp_path, "cosmic-python", body=body)
    assert lint.body_agnosticism(tmp_path) == []


def test_clean_fixture_passes_all(tmp_path):
    _skill(tmp_path, "cosmic-python")
    _skill(tmp_path, "project-setup")
    _bundles(
        tmp_path, [{"name": "meaningfy-building", "skills": ["cosmic-python", "project-setup"]}]
    )
    assert lint.missing_skill_dirs(tmp_path) == []
    assert lint.frontmatter_present_errors(tmp_path) == []
    assert lint.expected_bundle_membership(tmp_path) == []
    assert lint.broken_links(tmp_path) == []


def test_link_target_with_parentheses_resolves(tmp_path):
    # A filename containing parentheses, linked percent-encoded (as editors emit it)
    # and with unencoded parentheses, must resolve rather than be cut at the first ')'.
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    (inputs / "Handbook (2026) (1).pdf").write_text("x", encoding="utf-8")
    (tmp_path / "doc.md").write_text(
        "see [a](inputs/Handbook%20(2026)%20(1).pdf) and [b](inputs/Handbook%20%282026%29%20%281%29.pdf)",
        encoding="utf-8",
    )
    assert lint.broken_links(tmp_path) == []


def test_link_with_parentheses_to_missing_file_is_flagged(tmp_path):
    (tmp_path / "doc.md").write_text("see [a](inputs/Missing%20(2026).pdf)", encoding="utf-8")
    assert lint.broken_links(tmp_path)


# ---- strict-YAML frontmatter (single-source-distribution D5/D18, TC-11b) ----
def test_frontmatter_strict_yaml_flags_unquoted_colon(tmp_path):
    d = tmp_path / "skills" / "x"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(
        "---\nname: x\ndescription: Use for: x\n---\nbody\n", encoding="utf-8"
    )
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "a.md").write_text(
        "---\nname: a\ndescription: Use for: x\n---\nbody\n", encoding="utf-8"
    )
    out = lint.frontmatter_strict_yaml(tmp_path)
    assert len(out) == 2
    assert any(e.startswith("skills/x/SKILL.md: frontmatter is not strict YAML (") for e in out)
    assert any(e.startswith("agents/a.md: frontmatter is not strict YAML (") for e in out)


def test_frontmatter_strict_yaml_quoted_passes(tmp_path):
    d = tmp_path / "skills" / "x"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(
        '---\nname: x\ndescription: "Use for: x"\n---\nbody\n', encoding="utf-8"
    )
    assert lint.frontmatter_strict_yaml(tmp_path) == []


def test_invalid_bundles_yaml_is_reported_once(tmp_path):
    # Review finding 4: an invalid bundles.yaml is one bundle_gates error, not a flood.
    _skill(tmp_path, "cosmic-python")
    _agent(tmp_path, "solo")
    (tmp_path / "bundles.yaml").write_text("bundles: {not: a list}\n", encoding="utf-8")
    assert lint.missing_skill_dirs(tmp_path) == []
    assert lint.expected_bundle_membership(tmp_path) == []
    assert lint.agent_bundle_membership(tmp_path) == []
    assert len(lint.bundle_gates(tmp_path)) == 1


# ------------------------------------------------ agent_conformance (agent-authoring-standard)
_GOOD_BODY = """You are the **X**. You do one job.

## Skills
- `cosmic-python` — followed for structure.

## Dispatch contract
- **Input:** a task.
- **Output:** a report.
- **Side effects:** none on files.
- **Refuses:** committing.

## Report
The base report plus the implementing fields."""


def _good_fm(name: str = "x") -> dict:
    return {
        "name": name,
        "description": "Does one job. Use when a job is ready.",
        "type": "delegated",
        "model": "opus",
        "tools": ["Read", "Grep"],
        "skills": ["cosmic-python"],
    }


def _conforming(
    root: Path,
    fm_changes: dict | None = None,
    drop: tuple[str, ...] = (),
    body: str = _GOOD_BODY,
    feature: bool = True,
) -> list[str]:
    """A conforming agent `x` with one planted defect; returns agent_conformance(root)."""
    fm = {**_good_fm(), **(fm_changes or {})}
    for k in drop:
        fm.pop(k)
    _agent(root, "x", fm, body)
    if feature:
        _feature(root, "x", ["cosmic-python"])
    return lint.agent_conformance(root)


def test_agent_body_over_cap_is_flagged(tmp_path):
    cap = lint.MAX_AGENT_BODY_LINES
    filler = _GOOD_BODY.count("\n") + 1
    at_cap = "\n\n" + _GOOD_BODY + "\n" + "\n".join(["pad"] * (cap - filler)) + "\n\n"
    assert _conforming(tmp_path, body=at_cap) == []  # leading/trailing blank lines are not counted
    assert _conforming(tmp_path, body=at_cap.rstrip("\n") + "\npad") == [
        f"agents/x.md: body is {cap + 1} lines (> {cap})"
    ]


def test_agent_without_dispatch_contract_is_flagged(tmp_path):
    body = _GOOD_BODY.replace("## Dispatch contract", "## Contract")
    assert _conforming(tmp_path, body=body) == ["agents/x.md: no '## Dispatch contract' section"]


def test_agent_without_report_section_is_flagged(tmp_path):
    body = _GOOD_BODY.replace("## Report", "## Reporting")
    assert _conforming(tmp_path, body=body) == ["agents/x.md: no '## Report' section"]


def test_agent_report_only_in_fenced_block_is_flagged(tmp_path):
    body = _GOOD_BODY.replace("## Report\n", "```\n## Report\n```\n")
    assert _conforming(tmp_path, body=body) == ["agents/x.md: no '## Report' section"]


def test_agent_contract_missing_refuses_is_flagged(tmp_path):
    # the label outside the section does not count
    body = _GOOD_BODY.replace("- **Refuses:** committing.", "") + "\n\n## Glue\n- **Refuses:** x"
    assert _conforming(tmp_path, body=body) == [
        "agents/x.md: dispatch contract has no '**Refuses:**'"
    ]


def test_agent_body_cli_ism_is_flagged(tmp_path):
    assert _conforming(tmp_path, body=_GOOD_BODY + "\nWrite .claude/memory/x.md") == [
        "agents/x.md: body has a CLI-specific (/opsx:, /openspec-* or .claude/) reference"
    ]


def _persona(root: Path, role_line: str, description: str) -> list[str]:
    """Agent `x` with the given role line and description; returns agent_persona(root)."""
    body = _GOOD_BODY.replace("You are the **X**.", role_line)
    _agent(root, "x", {**_good_fm(), "description": description}, body)
    return lint.agent_persona(root)


def test_agent_persona_form_is_checked(tmp_path):
    # named-workers-and-legal D-1: `You are **<Persona> the <role>**.` and a description that starts the same
    good = "Tolic the lawyer drafts contracts. Use when a contract is due."
    assert _persona(tmp_path, "You are **Tolic the lawyer**. You draft.", good) == []
    assert (
        _persona(
            tmp_path,
            "You are **Radu the team lead**. You lead.",
            "Radu the team lead runs an epic. Use when a PLAN is gated.",
        )
        == []
    )
    assert _persona(tmp_path, "You are the **Lawyer**. You draft.", good) == [
        "agents/x.md: role line must read 'You are **<Persona> the <role>**.' "
        "(docs/modules/ROOT/pages/development/agent-template.adoc)"
    ]
    assert _persona(
        tmp_path,
        "You are **Ionuț the implementer**. You build.",
        "Ionuț the implementer builds. Use when ready.",
    ) == ["agents/x.md: persona 'Ionuț' must be one capitalised ASCII word"]
    assert _persona(
        tmp_path, "You are **Tolic the lawyer**. You draft.", "Drafts contracts. Use when due."
    ) == ["agents/x.md: description must start with 'Tolic the lawyer'"]
    assert _persona(
        tmp_path,
        "You are **tolic the lawyer**. You draft.",
        "tolic the lawyer drafts. Use when due.",
    ) == ["agents/x.md: persona 'tolic' must be one capitalised ASCII word"]


def _wf(
    root: Path, skill: str, agents: list[str] | None = None, variant_agents: list[str] | None = None
):
    d = root / "skills" / skill / "assets" / "workflows"
    d.mkdir(parents=True, exist_ok=True)
    wf = {
        "name": skill,
        "owner": skill,
        "activate": {"skills": [skill], **({"agents": agents} if agents else {})},
        "phases": [],
    }
    if variant_agents:
        wf["variants"] = [{"name": "v", "activate": {"agents": variant_agents}}]
    (d / f"{skill}.workflow.json").write_text(json.dumps(wf), encoding="utf-8")


def _worker(root: Path, name: str, type_: str, primary: str, inp: str = "- **Input:** the need.\n"):
    _agent(
        root,
        name,
        {"name": name, "description": "x", "type": type_, "skills": [primary]},
        f"You are **X the y**.\n\n## Dispatch contract\n{inp}- **Output:** z.\n",
    )


def test_workflow_lead_finds_exactly_one_lead_per_workflow(tmp_path):
    # named-workers-and-legal D-3
    wf = "skills/act/assets/workflows/act.workflow.json"
    _wf(tmp_path, "act", agents=["a"])
    assert lint.workflow_lead(tmp_path) == [
        f"{wf}: has 0 lead agents (); exactly one is required (docs/modules/ROOT/pages/development/workflows.adoc)"
    ]
    _worker(tmp_path, "a", "lead", "act")
    assert lint.workflow_lead(tmp_path) == []
    _worker(tmp_path, "b", "lead", "act")
    assert lint.workflow_lead(tmp_path) == [
        f"{wf}: has 2 lead agents (a, b); exactly one is required "
        "(docs/modules/ROOT/pages/development/workflows.adoc)"
    ]


def test_workflow_lead_counts_a_scheduled_agent_only_with_a_human_session(tmp_path):
    _wf(tmp_path, "act", agents=["s"])
    _worker(tmp_path, "s", "scheduled", "act", "- **Input:** schedule: daily.\n")
    assert lint.workflow_lead(tmp_path)[0].endswith(
        "has 0 lead agents (); exactly one is required "
        "(docs/modules/ROOT/pages/development/workflows.adoc)"
    )
    # sales-agent's form: the trigger list wraps onto a second line
    _worker(
        tmp_path,
        "s",
        "scheduled",
        "act",
        "- **Input:** schedule: daily, weekly; or a\n  human session.\n",
    )
    assert lint.workflow_lead(tmp_path) == []


def test_workflow_lead_must_be_named_in_the_top_level_activate(tmp_path):
    _wf(tmp_path, "act", variant_agents=["a"])
    _worker(tmp_path, "a", "lead", "act")
    assert lint.workflow_lead(tmp_path) == [
        "skills/act/assets/workflows/act.workflow.json: lead 'a' is not in its top-level activate.agents"
    ]


def test_lead_whose_primary_skill_hosts_no_workflow_is_flagged(tmp_path):
    (tmp_path / "skills" / "know").mkdir(parents=True)
    _worker(tmp_path, "a", "lead", "know")
    assert lint.workflow_lead(tmp_path) == [
        "agents/a.md: a lead agent's primary skill 'know' hosts no workflow "
        "(docs/modules/ROOT/pages/development/agent-template.adoc)"
    ]


def test_agent_persona_role_line_is_one_line(tmp_path):
    # D-1 says the body's FIRST LINE is the role line; `[^*]+` lets the role run across lines
    assert (
        _persona(
            tmp_path,
            "You are **Tolic the lawyer\n\n## Skills\nfoo**.",
            "Tolic the lawyer\n\n## Skills\nfoo",
        )
        != []
    )


def test_agent_persona_description_prefix_ends_on_a_word(tmp_path):
    # role 'lawyer' must not be satisfied by a description starting 'Tolic the lawyers...'
    assert _persona(
        tmp_path,
        "You are **Tolic the lawyer**. You draft.",
        "Tolic the lawyers' friend drafts. Use when due.",
    ) == ["agents/x.md: description must start with 'Tolic the lawyer'"]


def _raw_wf(root: Path, text: str):
    d = root / "skills" / "act" / "assets" / "workflows"
    d.mkdir(parents=True, exist_ok=True)
    (d / "act.workflow.json").write_text(text, encoding="utf-8")


@pytest.mark.parametrize("text", ["[]", json.dumps({"owner": "act", "activate": ["a"]})])
def test_workflow_lead_survives_a_workflow_of_the_wrong_shape(tmp_path, text):
    # valid JSON, wrong shape: the check must not crash the whole lint run
    _raw_wf(tmp_path, text)
    _worker(tmp_path, "a", "lead", "act")
    lint.workflow_lead(tmp_path)


def test_workflow_lead_activate_agents_is_a_list_not_a_substring(tmp_path):
    _raw_wf(tmp_path, json.dumps({"owner": "act", "activate": {"agents": "bad"}}))
    _worker(tmp_path, "a", "lead", "act")
    assert lint.workflow_lead(tmp_path) != []


def test_workflow_lead_unreadable_workflow_does_not_orphan_its_lead(tmp_path):
    # TC-16 reports the unreadable file; its lead must not also be called host-less
    _raw_wf(tmp_path, "{nope")
    _worker(tmp_path, "a", "lead", "act")
    assert lint.workflow_lead(tmp_path) == []


def test_workflow_lead_input_bullet_stops_at_the_next_bullet_or_heading(tmp_path):
    _wf(tmp_path, "act", agents=["s"])
    _agent(
        tmp_path,
        "s",
        {"name": "s", "description": "x", "type": "scheduled", "skills": ["act"]},
        "You are **S the s**.\n\n## Dispatch contract\n- **Input:** daily.\n- Output: z.\n\n"
        "### Notes\nNever open a human session.\n",
    )
    assert lint.workflow_lead(tmp_path)[0].endswith(
        "has 0 lead agents (); exactly one is required "
        "(docs/modules/ROOT/pages/development/workflows.adoc)"
    )


def test_workflow_lead_edges_that_hold(tmp_path):
    # pinned: human session only in Output is not a lead
    _wf(tmp_path, "act", agents=["s"])
    _worker(
        tmp_path,
        "s",
        "scheduled",
        "act",
        "- **Input:** daily.\n- **Output:** a human session note.\n",
    )
    assert len(lint.workflow_lead(tmp_path)) == 1
    # pinned: Input as the last bullet before `## Report`
    _agent(
        tmp_path,
        "s",
        {"name": "s", "description": "x", "type": "scheduled", "skills": ["act"]},
        "You are **S the s**.\n\n## Dispatch contract\n- **Output:** z.\n- **Input:** daily, or a\n"
        "  human session.\n\n## Report\nx\n",
    )
    assert lint.workflow_lead(tmp_path) == []
    # pinned: a second workflow with the same owner shares the one lead
    (tmp_path / "skills/act/assets/workflows/b.workflow.json").write_text(
        json.dumps({"owner": "act", "activate": {"agents": ["s"]}}), encoding="utf-8"
    )
    assert lint.workflow_lead(tmp_path) == []
    # pinned: primary skips namespaced and external skills
    (tmp_path / "agents" / "s.md").unlink()
    _agent(
        tmp_path,
        "s",
        {
            "name": "s",
            "description": "x",
            "type": "lead",
            "skills": ["superpowers:x", "stream-coding", "act"],
        },
        "b",
    )
    assert lint.workflow_lead(tmp_path) == []


def test_scheduled_human_session_agent_without_a_workflow_is_not_flagged(tmp_path):
    (tmp_path / "skills" / "know").mkdir(parents=True)
    _worker(tmp_path, "s", "scheduled", "know", "- **Input:** a human session.\n")
    assert lint.workflow_lead(tmp_path) == []


_CRITERIA_WF = "skills/act/assets/workflows/act.workflow.json"
_GOOD_CRITERIA = {"succeeds": "the evidence is there", "fails": "the evidence is missing"}


def _criteria_wf(root: Path, *phases: dict):
    _raw_wf(root, json.dumps({"owner": "act", "phases": list(phases)}))


def test_workflow_criteria_flags_a_phase_without_criteria(tmp_path):
    # test-strategy D-5; scenario "A default phase without criteria"
    _criteria_wf(tmp_path, {"id": "one", "criteria": _GOOD_CRITERIA}, {"id": "two"})
    assert lint.workflow_criteria(tmp_path) == [
        f"{_CRITERIA_WF}: phase 'two' needs criteria, an object with exactly the keys "
        f"'succeeds' and 'fails', each a non-empty string"
    ]


def test_workflow_criteria_accepts_well_formed_criteria(tmp_path):
    _criteria_wf(tmp_path, {"id": "one", "criteria": _GOOD_CRITERIA})
    assert lint.workflow_criteria(tmp_path) == []


@pytest.mark.parametrize(
    "criteria",
    [
        {"succeeds": "", "fails": "x"},
        {"succeeds": "x", "fails": "   "},
        {"succeeds": "x", "fails": 3},
        {"succeeds": "x"},
        {"succeeds": "x", "fails": "y", "extra": "z"},
        {"succeeds": "x", "other": "y"},
        "succeeds and fails",
        ["succeeds", "fails"],
        None,
    ],
)
def test_workflow_criteria_flags_malformed_criteria(tmp_path, criteria):
    _criteria_wf(tmp_path, {"id": "p", "criteria": criteria})
    out = lint.workflow_criteria(tmp_path)
    assert len(out) == 1
    assert out[0].startswith(f"{_CRITERIA_WF}: phase 'p' needs criteria")


@pytest.mark.parametrize("text", ["[]", "{nope", json.dumps({"phases": "x"})])
def test_workflow_criteria_skips_a_workflow_of_the_wrong_shape(tmp_path, text):
    # unreadable or wrong shape: the navigator reports it; the check says nothing and does not crash
    _raw_wf(tmp_path, text)
    assert lint.workflow_criteria(tmp_path) == []


def test_workflow_criteria_skips_non_object_phases_and_checks_the_rest(tmp_path):
    _raw_wf(tmp_path, json.dumps({"phases": ["x", None, {"id": "p", "criteria": {}}]}))
    out = lint.workflow_criteria(tmp_path)
    assert len(out) == 1
    assert out[0].startswith(f"{_CRITERIA_WF}: phase 'p' needs criteria")


@pytest.mark.parametrize(
    "rel", ["docs/navigator/x.workflow.json", ".claude/workflows/x.workflow.json"]
)
def test_workflow_criteria_ignores_files_that_are_not_default_workflows(tmp_path, rel):
    p = tmp_path / rel
    p.parent.mkdir(parents=True)
    p.write_text(json.dumps({"phases": [{"id": "p"}]}), encoding="utf-8")
    assert lint.workflow_criteria(tmp_path) == []


def test_agent_without_feature_is_flagged(tmp_path):
    assert _conforming(tmp_path, feature=False) == [
        "agents/x.md: no tests/features/agents/x.feature"
    ]


def test_agent_feature_without_outline_is_flagged(tmp_path):
    _agent(tmp_path, "x", _good_fm(), _GOOD_BODY)
    _feature(tmp_path, "x", ["cosmic-python"], outline=False)
    assert lint.agent_conformance(tmp_path) == [
        "tests/features/agents/x.feature has no Scenario Outline with Examples"
    ]


def test_agent_feature_missing_skill_is_flagged(tmp_path):
    # TC-06: a skill whose name is a prefix of a named one does not count (backtick-delimited)
    _agent(tmp_path, "x", {**_good_fm(), "skills": ["cosmic-python", "clarity-gate"]}, _GOOD_BODY)
    _feature(tmp_path, "x", ["cosmic-python", "clarity-gate-lite"])
    assert lint.agent_conformance(tmp_path) == [
        "tests/features/agents/x.feature Background does not name skill 'clarity-gate'"
    ]


def test_agent_primary_skill_in_other_bundle_is_flagged(tmp_path):
    # TC-07: the namespaced first skill is skipped; the primary skill is meaningfy-code-review
    _agent(
        tmp_path,
        "code-reviewer",
        {**_good_fm("code-reviewer"), "skills": ["superpowers:x", "meaningfy-code-review"]},
    )
    _bundles(
        tmp_path,
        [
            {"name": "b1", "skills": ["cosmic-python"], "agents": ["code-reviewer"]},
            {"name": "b2", "skills": ["meaningfy-code-review"]},
        ],
    )
    assert lint.agent_bundle_membership(tmp_path) == [
        "agent 'code-reviewer' is in bundle 'b1' but its primary skill 'meaningfy-code-review' is not"
    ]


def test_agent_preloading_no_local_skill_passes(tmp_path):
    # delivery-process-and-tools D-25: no local skill, no primary skill to place
    _agent(tmp_path, "x", {**_good_fm(), "skills": ["superpowers:test-driven-development"]})
    _bundles(tmp_path, [{"name": "b1", "agents": ["x"]}])
    assert lint.agent_bundle_membership(tmp_path) == []


def test_agent_with_external_and_namespaced_skills_only_passes(tmp_path):
    _agent(tmp_path, "x", {**_good_fm(), "skills": ["stream-coding", "superpowers:x"]})
    _bundles(tmp_path, [{"name": "b1", "agents": ["x"]}])
    assert lint.agent_bundle_membership(tmp_path) == []


# ------------------------------------------------ review-implementation fixes (F-2…F-4)
def test_agent_unparsable_frontmatter_is_reported(tmp_path):
    # F-3: error-matrix row — the file is reported and skipped
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "x.md").write_text("---\nname: [unclosed\n---\nbody\n", encoding="utf-8")
    errs = lint.agent_conformance(tmp_path)
    assert len(errs) == 1
    assert errs[0].startswith("agents/x.md: frontmatter is rejected (")


def test_agent_pinned_model_is_left_to_bundle_gates(tmp_path):
    # F-3: the alias check is the sibling's (bundle_gen.agent_frontmatter via bundle_gates); not twice
    assert _conforming(tmp_path, {"model": "claude-opus-4-8"}) == []


def test_agent_fenced_heading_does_not_end_the_contract(tmp_path):
    # F-4: a `## ` line inside a fenced block is not a section boundary
    body = _GOOD_BODY.replace("- **Output:**", "```\n## not a heading\n```\n- **Output:**")
    assert _conforming(tmp_path, body=body) == []


def test_agent_contract_labels_out_of_order_are_flagged(tmp_path):
    # F-4: the template's "in this order" is checked
    body = _GOOD_BODY.replace(
        "- **Input:** a task.\n- **Output:** a report.",
        "- **Output:** a report.\n- **Input:** a task.",
    )
    assert _conforming(tmp_path, body=body) == [
        "agents/x.md: dispatch contract labels are not in the order Input, Output, Side effects, Refuses"
    ]


def test_agent_feature_skill_named_outside_background_is_flagged(tmp_path):
    # F-4: only the Background's installed-with-skills line counts
    _conforming(tmp_path)
    f = tmp_path / "tests" / "features" / "agents" / "x.feature"
    text = f.read_text(encoding="utf-8").replace("`cosmic-python`", "`other`")
    f.write_text(
        text + "\n  Scenario: aside\n    Given installed with skills `cosmic-python`\n",
        encoding="utf-8",
    )
    assert lint.agent_conformance(tmp_path) == [
        "tests/features/agents/x.feature Background does not name skill 'cosmic-python'"
    ]


def _skill_fm(root: Path, name: str, fm: dict, body: str = "## Boundary & Related Skills\n\nx"):
    d = root / "skills" / name
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(
        f"---\n{yaml.safe_dump(fm, sort_keys=False)}---\n\n{body}\n", encoding="utf-8"
    )


def test_top_level_version_is_rejected(tmp_path):
    _skill_fm(tmp_path, "s", {"name": "s", "description": "x", "version": "1.0.0"})
    assert any("'version'" in e for e in lint.frontmatter_keys(tmp_path))


def test_non_string_metadata_is_rejected(tmp_path):
    _skill_fm(tmp_path, "s", {"name": "s", "description": "x", "metadata": {"version": 1}})
    assert any("string values" in e for e in lint.frontmatter_keys(tmp_path))


def test_claude_only_and_metadata_version_pass(tmp_path):
    _skill_fm(
        tmp_path,
        "s",
        {
            "name": "s",
            "description": "x",
            "argument-hint": "<x>",
            "disable-model-invocation": True,
            "metadata": {"version": "1.0.0"},
        },
    )
    assert lint.frontmatter_keys(tmp_path) == []


def test_description_over_1024_is_rejected(tmp_path):
    _skill_fm(tmp_path, "s", {"name": "s", "description": "x" * 1025})
    assert lint.description_too_long(tmp_path)
    assert lint.description_too_long(tmp_path, 1025) == []


def test_description_with_angle_brackets_is_rejected(tmp_path):
    _skill_fm(tmp_path, "s", {"name": "s", "description": "resume <project>"})
    assert lint.description_angle_brackets(tmp_path)


def test_method_checks_run_on_a_minimal_tree(tmp_path):
    # skill-crafting-method H-6: the method checks hold in any repo with only skills/.
    assert all(c in lint.ALL_CHECKS for c in lint.METHOD_CHECKS)
    _skill_fm(tmp_path, "foo", {"name": "foo", "description": "Use this skill when testing."})
    assert [e for c in lint.METHOD_CHECKS for e in c(tmp_path)] == []


# --------------------------------------------------- catalogue model (define-catalogue-model)
_VOCAB = {"facets": {"purpose": {"writing": "x"}, "posture": {"reusable": "x", "precise": "x"}}}


def _facets_repo(tmp_path, skill_meta, agent_meta=None):
    (tmp_path / "facets.yaml").write_text(yaml.safe_dump(_VOCAB), encoding="utf-8")
    _skill_fm(tmp_path, "s", {"name": "s", "description": "x", "metadata": skill_meta})
    if agent_meta is not None:
        _agent(tmp_path, "a", {"name": "a", "description": "x", "metadata": agent_meta})


def test_missing_facet_is_flagged(tmp_path):
    _facets_repo(tmp_path, {"purpose": "writing"})
    assert any("metadata.posture" in e for e in lint.facets_declared(tmp_path))


def test_list_facet_value_is_flagged(tmp_path):
    _facets_repo(tmp_path, {"purpose": ["writing"], "posture": "reusable"})
    assert any("'purpose'" in e for e in lint.facets_declared(tmp_path))


def test_unknown_facet_value_is_flagged(tmp_path):
    _facets_repo(tmp_path, {"purpose": "selling", "posture": "reusable"})
    assert any("allowed: writing" in e for e in lint.facets_declared(tmp_path))


def test_agent_without_facets_is_flagged(tmp_path):
    _facets_repo(tmp_path, {"purpose": "writing", "posture": "reusable"}, agent_meta={})
    errs = lint.facets_declared(tmp_path)
    assert errs
    assert all(e.startswith("agents/a") for e in errs)


def _req_repo(tmp_path, bundles, delegations):
    """bundles: {name: (skills, requires)}; delegations: {skill: [delegated skills]}."""
    doc = {"name": "m", "owner": {"name": "o", "email": "o@x"}, "description": "d", "bundles": []}
    for name, (skills, req) in bundles.items():
        b = {"name": name, "description": "d", "audience": "all", "skills": skills, "agents": []}
        if req:
            b["requires"] = req
        doc["bundles"].append(b)
        for s in skills:
            dels = " ".join(f"`{d}`" for d in delegations.get(s, []))
            _skill_fm(
                tmp_path,
                s,
                {"name": s, "description": "x"},
                body=f"## Boundary & Related Skills\n\n**Delegates:** {dels or 'nothing'}.\n",
            )
    (tmp_path / "bundles.yaml").write_text(yaml.safe_dump(doc), encoding="utf-8")


def test_undeclared_cross_bundle_edge_is_flagged(tmp_path):
    _req_repo(
        tmp_path,
        {"meaningfy-core": (["c"], []), "cons": (["e"], []), "build": (["p"], [])},
        {"e": ["p"]},
    )
    assert any("does not require 'build'" in e for e in lint.bundle_requirements(tmp_path))


def test_declared_edge_passes(tmp_path):
    _req_repo(
        tmp_path,
        {"meaningfy-core": (["c"], []), "cons": (["e"], ["build"]), "build": (["p"], [])},
        {"e": ["p"], "p": ["c"]},
    )
    assert lint.bundle_requirements(tmp_path) == []


def test_requirement_cycle_is_flagged(tmp_path):
    _req_repo(
        tmp_path, {"meaningfy-core": (["c"], []), "a": (["x"], ["b"]), "b": (["y"], ["a"])}, {}
    )
    assert any("cycle" in e for e in lint.bundle_requirements(tmp_path))


def test_core_requiring_a_bundle_is_flagged(tmp_path):
    _req_repo(tmp_path, {"meaningfy-core": (["c"], ["b"]), "b": (["y"], [])}, {})
    assert any("must require nothing" in e for e in lint.bundle_requirements(tmp_path))


def test_core_skill_delegating_outward_is_flagged(tmp_path):
    _req_repo(tmp_path, {"meaningfy-core": (["c"], []), "b": (["y"], [])}, {"c": ["y"]})
    assert any("requires nothing" in e for e in lint.bundle_requirements(tmp_path))


def test_unknown_required_bundle_is_flagged(tmp_path):
    _req_repo(tmp_path, {"meaningfy-core": (["c"], []), "b": (["y"], ["ghost"])}, {})
    assert any("unknown bundle 'ghost'" in e for e in lint.bundle_requirements(tmp_path))


_REGISTER = "docs/modules/ROOT/pages/development/index.adoc"


def _register(tmp_path, rows):
    views = "".join(
        f"| `+{r}+`\n| hand-written\n| `bundles.yaml`\n| `make x`\n\n"
        if r.endswith("/**")
        else f"| `{r}`\n| hand-written\n| `bundles.yaml`\n| `make x`\n\n"
        for r in rows
    )
    _page(
        tmp_path,
        _REGISTER,
        f"= M\n\n== 8. Where things live\n\n|===\n| View | Kind | Source or topic "
        f"| Rendered by\n\n{views}|===\n\n== 9. Done\n",
    )


@pytest.mark.parametrize("name", ["new-guide.adoc", "new-guide.md"])
def test_unregistered_doc_is_flagged(tmp_path, name):
    _register(tmp_path, [_REGISTER])
    (tmp_path / "docs" / name).write_text("x", encoding="utf-8")
    assert lint.doc_register_complete(tmp_path) == [
        f"docs/{name}: not in the documentation register ({_REGISTER} §8)"
    ]


def test_a_docs_page_under_bundles_is_not_skipped(tmp_path):
    """The generated `bundles/` tree is skipped; the bundle pages of the docs are not (#961)."""
    _register(tmp_path, [_REGISTER])
    page = "docs/modules/ROOT/pages/bundles/x/index.adoc"
    _page(tmp_path, page, "x")
    assert lint.doc_register_complete(tmp_path) == [
        f"{page}: not in the documentation register ({_REGISTER} §8)"
    ]


def test_folder_prefix_covers_nested_docs(tmp_path):
    _register(tmp_path, [_REGISTER, "docs/ai-sales/**"])
    _page(tmp_path, "docs/ai-sales/x/y.adoc", "x")
    assert lint.doc_register_complete(tmp_path) == []


def test_register_takes_views_from_the_first_column_only(tmp_path):
    # `bundles.yaml` in the source column is not a view
    _register(tmp_path, [_REGISTER])
    assert lint._register_views(tmp_path) == [_REGISTER]


# ------------------------------------------- use-case catalogue (restructure-and-evaluate D-14)
_UC = {
    "id": "UC-W1",
    "title": "Vault work",
    "primary_actor": "the owner",
    "trigger": "t",
    "success_guarantee": "g",
    "area": "personal",
    "served_by": {"agents": [], "skills": ["s"]},
    "status": "covered",
}


_UC_SPEC = "architecture/use-cases/vault-work/spec.md"
_UC_FACTS = "architecture/use-cases/vault-work/catalogue.yaml"


def _uc_spec(fm):
    """The use case form: the facts the lint reads from the body (D-8)."""
    out = [f"# {fm['id']} {fm['title']}", "## Purpose"]
    if "trigger" in fm:
        out.append(f"**Trigger:** {fm['trigger']}")
    out += [f"**{h}:**\n\nx" for h in lint.USE_CASE_SECTIONS]
    out += ["## Requirements", f"### Requirement: {fm['id']} {fm['title']}"]
    if "success_guarantee" in fm:
        out.append(f"The catalogue SHALL ensure that {fm['success_guarantee']}.")
    actor = f"**Primary actor:** {fm['primary_actor']} · " if "primary_actor" in fm else ""
    out.append(f"**Level:** White · {actor}**Scope:** x")
    out += [
        f"#### Scenario: {fm['id']}.MS Main success\n- **GIVEN** p\n- **WHEN** 1. s\n- **THEN** g",
        f"#### Scenario: {fm['id']}.E1a e\n- **WHEN** e\n- **THEN** h\n- **AND** minimal guarantee",
    ]
    return "\n\n".join(out) + "\n"


def _uc_repo(tmp_path, fm, folder="vault-work", spec=None):
    (tmp_path / "facets.yaml").write_text(
        yaml.safe_dump({"facets": {"area": {"personal": "x"}}}), encoding="utf-8"
    )
    if not (tmp_path / "skills" / "s").exists():
        _skill_fm(tmp_path, "s", {"name": "s", "description": "x"})
    home = tmp_path / "architecture" / "use-cases" / folder
    home.mkdir(parents=True, exist_ok=True)
    (home / "spec.md").write_text(_uc_spec(fm) if spec is None else spec, encoding="utf-8")
    (home / "catalogue.yaml").write_text(
        yaml.safe_dump(
            {k: v for k, v in fm.items() if k in ("area", "served_by", "status", "change")}
        ),
        encoding="utf-8",
    )


def test_valid_use_case_passes(tmp_path):
    _uc_repo(tmp_path, _UC)
    assert lint.use_case_catalogue(tmp_path) == []


def test_use_case_unknown_area_is_flagged(tmp_path):
    _uc_repo(tmp_path, {**_UC, "area": "selling"})
    assert any("area 'selling'" in e for e in lint.use_case_catalogue(tmp_path))


@pytest.mark.parametrize(
    "field, where",
    [
        ("primary_actor", _UC_SPEC),
        ("trigger", _UC_SPEC),
        ("success_guarantee", _UC_SPEC),
        ("area", _UC_FACTS),
        ("served_by", _UC_FACTS),
        ("status", _UC_FACTS),
    ],
)
def test_use_case_missing_field_is_flagged(tmp_path, field, where):
    _uc_repo(tmp_path, {k: v for k, v in _UC.items() if k != field})
    assert lint.use_case_catalogue(tmp_path) == [f"{where}: missing '{field}'"]


@pytest.mark.parametrize(
    "old, new, field",
    [
        (" · **Scope:** x", "", "primary_actor"),
        ("**Primary actor:** the owner ·", "**Primary actor:** ·", "primary_actor"),
        ("**Trigger:** t\n", "**Trigger:**\n", "trigger"),
        ("SHALL ensure that g", "SHALL give g", "success_guarantee"),
        ("\n\n**Level:**", "\n\nMore.\n\n**Scope:**", "success_guarantee"),
    ],
)
def test_use_case_the_generator_cannot_read_is_flagged(tmp_path, old, new, field):
    """The lint and the generator read spec.md by the same patterns (#961)."""
    spec = _uc_spec(_UC)
    assert old in spec
    _uc_repo(tmp_path, _UC, spec=spec.replace(old, new))
    with pytest.raises(ValueError, match=field):
        skill_inventory.collect_use_cases(tmp_path)
    assert f"{_UC_SPEC}: missing '{field}'" in lint.use_case_catalogue(tmp_path)


def test_use_case_without_its_title_line_is_flagged(tmp_path):
    _uc_repo(tmp_path, _UC, spec=_uc_spec(_UC).replace("# UC-W1 Vault work\n", "# Vault work\n", 1))
    assert lint.use_case_catalogue(tmp_path) == [
        f"{_UC_SPEC}: missing 'id'",
        f"{_UC_SPEC}: missing 'title'",
    ]


@pytest.mark.parametrize("folder", ["vault-work", "vault-work-use-case"])
def test_use_case_folder_named_after_the_title_passes(tmp_path, folder):
    _uc_repo(tmp_path, _UC, folder=folder)
    if folder != "vault-work":  # the suffix is for a name that is already a capability (D-7)
        (tmp_path / "openspec/specs/vault-work").mkdir(parents=True)
    assert lint.use_case_catalogue(tmp_path) == []


def test_use_case_suffix_without_a_clash_is_flagged(tmp_path):
    _uc_repo(tmp_path, _UC, folder="vault-work-use-case")
    assert lint.use_case_catalogue(tmp_path) == [
        "architecture/use-cases/vault-work-use-case/spec.md: suffix '-use-case' without a capability "
        "'openspec/specs/vault-work'"
    ]


def test_use_case_folder_must_match_title(tmp_path):
    _uc_repo(tmp_path, _UC, folder="vault")
    assert lint.use_case_catalogue(tmp_path) == [
        "architecture/use-cases/vault/spec.md: folder does not match the title 'Vault work'"
    ]


def test_use_case_duplicate_id_is_flagged(tmp_path):
    _uc_repo(tmp_path, _UC)
    _uc_repo(tmp_path, _UC, folder="vault-work-use-case")
    assert any("duplicate id" in e for e in lint.use_case_catalogue(tmp_path))


@pytest.mark.parametrize("name", ["spec.md", "catalogue.yaml"])
def test_use_case_folder_needs_both_files(tmp_path, name):
    _uc_repo(tmp_path, _UC)
    (tmp_path / "architecture" / "use-cases" / "vault-work" / name).unlink()
    assert lint.use_case_catalogue(tmp_path) == [f"architecture/use-cases/vault-work: no {name}"]


@pytest.mark.parametrize("text", ["a: [", "- a\n"])
def test_use_case_unreadable_catalogue_is_flagged(tmp_path, text):
    _uc_repo(tmp_path, _UC)
    (tmp_path / _UC_FACTS).write_text(text, encoding="utf-8")
    assert lint.use_case_catalogue(tmp_path) == [f"{_UC_FACTS}: not a YAML mapping"]


def test_use_case_unknown_served_by_name_is_flagged(tmp_path):
    _uc_repo(tmp_path, {**_UC, "served_by": {"agents": ["ghost"], "skills": ["nope"]}})
    errs = lint.use_case_catalogue(tmp_path)
    assert any("agent 'ghost'" in e for e in errs)
    assert any("skill 'nope'" in e for e in errs)


def test_use_case_bad_status_is_flagged(tmp_path):
    _uc_repo(tmp_path, {**_UC, "status": "done"})
    assert any("status 'done'" in e for e in lint.use_case_catalogue(tmp_path))


@pytest.mark.parametrize(
    "cut, message",
    [
        ("**Evidence:**", "no '**Evidence:**' block"),
        ("**Brief Description:**", "no '**Brief Description:**' block"),
        ("- **GIVEN** p", "no Preconditions (GIVEN)"),
        (".MS Main success", "no Main Success Scenario (.MS)"),
        (".E1a e", "no Extensions (.E)"),
        (
            "- **AND** minimal guarantee",
            "no Minimal Guarantees (AND under an extension's THEN) in UC-W1.E1a",
        ),
    ],
)
def test_use_case_missing_a_template_section_is_flagged(tmp_path, cut, message):
    _uc_repo(tmp_path, _UC, spec=_uc_spec(_UC).replace(cut, ""))
    assert f"{_UC_SPEC}: {message}" in lint.use_case_catalogue(tmp_path)


def test_every_extension_repeats_the_minimal_guarantees(tmp_path):
    second = "#### Scenario: UC-W1.E2a f\n- **WHEN** f\n- **THEN** h\n"
    _uc_repo(tmp_path, _UC, spec=_uc_spec(_UC) + "\n" + second)
    assert lint.use_case_catalogue(tmp_path) == [
        f"{_UC_SPEC}: no Minimal Guarantees (AND under an extension's THEN) in UC-W1.E2a"
    ]


def test_use_case_catalogue_must_not_repeat_a_spec_fact(tmp_path):
    _uc_repo(tmp_path, _UC)
    facts = tmp_path / _UC_FACTS
    facts.write_text(facts.read_text(encoding="utf-8") + "trigger: t\n", encoding="utf-8")
    assert lint.use_case_catalogue(tmp_path) == [f"{_UC_FACTS}: 'trigger' belongs in spec.md only"]


# -------------------------------------------------- use-case coverage (rebundle-by-activity D-2)
def test_skill_serving_no_use_case_is_flagged(tmp_path):
    _uc_repo(tmp_path, _UC)
    _skill_fm(tmp_path, "orphan", {"name": "orphan", "description": "x"})
    assert lint.use_case_coverage(tmp_path) == [
        "skills/orphan: serves no use case (add it to a use case's served_by)"
    ]


def test_agent_serving_no_use_case_is_flagged(tmp_path):
    _uc_repo(tmp_path, _UC)
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "lonely.md").write_text("x", encoding="utf-8")
    assert lint.use_case_coverage(tmp_path) == [
        "agents/lonely: serves no use case (add it to a use case's served_by)"
    ]


def test_coverage_is_silent_without_use_cases(tmp_path):
    _skill_fm(tmp_path, "orphan", {"name": "orphan", "description": "x"})
    assert lint.use_case_coverage(tmp_path) == []


# --------------------------------------- use-case changes on the register (rebundle-by-activity D-12)
_ROADMAP = "openspec/roadmap.yaml"


def _roadmap(tmp_path, epics=("add-visual-design",), issues=()):
    _page(
        tmp_path,
        _ROADMAP,
        yaml.safe_dump(
            {
                "initiatives": [
                    {"id": "features", "epics": [{"id": e, "starts_after": []} for e in epics]}
                ],
                "issues": [{"id": i} for i in issues],
            }
        ),
    )


def test_partial_use_case_with_change_not_in_the_roadmap_is_flagged(tmp_path):
    _uc_repo(tmp_path, {**_UC, "status": "partial", "change": "add-ghost"})
    _roadmap(tmp_path)
    assert lint.use_case_changes_registered(tmp_path) == [
        f"{_UC_FACTS}: change 'add-ghost' is not in {_ROADMAP}"
    ]


def test_partial_use_case_without_change_is_flagged(tmp_path):
    _uc_repo(tmp_path, {**_UC, "status": "partial"})
    _roadmap(tmp_path)
    assert lint.use_case_changes_registered(tmp_path) == [
        f"{_UC_FACTS}: status 'partial' needs a change listed in {_ROADMAP}"
    ]


@pytest.mark.parametrize(
    "listed", [{"epics": ("add-visual-design",)}, {"epics": (), "issues": ("add-visual-design",)}]
)
def test_change_listed_as_epic_or_issue_and_covered_use_case_pass(tmp_path, listed):
    _uc_repo(tmp_path, {**_UC, "status": "missing", "change": "add-visual-design"})
    _uc_repo(tmp_path, {**_UC, "id": "UC-W2", "title": "Covered"}, folder="covered")
    _roadmap(tmp_path, **listed)
    assert lint.use_case_changes_registered(tmp_path) == []


def test_changes_check_is_silent_without_the_register(tmp_path):
    _uc_repo(tmp_path, {**_UC, "status": "missing"})
    assert lint.use_case_changes_registered(tmp_path) == []


# ------------------------------------------------ foundation skills (restructure-and-evaluate D-15)
def test_link_into_another_skill_is_flagged(tmp_path):
    _skill_fm(tmp_path, "b", {"name": "b", "description": "x"})
    (tmp_path / "skills" / "b" / "references").mkdir()
    (tmp_path / "skills" / "b" / "references" / "r.md").write_text("x", encoding="utf-8")
    _skill_fm(
        tmp_path, "a", {"name": "a", "description": "x"}, body="See [r](../b/references/r.md#top)."
    )
    errs = lint.cross_skill_paths(tmp_path)
    assert len(errs) == 1
    assert "skills/a/SKILL.md" in errs[0]
    assert "'b'" in errs[0]


def test_link_inside_own_skill_and_web_links_pass(tmp_path):
    _skill_fm(
        tmp_path,
        "a",
        {"name": "a", "description": "x"},
        body="[r](references/r.md) [w](https://x.org/skills/b/r.md)",
    )
    assert lint.cross_skill_paths(tmp_path) == []


def test_link_out_of_the_skill_folder_is_flagged(tmp_path):
    # An installed skill has only its own folder (rebundle-by-activity D-13).
    _skill_fm(tmp_path, "a", {"name": "a", "description": "x"}, body="[m](../../docs/m.md)")
    assert lint.cross_skill_paths(tmp_path) == [
        "skills/a/SKILL.md: links outside its skill folder (../../docs/m.md); "
        "state the fact or name the owning skill"
    ]


# --------------------------------------------- top-level folders (rebundle-by-activity D-13)
def test_unknown_top_level_folder_is_flagged(tmp_path):
    for d in ("skills", "docs", "spine", ".venv", "bundles"):
        (tmp_path / d).mkdir()
    assert lint.top_level_folders(tmp_path) == [
        "spine/: not an allowed top-level folder (allowed: skills, agents, mods, openspec, "
        "docs, tools, tests, quality, architecture, .github, .claude-plugin)"
    ]


def test_mods_top_level_folder_is_allowed(tmp_path):
    (tmp_path / "mods" / "navigator").mkdir(parents=True)
    (tmp_path / "node_modules").mkdir()
    assert lint.top_level_folders(tmp_path) == []


# ------------------------------------------ external dependency register (rebundle-by-activity D-7)
_DEP = {
    "name": "obsidian-skills",
    "kind": "plugin",
    "source": "kepano/obsidian-skills",
    "pin": "unpinned: marketplace head",
    "provenance": "MIT, not reviewed",
    "used_by": "vault-*",
    "claude_install": "x",
}


def _deps(tmp_path, *entries):
    (tmp_path / "dependencies.yaml").write_text(yaml.safe_dump(list(entries)), encoding="utf-8")
    return lint.dependencies_register(tmp_path)


def test_valid_dependency_passes(tmp_path):
    assert _deps(tmp_path, _DEP) == []


def test_dependency_unknown_kind_is_flagged(tmp_path):
    errs = _deps(tmp_path, {**_DEP, "kind": "library"})
    assert errs
    assert errs[0].startswith("dependencies.yaml: 'obsidian-skills' kind 'library'; allowed: ")


def test_dependency_missing_pin_is_flagged(tmp_path):
    assert _deps(tmp_path, {k: v for k, v in _DEP.items() if k != "pin"}) == [
        "dependencies.yaml: 'obsidian-skills' missing 'pin'"
    ]


def test_dependency_without_claude_install_is_flagged(tmp_path):
    assert _deps(tmp_path, {k: v for k, v in _DEP.items() if k != "claude_install"}) == [
        "dependencies.yaml: 'obsidian-skills' missing 'claude_install'"
    ]


def test_dependency_unknown_key_is_flagged(tmp_path):
    assert _deps(tmp_path, {**_DEP, "licence": "MIT"}) == [
        "dependencies.yaml: 'obsidian-skills' unknown key 'licence'"
    ]


def test_register_check_is_silent_without_the_file(tmp_path):
    assert lint.dependencies_register(tmp_path) == []


# --- the optional `skills:` list (navigator DD-28)
def _deps_text(tmp_path, text):
    (tmp_path / "dependencies.yaml").write_text(text, encoding="utf-8")
    return lint.dependencies_register(tmp_path)


def _dep_yaml(name, skills_line):
    fields = "".join(f"  {k}: {v!r}\n" for k, v in _DEP.items() if k != "name")
    return f"- name: {name}\n{fields}  {skills_line}\n"


def test_dependency_inline_skills_list_passes(tmp_path):
    assert _deps_text(tmp_path, _dep_yaml("a", "skills: [brainstorming, writing-plans]")) == []


def test_dependency_skill_name_not_kebab_is_flagged(tmp_path):
    assert _deps_text(tmp_path, _dep_yaml("a", "skills: [Writing_Plans]")) == [
        "dependencies.yaml: 'a' skill name 'Writing_Plans' is not kebab-case"
    ]


def test_dependency_skill_name_in_two_entries_is_flagged(tmp_path):
    text = _dep_yaml("a", "skills: [brainstorming]") + _dep_yaml("b", "skills: [brainstorming]")
    assert _deps_text(tmp_path, text) == [
        "dependencies.yaml: 'b' skill 'brainstorming' is already listed by 'a'"
    ]


def test_dependency_skill_shadowing_a_skills_dir_is_flagged(tmp_path):
    (tmp_path / "skills" / "guardrails").mkdir(parents=True)
    assert _deps_text(tmp_path, _dep_yaml("a", "skills: [guardrails]")) == [
        "dependencies.yaml: 'a' skill 'guardrails' is a skills/ directory of this catalogue"
    ]


def test_dependency_block_skills_list_is_flagged(tmp_path):
    text = _dep_yaml("a", "skills:\n    - brainstorming")
    assert _deps_text(tmp_path, text) == [
        "dependencies.yaml: line 8: 'skills:' must be an inline list of bare names, `skills: [a, b]`"
    ]


def test_dependency_skills_not_a_list_is_flagged(tmp_path):
    assert _deps_text(tmp_path, _dep_yaml("a", "skills: brainstorming")) == [
        "dependencies.yaml: 'a' 'skills' must be a list",
        "dependencies.yaml: line 8: 'skills:' must be an inline list of bare names, `skills: [a, b]`",
    ]


@pytest.mark.parametrize("name", ["mods2", "Mods", "mod", "node_modules2", "module"])
def test_near_miss_of_mods_or_node_modules_is_flagged(tmp_path, name):
    (tmp_path / name).mkdir()
    assert [m.split("/:")[0] for m in lint.top_level_folders(tmp_path)] == [name]


def test_mods_and_node_modules_as_plain_files_are_not_folders(tmp_path):
    (tmp_path / "mods").write_text("x", encoding="utf-8")
    (tmp_path / "node_modules").write_text("x", encoding="utf-8")
    assert lint.top_level_folders(tmp_path) == []


def test_mods_as_a_symlink_to_a_folder_is_allowed_and_nested_node_modules_is_not_checked(tmp_path):
    (tmp_path / "real").mkdir()
    (tmp_path / "mods").symlink_to("real")
    assert [m.split("/:")[0] for m in lint.top_level_folders(tmp_path)] == [
        "real"
    ]  # only the target, by name
    (tmp_path / "skills" / "node_modules").mkdir(parents=True)
    assert all(not m.startswith("skills") for m in lint.top_level_folders(tmp_path))


def test_hidden_mods_folder_is_skipped_like_any_hidden_folder(tmp_path):
    (tmp_path / ".mods").mkdir()
    assert lint.top_level_folders(tmp_path) == []


# ------------------------------------------- the Quality check type (harden-checks-and-tests D-1, TC-01, TC-02)
def _quality(root: Path, files: dict[str, str]):
    for rel, text in files.items():
        p = root / "quality" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


def test_quality_top_level_folder_is_allowed(tmp_path):
    (tmp_path / "quality").mkdir()
    assert lint.top_level_folders(tmp_path) == []


def test_quality_as_a_file_is_not_a_folder(tmp_path):
    (tmp_path / "quality").write_text("x", encoding="utf-8")
    assert lint.top_level_folders(tmp_path) == []


def test_capitalised_quality_folder_is_flagged(tmp_path):
    (tmp_path / "Quality").mkdir()
    assert [m.split("/:")[0] for m in lint.top_level_folders(tmp_path)] == ["Quality"]


def test_quality_files_are_silent_without_the_folder(tmp_path):
    assert lint.quality_files(tmp_path) == []


def test_quality_files_flags_a_markdown_note_and_names_it(tmp_path):
    _quality(tmp_path, {"README.md": "", "semgrep/notes.md": "x"})
    assert [m.split(":")[0] for m in lint.quality_files(tmp_path)] == ["quality/semgrep/notes.md"]


def test_quality_files_passes_the_root_readme_and_named_rules(tmp_path):
    _quality(
        tmp_path,
        {
            "README.md": "| `semgrep/rules/mfy-a.yaml` |",
            "semgrep/rules/mfy-a.yaml": "",
            "semgrep/rules/mfy-a.py": "",
            "semgrep/external.json": "{}",
            "ls-lint/python-project.yml": "",
            "checkmake/python-project.ini": "",
        },
    )
    (tmp_path / "quality" / "README.md").write_text(
        "`semgrep/external.json` `ls-lint/python-project.yml` `checkmake/python-project.ini` "
        "`semgrep/rules/mfy-a.yaml`",
        encoding="utf-8",
    )
    assert lint.quality_files(tmp_path) == []


def test_quality_files_flags_a_nested_readme(tmp_path):
    _quality(tmp_path, {"README.md": "", "semgrep/README.md": ""})
    assert [m.split(":")[0] for m in lint.quality_files(tmp_path)] == ["quality/semgrep/README.md"]


def test_quality_files_flags_a_py_with_no_rule_of_its_name(tmp_path):
    _quality(
        tmp_path,
        {
            "README.md": "`semgrep/rules/mfy-a.yaml`",
            "semgrep/rules/mfy-a.yaml": "",
            "semgrep/rules/mfy-b.py": "",
        },
    )
    assert [m.split(":")[0] for m in lint.quality_files(tmp_path)] == [
        "quality/semgrep/rules/mfy-b.py"
    ]


def test_quality_files_skips_pycache(tmp_path):
    _quality(
        tmp_path,
        {
            "README.md": "",
            "semgrep/rules/__pycache__/x.pyc": "",
            "semgrep/rules/__pycache__/x.py": "",
        },
    )
    assert lint.quality_files(tmp_path) == []


def test_quality_files_flags_a_rule_the_readme_does_not_name(tmp_path):
    _quality(tmp_path, {"README.md": "nothing here", "semgrep/rules/mfy-a.yaml": ""})
    assert [m.split(":")[0] for m in lint.quality_files(tmp_path)] == [
        "quality/semgrep/rules/mfy-a.yaml"
    ]


def test_quality_files_does_not_take_a_bare_file_name_as_naming_the_path(tmp_path):
    _quality(
        tmp_path,
        {"README.md": "`mfy-a.yaml` and semgrep/rules/mfy-a.yaml", "semgrep/rules/mfy-a.yaml": ""},
    )
    assert [m.split(":")[0] for m in lint.quality_files(tmp_path)] == [
        "quality/semgrep/rules/mfy-a.yaml"
    ]


def test_quality_files_flags_a_yml_rule_under_semgrep(tmp_path):
    _quality(tmp_path, {"README.md": "`semgrep/rules/mfy-a.yml`", "semgrep/rules/mfy-a.yml": ""})
    assert [m.split(":")[0] for m in lint.quality_files(tmp_path)] == [
        "quality/semgrep/rules/mfy-a.yml"
    ]


def test_quality_files_flags_an_unreadable_readme_instead_of_crashing(tmp_path):
    _quality(tmp_path, {"semgrep/rules/mfy-a.yaml": ""})
    (tmp_path / "quality" / "README.md").write_bytes(b"\xff\xfe\x00")
    assert any("README.md" in m and "cannot be read" in m for m in lint.quality_files(tmp_path))


def test_quality_files_flags_a_readme_that_is_a_directory(tmp_path):
    (tmp_path / "quality" / "README.md").mkdir(parents=True)
    assert any("README.md" in m and "cannot be read" in m for m in lint.quality_files(tmp_path))


def test_quality_files_flags_a_missing_readme_with_rules(tmp_path):
    _quality(tmp_path, {"semgrep/rules/mfy-a.yaml": ""})
    assert [m.split(":")[0] for m in lint.quality_files(tmp_path)] == [
        "quality/semgrep/rules/mfy-a.yaml"
    ]


def test_quality_files_flags_an_unknown_extension(tmp_path):
    _quality(tmp_path, {"README.md": "", "semgrep/run.sh": ""})
    assert [m.split(":")[0] for m in lint.quality_files(tmp_path)] == ["quality/semgrep/run.sh"]


# --------------------------------------------------- lean skill standard (lean-skills D-3..D-5)
_GOOD = "Read `references/x.md` when writing an alert rule: it adds the severity table."


def _lean(root: Path, name: str, body: str = "", refs: dict[str, str] | None = None):
    """A skill whose body is exactly `body` (the bytes after the closing `---`), with reference files."""
    d = root / "skills" / name
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: x\n---{body}", encoding="utf-8")
    for rel, text in (refs or {}).items():
        (d / "references" / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / "references" / rel).write_text(text, encoding="utf-8")


def _budget_file(root: Path, text: str):
    (root / "skill-budget.yaml").write_text(text, encoding="utf-8")


def _ptr(root: Path, body: str, refs: tuple[str, ...] = ("x.md",)) -> list[str]:
    """reference_pointers on one skill `s` whose body starts on SKILL.md line 5."""
    _lean(root, "s", "\n" + body + "\n", {r: "r" for r in refs})
    return lint.reference_pointers(root)


def _bad(line: int, path: str) -> str:
    return (
        f's: line {line}: pointer to {path} is not "Read <file> when <situation>: it adds <what>."'
    )


def test_prose_budget_flags_an_unlisted_skill_over_budget(tmp_path):
    _lean(tmp_path, "s", "b" * 100, {"r.md": "r" * 24477})
    assert lint.prose_budget(tmp_path) == [
        "s: prose is 24577 bytes (body 100, references 24477); budget 24576"
    ]
    assert not [n for n in lint.skill_size_report(tmp_path) if "prose is" in n]


def test_prose_budget_counts_every_reference_file_but_no_material(tmp_path):
    _lean(tmp_path, "s", "b" * 100, {"r.md": "r" * 24000, "deep/t.adoc": "t" * 476})
    (tmp_path / "skills" / "s" / "assets").mkdir()
    (tmp_path / "skills" / "s" / "assets" / "big.md").write_text("a" * 99999, encoding="utf-8")
    assert lint.prose_budget(tmp_path) == []
    (tmp_path / "skills" / "s" / "references" / "one-more.md").write_text("!", encoding="utf-8")
    assert lint.prose_budget(tmp_path) == [
        "s: prose is 24577 bytes (body 100, references 24477); budget 24576"
    ]


def test_prose_budget_flags_a_stale_over_budget_exception(tmp_path):
    _lean(tmp_path, "s", "b" * 100)
    _budget_file(tmp_path, "over_budget:\n  s: needs the full table\n")
    assert lint.prose_budget(tmp_path) == [
        "skill-budget.yaml: s is within budget (100 bytes); remove its exception"
    ]


def test_prose_budget_accepts_a_recorded_exception(tmp_path):
    _lean(tmp_path, "s", "b" * 30000)
    _budget_file(tmp_path, "over_budget:\n  s: needs the full table\n")
    assert lint.prose_budget(tmp_path) == []


def test_prose_budget_flags_an_exception_with_an_empty_reason(tmp_path):
    _lean(tmp_path, "s", "b" * 30000)
    _budget_file(tmp_path, "over_budget:\n  s: ''\n")
    assert lint.prose_budget(tmp_path) == ["skill-budget.yaml: s has no reason for its exception"]


def test_prose_budget_flags_pending_exemptions_no_longer_needed(tmp_path):
    _lean(tmp_path, "s", "\n" + _GOOD + "\n", {"x.md": "r"})
    _budget_file(tmp_path, "pending:\n  s: [budget, pointers]\n")
    assert lint.prose_budget(tmp_path) == [
        "skill-budget.yaml: s passes budget, pointers; remove it from pending"
    ]


def test_prose_budget_names_only_the_stale_exemption(tmp_path):
    _lean(tmp_path, "s", "\n- `references/x.md`: topics\n", {"x.md": "r"})
    _budget_file(tmp_path, "pending:\n  s: [budget, pointers]\n")
    assert lint.prose_budget(tmp_path) == [
        "skill-budget.yaml: s passes budget; remove it from pending"
    ]
    assert lint.reference_pointers(tmp_path) == []


def test_prose_budget_flags_an_unknown_name(tmp_path):
    _lean(tmp_path, "s", "b")
    _budget_file(tmp_path, "pending:\n  ghost: [budget]\n")
    assert lint.prose_budget(tmp_path) == ["skill-budget.yaml: ghost is not a skill"]


def test_prose_budget_flags_a_double_budget_exemption(tmp_path):
    _lean(tmp_path, "s", "b" * 30000)
    _budget_file(tmp_path, "pending:\n  s: [budget]\nover_budget:\n  s: needs it\n")
    assert lint.prose_budget(tmp_path) == [
        "skill-budget.yaml: s is exempt from the budget twice (pending and over_budget)"
    ]


@pytest.mark.parametrize(
    "text",
    [
        "pending: [unclosed\n",
        "pending: {}\nextra: {}\n",
        "pending:\n  s: [budget, style]\n",
        "pending:\n  s: []\n",
        "pending:\n  s: [budget, budget]\n",
        "- just a list\n",
    ],
)
def test_a_malformed_budget_file_gives_one_error_and_silences_both_checks(tmp_path, text):
    _lean(tmp_path, "s", "b" * 30000 + "\n- `references/x.md`\n", {"x.md": "r"})
    _budget_file(tmp_path, text)
    errors = lint.prose_budget(tmp_path)
    assert len(errors) == 1
    assert errors[0].startswith("skill-budget.yaml: ")
    assert lint.reference_pointers(tmp_path) == []


def test_a_skill_pending_for_pointers_only_is_held_to_the_budget(tmp_path):
    _lean(tmp_path, "s", "\n- `references/x.md`: topics\n", {"x.md": "r" * 24576})
    _budget_file(tmp_path, "pending:\n  s: [pointers]\n")
    body = len("\n- `references/x.md`: topics\n")
    assert lint.prose_budget(tmp_path) == [
        f"s: prose is {body + 24576} bytes (body {body}, references 24576); budget 24576"
    ]


def test_budget_keys_set_to_empty_or_null_mean_empty(tmp_path):
    _lean(tmp_path, "s", "\n" + _GOOD + "\n", {"x.md": "r"})
    for text in ("pending: {}\nover_budget: {}\n", "pending:\nover_budget:\n", ""):
        _budget_file(tmp_path, text)
        assert lint.prose_budget(tmp_path) == []
        assert lint.reference_pointers(tmp_path) == []


@pytest.mark.parametrize(
    "body, line, path",
    [
        ("- [patterns](references/x.md): conflict, dead rule", 5, "references/x.md"),
        ("Intro.\n\n- `references/x.md`: conflict, dead rule", 7, "references/x.md"),
        ("See **x.md** for the details.", 5, "x.md"),
        ("| Open day | `references/x.md` |\n|---|---|", 5, "references/x.md"),
        ("Read `references/x.md` when needed.", 5, "references/x.md"),
        ("Keep `x.md` short.", 5, "x.md"),
        (
            "Read `references/channels/` when routing: it adds\nthe channels.\n\nUse `references/channels/`.",
            8,
            "references/channels/",
        ),
        (
            "Choose the channel. The severity table in `references/x.md` decides it.",
            5,
            "references/x.md",
        ),
        ("## Using `references/x.md`", 5, "references/x.md"),
    ],
)
def test_reference_pointers_flags_a_pointer_not_in_the_sentence_form(tmp_path, body, line, path):
    assert _ptr(tmp_path, body, ("x.md", "channels/a.md")) == [_bad(line, path)]


@pytest.mark.parametrize(
    "body, line, path",
    [
        ("> ```\n> code\n> ```\n\nSee `x.md` here.", 9, "x.md"),
        ("````\n```\n````\n\nSee `x.md` here.", 9, "x.md"),
        ("See `x.md` now. Read [y](references/y.md) when x: it adds y.", 5, "x.md"),
        ("- [a](<references/x.md>): topics", 5, "references/x.md"),
    ],
)
def test_reference_pointers_reads_fences_order_and_angle_links_right(tmp_path, body, line, path):
    assert _ptr(tmp_path, body, ("x.md", "y.md")) == [_bad(line, path)]


def test_reference_pointers_flags_a_closing_list_heading(tmp_path):
    assert _ptr(
        tmp_path, "Body.\n\n## References for Deeper Understanding\n\n- [Fowler](https://x.org)"
    ) == [
        's: line 7: heading "References for Deeper Understanding" closes the body with a list of references'
    ]


@pytest.mark.parametrize(
    "body",
    [
        "- Read `references/x.md` when writing or reviewing an alert\n  rule: it adds the severity table.",
        "Read [x.md](references/x.md#top) when you pick a tool, e.g. ruff 3.12: it gives the table.",
        "> Open `references/x.md` if the alert fires: it holds the runbook.",
        "Read `references/x.md` and `references/y.md` before you write: it adds both tables.",
        "## Quick reference\n\n" + _GOOD,
        "Answers `CHK` in `test-strategy`'s matrix (`references/software.md`), see [m](../t/references/x.md).",
        "```\n- `references/x.md`\n[x](references/x.md)\n```",
        "**Read `references/x.md` while reviewing:** it adds the checklist.",
    ],
)
def test_reference_pointers_accepts_the_sentence_form_and_non_pointers(tmp_path, body):
    (tmp_path / "skills" / "t" / "references").mkdir(parents=True)
    (tmp_path / "skills" / "t" / "references" / "x.md").write_text("r", encoding="utf-8")
    assert _ptr(tmp_path, body, ("x.md", "y.md")) == []


def test_skill_size_report_uses_the_lean_body_target(tmp_path):
    _lean(tmp_path, "big", "b" * 6145)
    _lean(tmp_path, "fits", "b" * 6144)
    assert lint.skill_size_report(tmp_path) == [
        "big: SKILL.md body is 6145 bytes (lean body target 6144)"
    ]


# ---- activity_tools_table (delivery-process-and-tools D-10, INV-1)
_INVENTORY_REL = "skills/guardrails/assets/role-inventory.json"


def _row(agents, use, activity="Code", fallback="x"):
    return {"activity": activity, "agents": agents, "use": use, "fallback": fallback}


def _tools_repo(root: Path, rows: list[dict], agents: dict[str, object]):
    """The inventory's `activities` and the agents; an agent's `tools` of None means no `tools:` key."""
    import json

    for name, tools in agents.items():
        fm = {"name": name, "description": "x"}
        if tools is not None:
            fm["tools"] = tools
        _agent(root, name, fm)
    inv = root / _INVENTORY_REL
    inv.parent.mkdir(parents=True)
    inv.write_text(json.dumps({"activities": rows}), encoding="utf-8")
    return root


def test_activity_tools_silent_without_the_inventory(tmp_path):
    assert lint.activity_tools_table(tmp_path) == []


def test_activity_tools_fails_on_a_tool_the_agent_lacks(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["implementer"], "`mcp__context7__query`", activity="Code search")],
        {"implementer": ["Read", "mcp__serena__*"]},
    )
    errs = lint.activity_tools_table(tmp_path)
    assert len(errs) == 1
    assert all(s in errs[0] for s in ("Code search", "implementer", "mcp__context7__query"))


def test_activity_tools_glob_entry_matches(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["implementer"], "`mcp__serena__serena_repl`, `Read`")],
        {"implementer": ["Read", "mcp__serena__*"]},
    )
    assert lint.activity_tools_table(tmp_path) == []


def test_activity_tools_unknown_agent_is_named(tmp_path):
    _tools_repo(tmp_path, [_row(["ghost"], "`Read`")], {"implementer": ["Read"]})
    errs = lint.activity_tools_table(tmp_path)
    assert len(errs) == 1
    assert "ghost" in errs[0]
    assert "Code" in errs[0]


def test_activity_tools_lead_is_team_lead(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["lead"], "`Agent`, `Bash`", activity="Plan")],
        {"team-lead": ["Read", "Bash"]},
    )
    errs = lint.activity_tools_table(tmp_path)
    assert len(errs) == 1
    assert "team-lead" in errs[0]
    assert "Agent" in errs[0]


def test_activity_tools_fallback_is_not_checked(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["implementer"], "`Read`", fallback="`mcp__nope__x`")],
        {"implementer": ["Read"]},
    )
    assert lint.activity_tools_table(tmp_path) == []


# ---- activity_tools_table: adversarial cases (INV-1)
def test_activity_tools_extra_spaces_still_checked(tmp_path):
    _tools_repo(
        tmp_path, [_row(["implementer"], "   `Read`  ,  `Bash`   ")], {"implementer": ["Read"]}
    )
    errs = lint.activity_tools_table(tmp_path)
    assert len(errs) == 1
    assert "Bash" in errs[0]


def test_activity_tools_one_of_two_agents_lacking_gives_one_error(tmp_path):
    # successor of the trailing-comma markdown case: a list holds no stray comma or backticks
    _tools_repo(
        tmp_path,
        [_row(["implementer", "code-reviewer"], "`Read`")],
        {"implementer": ["Read"], "code-reviewer": ["Grep"]},
    )
    errs = lint.activity_tools_table(tmp_path)
    assert len(errs) == 1
    assert "code-reviewer" in errs[0]


def test_activity_tools_both_agents_lacking_gives_two_errors(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["implementer", "code-reviewer"], "`Edit`")],
        {"implementer": ["Read"], "code-reviewer": ["Grep"]},
    )
    assert len(lint.activity_tools_table(tmp_path)) == 2


def test_activity_tools_tool_matching_only_as_prefix_fails(tmp_path):
    _tools_repo(tmp_path, [_row(["implementer"], "`Read`")], {"implementer": ["ReadFile"]})
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_tool_matching_only_as_substring_fails(tmp_path):
    _tools_repo(tmp_path, [_row(["implementer"], "`Bash`")], {"implementer": ["NotBash"]})
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_agent_entry_is_prefix_of_tool_fails(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["implementer"], "`mcp__serena__serena_repl`")],
        {"implementer": ["mcp__serena__serena"]},
    )
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_tool_case_differs_fails(tmp_path):
    _tools_repo(tmp_path, [_row(["implementer"], "`read`")], {"implementer": ["Read"]})
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_agent_name_case_differs_is_unknown(tmp_path):
    _tools_repo(tmp_path, [_row(["Implementer"], "`Read`")], {"implementer": ["Read"]})
    errs = lint.activity_tools_table(tmp_path)
    assert len(errs) == 1
    assert "Implementer" in errs[0]


def test_activity_tools_uppercase_lead_is_not_the_lead_mapping(tmp_path):
    _tools_repo(tmp_path, [_row(["Lead"], "`Bash`", activity="Plan")], {"team-lead": ["Bash"]})
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_lead_without_team_lead_agent_is_named(tmp_path):
    _tools_repo(tmp_path, [_row(["lead"], "`Bash`", activity="Plan")], {"implementer": ["Bash"]})
    errs = lint.activity_tools_table(tmp_path)
    assert len(errs) == 1
    assert "lead" in errs[0]


def test_activity_tools_agent_named_lead_is_not_used_for_lead(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["lead"], "`Bash`", activity="Plan")],
        {"lead": ["Bash"], "team-lead": ["Read"]},
    )
    errs = lint.activity_tools_table(tmp_path)
    assert len(errs) == 1
    assert "team-lead" in errs[0]


def test_activity_tools_agent_without_tools_key_carries_nothing(tmp_path):
    _tools_repo(tmp_path, [_row(["implementer"], "`Read`")], {"implementer": None})
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_tools_null_does_not_crash(tmp_path):
    _tools_repo(tmp_path, [_row(["implementer"], "`Read`")], {"implementer": None})
    (tmp_path / "agents" / "implementer.md").write_text(
        "---\nname: implementer\ndescription: x\ntools:\n---\nbody\n", encoding="utf-8"
    )
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_empty_use_passes(tmp_path):
    _tools_repo(tmp_path, [_row(["implementer"], "")], {"implementer": ["Read"]})
    assert lint.activity_tools_table(tmp_path) == []


def test_activity_tools_empty_agents_with_tools_passes_silently(tmp_path):
    _tools_repo(tmp_path, [_row([], "`Nope`")], {"implementer": ["Read"]})
    assert lint.activity_tools_table(tmp_path) == []


def test_activity_tools_plain_text_tool_names_are_not_checked(tmp_path):
    _tools_repo(
        tmp_path, [_row(["implementer"], "Edit, flag run_in_background")], {"implementer": ["Read"]}
    )
    assert lint.activity_tools_table(tmp_path) == []


def test_activity_tools_backticked_tool_with_inner_space_fails(tmp_path):
    _tools_repo(tmp_path, [_row(["implementer"], "`Read `")], {"implementer": ["Read"]})
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_row_without_a_fallback_key_is_read(tmp_path):
    # successor of the alignment-row case: the row has only the keys the check reads
    _tools_repo(
        tmp_path,
        [{"activity": "Code", "agents": ["implementer"], "use": "`Read`"}],
        {"implementer": ["Read"]},
    )
    assert lint.activity_tools_table(tmp_path) == []


def test_activity_tools_glob_in_use_is_not_matched_by_a_narrower_entry(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["implementer"], "`mcp__serena__*`")],
        {"implementer": ["mcp__serena__serena_repl"]},
    )
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_glob_does_not_cross_server_prefix(tmp_path):
    _tools_repo(
        tmp_path, [_row(["implementer"], "`mcp__serena2__x`")], {"implementer": ["mcp__serena__*"]}
    )
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_unknown_agent_in_a_mixed_list_still_checks_the_known_one(tmp_path):
    _tools_repo(tmp_path, [_row(["ghost", "implementer"], "`Edit`")], {"implementer": ["Read"]})
    assert len(lint.activity_tools_table(tmp_path)) == 2


def test_activity_tools_agent_name_with_and_between_names_is_unknown(tmp_path):
    _tools_repo(
        tmp_path,
        [_row(["implementer and code-reviewer"], "`Read`")],
        {"implementer": ["Read"], "code-reviewer": ["Read"]},
    )
    assert len(lint.activity_tools_table(tmp_path)) == 1


def test_activity_tools_a_broken_inventory_is_not_this_checks_to_report(tmp_path):
    _tools_repo(tmp_path, [], {"implementer": ["Read"]})
    (tmp_path / _INVENTORY_REL).write_text("{not json", encoding="utf-8")
    assert lint.activity_tools_table(tmp_path) == []


# --- the optional `bundle:` key (orchestrate-external-skills D-8)
_SHA = "893a88a6fce3a80c565bf39ac65021b43a8b2990"


def _cmd(agent, skills="technical-documentation", sha=_SHA, cli="1.8.1"):
    return f"`DO_NOT_TRACK=1 npx skills@{cli} add o/r#{sha} --skill {skills} --agent {agent} --global --yes`"


_BUNDLE_DEP = {
    **_DEP,
    "kind": "skill",
    "bundle": "meaningfy-core",
    "skills": ["technical-documentation"],
    "pin": f"{_SHA} (the commit read in full)",
    "claude_install": _cmd("claude-code"),
}
_SKILLS_CLI = {**_DEP, "kind": "cli-tool", "pin": "1.8.1"}


def _bundle_repo(tmp_path, entry, bundles=True):
    if bundles:
        _bundles(tmp_path, [{"name": "meaningfy-core"}])
    skills = entry["skills"]  # the register keeps `skills:` inline, which safe_dump does not write
    fields = "".join(f"  {k}: {v!r}\n" for k, v in entry.items() if k != "skills")
    cli = "".join(f"  {k}: {v!r}\n" for k, v in _SKILLS_CLI.items() if k != "name")
    return _deps_text(
        tmp_path, f"- {fields.lstrip()}  skills: [{', '.join(skills)}]\n- name: skills-cli\n{cli}"
    )


def test_dependency_bundle_valid_passes(tmp_path):
    assert _bundle_repo(tmp_path, _BUNDLE_DEP) == []


@pytest.mark.parametrize("key", ["optional", "per_project"])
@pytest.mark.parametrize("value, problems", [(True, 0), ("yes", 1)])
def test_dependency_flags_are_known_boolean_keys(tmp_path, key, value, problems):
    found = _bundle_repo(tmp_path, {**_BUNDLE_DEP, key: value})
    assert len(found) == problems
    assert all(f"'{key}'" in m for m in found)


def test_tc1_dependency_bundle_not_in_bundles_yaml_is_flagged(tmp_path):
    assert _bundle_repo(tmp_path, {**_BUNDLE_DEP, "bundle": "nope"}) == [
        "dependencies.yaml: 'obsidian-skills' bundle 'nope' is not a bundle of bundles.yaml"
    ]


@pytest.mark.parametrize("provenance, problems", [("Meaningfy", 0), ("MIT, not reviewed", 1)])
def test_dependency_bundle_may_be_a_meaningfy_plugin_of_the_register(
    tmp_path, provenance, problems
):
    """A bundle that moved to another marketplace keeps its external skills; a third party's plugin
    is no such bundle."""
    _bundles(tmp_path, [{"name": "meaningfy-core"}])
    plugin = {**_DEP, "name": "moved", "kind": "plugin", "provenance": provenance}
    skill = {**_BUNDLE_DEP, "bundle": "moved"}
    entries = [plugin, {k: v for k, v in skill.items() if k != "skills"}, _SKILLS_CLI]
    text = yaml.safe_dump(entries, sort_keys=False).replace(
        "  bundle: moved\n", "  bundle: moved\n  skills: [technical-documentation]\n"
    )
    found = [m for m in _deps_text(tmp_path, text) if "bundle 'moved'" in m]
    assert len(found) == problems


def test_tc2_dependency_bundle_on_non_skill_kind_is_flagged(tmp_path):
    assert _bundle_repo(tmp_path, {**_BUNDLE_DEP, "kind": "cli-tool"}) == [
        "dependencies.yaml: 'obsidian-skills' 'bundle' needs kind 'skill'"
    ]


def test_tc3_dependency_bundle_with_empty_skills_is_flagged(tmp_path):
    assert _bundle_repo(tmp_path, {**_BUNDLE_DEP, "skills": []}) == [
        "dependencies.yaml: 'obsidian-skills' 'bundle' needs a non-empty 'skills' list"
    ]


def test_tc15_dependency_bundle_that_is_not_a_string_is_flagged(tmp_path):
    assert _bundle_repo(tmp_path, {**_BUNDLE_DEP, "bundle": ["meaningfy-core"]}) == [
        "dependencies.yaml: 'obsidian-skills' 'bundle' must be a bundle name"
    ]


def test_tc15_invalid_bundles_yaml_skips_membership_without_crashing(tmp_path):
    (tmp_path / "bundles.yaml").write_text("- meaningfy-core\n", encoding="utf-8")
    assert _bundle_repo(tmp_path, _BUNDLE_DEP, bundles=False) == []


def test_tc16_dependency_pin_not_a_commit_is_flagged(tmp_path):
    assert _bundle_repo(tmp_path, {**_BUNDLE_DEP, "pin": "main"}) == [
        "dependencies.yaml: 'obsidian-skills' 'pin' must start with a 40-character commit"
    ]


def test_tc17_install_command_without_the_pin_is_flagged(tmp_path):
    out = _bundle_repo(
        tmp_path, {**_BUNDLE_DEP, "claude_install": _cmd("claude-code", sha="a" * 40)}
    )
    assert out == [f"dependencies.yaml: 'obsidian-skills' 'claude_install' must carry '#{_SHA}'"]


def test_tc18_install_skill_names_differing_from_skills_are_flagged(tmp_path):
    out = _bundle_repo(
        tmp_path, {**_BUNDLE_DEP, "claude_install": _cmd("claude-code", skills="other")}
    )
    assert out == [
        "dependencies.yaml: 'obsidian-skills' 'claude_install' names skills 'other', "
        "not 'technical-documentation'"
    ]


def test_tc19_install_cli_version_differing_from_skills_cli_pin_is_flagged(tmp_path):
    out = _bundle_repo(
        tmp_path, {**_BUNDLE_DEP, "claude_install": _cmd("claude-code", cli="1.9.0")}
    )
    assert out == [
        "dependencies.yaml: 'obsidian-skills' 'claude_install' uses skills@1.9.0, "
        "not the skills-cli pin 1.8.1"
    ]


# ---- binding_size (delivery-process-and-tools D-13, INV-2)
_TMPL_REL = "skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl"


def _binding_repo(
    root: Path,
    body: str,
    budget_line: str | None = "<!-- size budget: 12000 characters -->",
    agents: str | None = None,
):
    tmpl = root / _TMPL_REL
    tmpl.parent.mkdir(parents=True)
    tmpl.write_text(
        (budget_line + "\n" if budget_line is not None else "") + body, encoding="utf-8"
    )
    (root / "AGENTS.md").write_text(body if agents is None else agents, encoding="utf-8")
    return root


def test_binding_size_silent_without_the_template(tmp_path):
    assert lint.binding_size(tmp_path) == []


def test_binding_size_at_the_budget_passes(tmp_path):
    _binding_repo(tmp_path, "a" * 12000)
    assert lint.binding_size(tmp_path) == []


def test_binding_size_under_the_budget_passes(tmp_path):
    _binding_repo(tmp_path, "a" * 11999)
    assert lint.binding_size(tmp_path) == []


def test_binding_size_one_over_fails_for_both_files(tmp_path):
    _binding_repo(tmp_path, "a" * 12001)
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 2
    assert all("12001" in e and "12000" in e for e in errs)
    assert any("AGENTS.md.tmpl" in e for e in errs)
    assert any(e.startswith("AGENTS.md") for e in errs)


def test_binding_size_only_agents_over_fails_once(tmp_path):
    _binding_repo(tmp_path, "a" * 100, agents="a" * 12001)
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 1
    assert errs[0].startswith("AGENTS.md")


def test_binding_size_counts_characters_not_bytes(tmp_path):
    _binding_repo(tmp_path, "é" * 12000)  # 24000 bytes, 12000 characters
    assert lint.binding_size(tmp_path) == []


def test_binding_size_reads_the_figure_from_the_comment(tmp_path):
    _binding_repo(tmp_path, "a" * 51, "<!-- size budget: 50 characters -->")
    assert len(lint.binding_size(tmp_path)) == 2
    (tmp_path / _TMPL_REL).write_text(
        "<!-- size budget: 50 characters -->\n" + "a" * 50, encoding="utf-8"
    )
    (tmp_path / "AGENTS.md").write_text("a" * 50, encoding="utf-8")
    assert lint.binding_size(tmp_path) == []


def test_binding_size_excludes_a_budget_comment_in_agents_md(tmp_path):
    _binding_repo(
        tmp_path,
        "a" * 50,
        "<!-- size budget: 50 characters -->",
        agents="<!-- size budget: 50 characters -->\n" + "a" * 50,
    )
    assert lint.binding_size(tmp_path) == []


def test_binding_size_fails_when_the_comment_is_missing(tmp_path):
    _binding_repo(tmp_path, "a" * 10, None)
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 1
    assert "AGENTS.md.tmpl" in errs[0]
    assert "size budget" in errs[0]


@pytest.mark.parametrize(
    "line",
    [
        "<!-- size budget: twelve characters -->",
        "<!-- size budget: 12000 -->",
        "<!-- size budget: -5 characters -->",
        "<!-- budget: 12000 characters -->",
    ],
)
def test_binding_size_fails_when_the_comment_is_malformed(tmp_path, line):
    _binding_repo(tmp_path, "a" * 10, line)
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 1
    assert "size budget" in errs[0]


# ---- binding_size adversarial (stage 3 tester)
_BUDGET = "<!-- size budget: 50 characters -->"


def _write(root: Path, rel: str, data: bytes):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)


def test_binding_size_crlf_files_are_measured_with_single_newlines(tmp_path):
    body = ("a" * 24 + "\n") * 2  # 50 characters with LF
    _write(tmp_path, _TMPL_REL, (_BUDGET + "\n" + body).replace("\n", "\r\n").encode())
    _write(tmp_path, "AGENTS.md", (_BUDGET + "\n" + body).replace("\n", "\r\n").encode())
    assert lint.binding_size(tmp_path) == []


def test_binding_size_crlf_one_over_still_fails(tmp_path):
    body = "a" * 51
    _write(tmp_path, _TMPL_REL, (_BUDGET + "\r\n" + body).encode())
    _write(tmp_path, "AGENTS.md", (_BUDGET + "\r\n" + body).encode())
    assert len(lint.binding_size(tmp_path)) == 2


def test_binding_size_bom_on_the_template_comment_does_not_pass_silently(tmp_path):
    _write(tmp_path, _TMPL_REL, b"\xef\xbb\xbf" + _BUDGET.encode() + b"\n" + b"a" * 500)
    _write(tmp_path, "AGENTS.md", b"a" * 500)
    assert lint.binding_size(tmp_path) != []


def test_binding_size_trailing_space_on_template_comment_does_not_pass_silently(tmp_path):
    _write(tmp_path, _TMPL_REL, (_BUDGET + " \n" + "a" * 500).encode())
    _write(tmp_path, "AGENTS.md", b"a" * 500)
    assert lint.binding_size(tmp_path) != []


def test_binding_size_comment_on_the_second_line_fails_loudly(tmp_path):
    _write(tmp_path, _TMPL_REL, ("<!-- x -->\n" + _BUDGET + "\n" + "a" * 10).encode())
    assert len(lint.binding_size(tmp_path)) == 1


def test_binding_size_empty_template_fails_loudly(tmp_path):
    _write(tmp_path, _TMPL_REL, b"")
    assert len(lint.binding_size(tmp_path)) == 1


def test_binding_size_leading_zeros_read_as_the_decimal_figure(tmp_path):
    line = "<!-- size budget: 0050 characters -->"
    _write(tmp_path, _TMPL_REL, (line + "\n" + "a" * 51).encode())
    _write(tmp_path, "AGENTS.md", b"a" * 50)
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 1
    assert "AGENTS.md.tmpl" in errs[0]


def test_binding_size_huge_figure_passes_without_overflow(tmp_path):
    line = "<!-- size budget: " + "9" * 400 + " characters -->"
    _write(tmp_path, _TMPL_REL, (line + "\n" + "a" * 10).encode())
    _write(tmp_path, "AGENTS.md", b"a" * 10)
    assert lint.binding_size(tmp_path) == []


def test_binding_size_zero_budget_fails_any_content_and_passes_empty(tmp_path):
    line = "<!-- size budget: 0 characters -->"
    _write(tmp_path, _TMPL_REL, (line + "\n" + "a").encode())
    _write(tmp_path, "AGENTS.md", b"")
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 1
    assert "AGENTS.md.tmpl" in errs[0]


def test_binding_size_repeated_comment_in_agents_md_counts_the_second(tmp_path):
    # only the leading comment is excluded; a second copy is content (36+15 chars here)
    _write(tmp_path, _TMPL_REL, (_BUDGET + "\n" + "a").encode())
    _write(tmp_path, "AGENTS.md", (_BUDGET + "\n" + _BUDGET + "\n" + "a" * 15).encode())
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 1
    assert errs[0].startswith("AGENTS.md")


def test_binding_size_agents_comment_with_other_figure_is_still_excluded(tmp_path):
    _write(tmp_path, _TMPL_REL, (_BUDGET + "\n" + "a").encode())
    _write(tmp_path, "AGENTS.md", ("<!-- size budget: 99999 characters -->\n" + "a" * 50).encode())
    assert lint.binding_size(tmp_path) == []


def test_binding_size_template_other_first_comment_is_counted_in_the_body(tmp_path):
    ver = "<!-- meaningfy-template-version: 3.0.0 -->"  # 42 chars
    _write(tmp_path, _TMPL_REL, (_BUDGET + "\n" + ver + "\n" + "a" * 8).encode())  # body 51
    _write(tmp_path, "AGENTS.md", b"a")
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 1
    assert "AGENTS.md.tmpl" in errs[0]


def test_binding_size_template_with_version_comment_first_has_no_budget(tmp_path):
    _write(
        tmp_path,
        _TMPL_REL,
        b"<!-- meaningfy-template-version: 3.0.0 -->\n" + _BUDGET.encode() + b"\n",
    )
    assert len(lint.binding_size(tmp_path)) == 1


def test_binding_size_symlinked_agents_md_is_measured(tmp_path):
    _write(tmp_path, _TMPL_REL, (_BUDGET + "\n" + "a").encode())
    _write(tmp_path, "real.md", b"a" * 51)
    (tmp_path / "AGENTS.md").symlink_to(tmp_path / "real.md")
    errs = lint.binding_size(tmp_path)
    assert len(errs) == 1
    assert errs[0].startswith("AGENTS.md")


def test_binding_size_missing_agents_md_with_template_is_reported_or_tolerated(tmp_path):
    _write(tmp_path, _TMPL_REL, (_BUDGET + "\n" + "a").encode())
    assert (
        lint.binding_size(tmp_path) == []
    )  # documents the silent skip; INV-2 speaks of AGENTS.md "longer"


def test_binding_size_astral_characters_count_once(tmp_path):
    _write(tmp_path, _TMPL_REL, (_BUDGET + "\n" + "\U0001f600" * 50).encode())
    _write(tmp_path, "AGENTS.md", ("\U0001f600" * 50).encode())
    assert lint.binding_size(tmp_path) == []


# ---- opencode is retired (P3, design D-3) ----
def _tracked(root: Path, files: dict, links: dict | None = None, deleted: tuple = ()) -> Path:
    """A git repo with `files` (path -> bytes|str) and `links` (path -> target) tracked."""
    root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
    for rel, target in (links or {}).items():
        (root / rel).symlink_to(target)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    for rel in deleted:
        (root / rel).unlink()
    return root


_RETIRED = "opencode is retired (docs/modules/ROOT/pages/environment/opencode-retired.adoc)"


def test_opencode_adoc_note_and_the_links_to_it_pass(tmp_path):
    note = "docs/modules/ROOT/pages/environment/opencode-retired.adoc"
    r = _tracked(
        tmp_path,
        {
            note: "opencode\n",
            "docs/modules/ROOT/nav.adoc": "** xref:environment/opencode-retired.adoc[]\n",
        },
    )
    assert lint.opencode_retired(r) == []


def test_opencode_hit_outside_allow_list_names_path_and_line(tmp_path):
    r = _tracked(tmp_path, {"skills/a/SKILL.md": "fine\nruns on OpenCode too\n"})
    assert lint.opencode_retired(r) == [f"skills/a/SKILL.md:2: {_RETIRED}"]


def test_opencode_hit_inside_allow_list_passes(tmp_path):
    r = _tracked(
        tmp_path,
        {
            "openspec/specs/x/spec.md": "opencode\n",
            "CHANGELOG.md": "opencode\n",
            "docs/rules/R.md": "opencode\n",
            "tests/test_repo_lint_negative.py": "opencode\n",
        },
    )
    assert lint.opencode_retired(r) == []


def test_opencode_in_the_captured_review_fixture_passes_but_not_beside_it(tmp_path):
    fixture = "tests/scenarios/meaningfy-building/epic-portfolio-review/review-f6274ee9/input/history.json"
    r = _tracked(
        tmp_path, {fixture: "opencode\n", fixture.replace("history", "other"): "opencode\n"}
    )
    assert lint.opencode_retired(r) == [f"{fixture.replace('history', 'other')}:1: {_RETIRED}"]


def test_opencode_in_a_decision_record_passes_but_not_in_another_architecture_page(tmp_path):
    pages = "architecture/modules/architecture/pages"
    r = _tracked(
        tmp_path,
        {f"{pages}/decisions/adr-0004-x.adoc": "opencode\n", f"{pages}/index.adoc": "opencode\n"},
    )
    assert lint.opencode_retired(r) == [f"{pages}/index.adoc:1: {_RETIRED}"]


def test_opencode_path_match_reports_line_zero(tmp_path):
    r = _tracked(tmp_path, {".opencode-version": "1\n"})
    assert lint.opencode_retired(r) == [f".opencode-version:0: {_RETIRED}"]


@pytest.mark.parametrize("term", ["dual-cli", "dual CLI", "both CLIs", "Dual-CLI"])
def test_opencode_alternative_terms_hit(tmp_path, term):
    r = _tracked(tmp_path, {"docs/a.md": f"x\nruns on {term} setups\n"})
    assert lint.opencode_retired(r) == [f"docs/a.md:2: {_RETIRED}"]


def test_opencode_symlink_and_deleted_path_are_skipped_not_double_counted(tmp_path):
    r = _tracked(
        tmp_path,
        {"skills/a/SKILL.md": "opencode\n", "gone.md": "opencode\n"},
        links={"dir-link": "skills/a", "file-link": "skills/a/SKILL.md"},
        deleted=("gone.md",),
    )
    assert lint.opencode_retired(r) == [f"skills/a/SKILL.md:1: {_RETIRED}"]


def test_opencode_binary_file_is_skipped(tmp_path):
    r = _tracked(tmp_path, {"img.bin": b"\xff\xfe\x00opencode\x80"})
    assert lint.opencode_retired(r) == []


def test_opencode_line_that_only_links_the_note_passes(tmp_path):
    r = _tracked(tmp_path, {"docs/a.md": "See [why](docs/environment/opencode-retired.md).\n"})
    assert lint.opencode_retired(r) == []


def test_opencode_line_linking_the_note_and_naming_opencode_fails(tmp_path):
    r = _tracked(tmp_path, {"docs/a.md": "opencode: see docs/environment/opencode-retired.md\n"})
    assert lint.opencode_retired(r) == [f"docs/a.md:1: {_RETIRED}"]


# ---- agent-runtime 2.3: how a skill is started, and the listing caps (D-1, D-2)
def _listed(root: Path, name: str, invocation: str | None, desc: str = "x", hidden: bool = False):
    fm = {"name": name, "description": desc}
    if invocation is not None:
        fm["metadata"] = {"invocation": invocation}
    if hidden:
        fm["disable-model-invocation"] = True
    _skill_fm(root, name, fm)


HIDDEN = {"rule-steward", "session-retrospective"}


def test_real_hidden_set_is_the_two_procedures():
    """INV-6: a new `disable-model-invocation: true` is a reviewed edit of this set, never a silent
    escape from the caps (skill-types D-3)."""
    assert lint._procedures(Path(__file__).resolve().parent.parent) == HIDDEN


def test_procedures_are_the_skills_with_the_flag(tmp_path):
    _listed(tmp_path, "hid", None, hidden=True)
    _listed(tmp_path, "old", "procedure")  # the retired field alone no longer hides a skill
    _listed(tmp_path, "plain", None)
    assert lint._procedures(tmp_path) == {"hid"}


def test_agent_preloading_a_procedure_names_both(tmp_path):
    _listed(tmp_path, "session-retrospective", None, hidden=True)
    _listed(tmp_path, "ok", "entry")
    _agent(
        tmp_path,
        "ag",
        {"name": "ag", "description": "x", "skills": ["ok", "session-retrospective"]},
    )
    errs = lint.procedure_preload(tmp_path)
    assert len(errs) == 1
    assert "ag" in errs[0]
    assert "session-retrospective" in errs[0]


def test_agent_preloading_a_prefixed_procedure_is_flagged(tmp_path):
    _listed(tmp_path, "rule-steward", None, hidden=True)
    _agent(
        tmp_path,
        "ag",
        {"name": "ag", "description": "x", "skills": ["meaningfy-core:rule-steward"]},
    )
    errs = lint.procedure_preload(tmp_path)
    assert len(errs) == 1
    assert "ag" in errs[0]
    assert "rule-steward" in errs[0]


def test_agent_without_procedure_passes(tmp_path):
    _listed(tmp_path, "ok", "entry")
    _agent(tmp_path, "ag", {"name": "ag", "description": "x", "skills": ["ok", "ext:thing"]})
    assert lint.procedure_preload(tmp_path) == []


def test_tree_without_trigger_probes_gives_a_probe_coverage_finding(tmp_path):
    from tools.repo_lint.checks import probe_coverage

    _listed(tmp_path, "listed", "entry")
    result = probe_coverage.probe_coverage(tmp_path)
    assert [f.file for f in result.findings] == ["tests/trigger_probes.yaml"]


# --- orchestration_coverage (orchestrate-external-skills D-11)
_ORCH = "skill-orchestration"
_SALES_ROWS = ["| Price an offer | `estimation` | `negotiation`: before the call | pref |"]


def _orch_repo(tmp_path, files=None, skills=("estimation",), agents=(), orchestrator=True):
    """A synthetic root: bundles meaningfy-sales and meaningfy-core, a register with `negotiation`
    (bundle meaningfy-sales) and `brainstorming` (no bundle); `files` maps reference name to rows."""
    _bundles(
        tmp_path, [{"name": "meaningfy-sales", "skills": list(skills)}, {"name": "meaningfy-core"}]
    )
    for s in (*skills, *([_ORCH] if orchestrator else [])):
        _skill(tmp_path, s)
    for a in agents:
        _agent(tmp_path, a)
    deps = [
        {
            "name": "w/sales",
            "kind": "skill",
            "bundle": "meaningfy-sales",
            "skills": ["negotiation"],
        },
        {"name": "superpowers", "kind": "plugin", "skills": ["brainstorming"]},
    ]
    (tmp_path / "dependencies.yaml").write_text(yaml.safe_dump(deps), encoding="utf-8")
    refs = tmp_path / "skills" / _ORCH / "references"
    for name, rows in (
        {"meaningfy-sales.md": _SALES_ROWS, **(files or {})}.items() if orchestrator else ()
    ):
        refs.mkdir(parents=True, exist_ok=True)
        head = "| Goal | Meaningfy skill | External help | Preference |\n|---|---|---|---|\n"
        (refs / name).write_text(head + "\n".join(rows) + "\n", encoding="utf-8")
    return lint.orchestration_coverage(tmp_path)


def test_oes_tc6_skill_folder_in_no_row(tmp_path):
    assert _orch_repo(tmp_path, skills=("estimation", "ghost")) == [
        "skill-orchestration: skills/ghost is in no row; add it to skills/skill-orchestration/references/meaningfy-sales.md"
    ]


def test_oes_tc7_row_names_unregistered_external_skill(tmp_path):
    rows = [*_SALES_ROWS, "| Price | `estimation` | `negotiaton`: before the call | pref |"]
    assert _orch_repo(tmp_path, {"meaningfy-sales.md": rows}) == [
        "skill-orchestration: references/meaningfy-sales.md row 2 names 'negotiaton', which is not registered"
    ]


def test_oes_tc8_external_skill_in_another_bundles_reference(tmp_path):
    core = ["| Prepare | `estimation` | `negotiation`: before the call | pref |"]
    sales = [
        "| Price | `estimation` | | pref |"
    ]  # the name sits only in the wrong bundle's reference
    assert _orch_repo(tmp_path, {"meaningfy-core.md": core, "meaningfy-sales.md": sales}) == [
        "skill-orchestration: references/meaningfy-core.md row 1 names 'negotiation', "
        "which belongs to bundle 'meaningfy-sales'"
    ]


def test_oes_tc9_root_without_the_skill_returns_nothing(tmp_path):
    assert _orch_repo(tmp_path, skills=("estimation", "ghost"), orchestrator=False) == []


def test_oes_tc10_agent_in_column_two_passes(tmp_path):
    rows = [*_SALES_ROWS, "| Contract | `lawyer` | | pref |"]
    assert _orch_repo(tmp_path, {"meaningfy-sales.md": rows}, agents=("lawyer",)) == []


def test_oes_tc11_meaningfy_name_after_a_colon_is_not_external(tmp_path):
    rows = [
        "| Price | `estimation` | `negotiation`: with `estimation` as input; `brainstorming`: `ghost` | pref |"
    ]
    assert _orch_repo(tmp_path, {"meaningfy-sales.md": rows}) == []


def test_oes_tc13_registered_external_skill_in_no_row(tmp_path):
    rows = ["| Price | `estimation` | | pref |"]
    assert _orch_repo(tmp_path, {"meaningfy-sales.md": rows}) == [
        "skill-orchestration: 'negotiation' is registered and in no row"
    ]


def test_oes_tc14_column_two_name_neither_skill_nor_agent(tmp_path):
    rows = [*_SALES_ROWS, "| Price | `nothing` | | pref |"]
    assert _orch_repo(tmp_path, {"meaningfy-sales.md": rows}) == [
        "skill-orchestration: references/meaningfy-sales.md row 2 names 'nothing', which is not a skill or agent"
    ]


def test_oes_tc15_complete_root_returns_nothing(tmp_path):
    assert _orch_repo(tmp_path) == []


def test_oes_tc16_register_entry_without_bundle_is_free_in_any_reference(tmp_path):
    core = ["| Plan | `estimation` | `brainstorming`: before a plan | pref |"]
    assert (
        _orch_repo(tmp_path, {"meaningfy-core.md": core}) == []
    )  # and its absence elsewhere is not reported


def test_oes_tc19_backticked_plugin_skill_name_is_read_whole(tmp_path):
    rows = [
        *_SALES_ROWS,
        "| Plan | `estimation` | `superpowers:ghost`: before a plan; `superpowers:brainstorming` | pref |",
    ]
    assert _orch_repo(tmp_path, {"meaningfy-sales.md": rows}) == [
        "skill-orchestration: references/meaningfy-sales.md row 2 names 'superpowers:ghost', "
        "which is not registered"
    ]


def test_oes_tc17_reference_file_that_is_not_a_bundle(tmp_path):
    notes = ["| Note | `estimation` | | pref |"]
    assert _orch_repo(tmp_path, {"notes.md": notes}) == [
        "skill-orchestration: references/notes.md is not a bundle"
    ]


@pytest.mark.parametrize("provenance, clean", [("Meaningfy", True), ("MIT, not reviewed", False)])
def test_reference_file_of_a_meaningfy_plugin_of_the_register(tmp_path, provenance, clean):
    """The rows of a bundle that moved to another marketplace stay and name its skills; a third
    party's plugin gets no reference file, and its skills no place in column two."""
    _orch_repo(tmp_path, skills=())
    register = tmp_path / "dependencies.yaml"
    deps = yaml.safe_load(register.read_text(encoding="utf-8"))
    moved = {"name": "meaningfy-sales", "kind": "plugin", "provenance": provenance}
    register.write_text(yaml.safe_dump([*deps, {**moved, "skills": ["estimation"]}]))
    _bundles(tmp_path, [{"name": "meaningfy-core"}])
    prefix = "skill-orchestration: references/meaningfy-sales.md"
    assert lint.orchestration_coverage(tmp_path) == (
        []
        if clean
        else [
            f"{prefix} is not a bundle",
            f"{prefix} row 1 names 'estimation', which is not a skill or agent",
        ]
    )


# ---- removed `/opsx:` commands (architecture-as-docs D-4) ----
_GUIDE = "docs/modules/ROOT/pages/development/upgrading-to-5.adoc"


def _opsx(root: Path, rel: str, text: str = "run /opsx:propose first\n") -> list[tuple]:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return [(f.file, f.line, f.message) for f in lint.no_opsx_commands(root).findings]


@pytest.mark.parametrize(
    "rel",
    [
        "skills/a/SKILL.md",
        "skills/a/scripts/s.sh",
        "agents/a.md",
        "docs/bundles/b/README.md",
        "mods/navigator/README.md",
        "README.md",
        "hooks.yaml",
        "dependencies.yaml",
    ],
)
def test_no_opsx_commands(tmp_path, rel):
    assert _opsx(tmp_path, rel) == [(rel, 1, "`/opsx:propose` was removed by OpenSpec 2.0.0")]


@pytest.mark.parametrize(
    "rel",
    [
        "tests/test_x.py",
        "mods/navigator/hook.ts",
        "mods/navigator/lib/fixtures/o.jsonl",
        "mods/navigator/hook-adapter.test.ts",
        "skills/session-retrospective/scripts/x.py",
        "skills/a/node_modules/p/README.md",
        "openspec/specs/x/spec.md",
        "CHANGELOG.md",
        "tools/repo_lint/lint.py",
    ],
)
def test_no_opsx_commands_exempt_path_passes(tmp_path, rel):
    assert _opsx(tmp_path, rel) == []


def test_no_opsx_commands_exempts_only_the_guide_map_section(tmp_path):
    text = (
        "=== Move to OpenSpec 2.4.2\n\n----\n# raise the pin\n----\n\n"
        "==== The map\n\n`/opsx:apply`\n\n=== Next\n\n`/opsx:sync`\n"
    )
    assert _opsx(tmp_path, _GUIDE, text) == [
        (_GUIDE, 13, "`/opsx:sync` was removed by OpenSpec 2.0.0")
    ]


def test_no_opsx_commands_is_blocking():
    rows = contract.load_registry(contract.REGISTRY)
    assert [(r.level, r.due) for r in rows if r.id == "no_opsx_commands"] == [("blocking", None)]


# ---- generated and skipped folders (architecture-as-docs D-5) ----
def test_build_top_level_folder_is_generated(tmp_path):
    (tmp_path / "build").mkdir()
    assert lint.top_level_folders(tmp_path) == []


@pytest.mark.parametrize(
    "skipped", sorted(lint._SKIP_DIRS - {"bundles"})
)  # docs/bundles/ is real docs
def test_rules_walking_docs_skip_skipped_folders(tmp_path, skipped):
    readme = tmp_path / "docs" / skipped / "x" / "README.md"
    readme.parent.mkdir(parents=True)
    readme.write_text("run /opsx:propose, see [gone](gone.md)\n", encoding="utf-8")
    _register(tmp_path, ["docs/modules/**"])
    assert lint.doc_register_complete(tmp_path) == []
    assert lint.no_opsx_commands(tmp_path).findings == []
    assert lint.broken_links(tmp_path) == []


# ---------------------------------------- one source per record (architecture-as-docs INV-4, DEC-1)
_TABLES = "architecture/modules/architecture/examples"


def _single_source(root: Path, rel: str, text: str) -> list[tuple]:
    for name, ident in (("use-cases", "UC-W1"), ("decisions", "ADR-0001"), ("drivers", "DR-2")):
        _page(root, f"{_TABLES}/{name}.csv", f"id,title\n{ident},t\n")
    _page(root, rel, text)
    return [(f.file, f.line) for f in lint.record_single_source(root).findings]


@pytest.mark.parametrize(
    "name, text, line",
    [
        ("a.adoc", "= T\n\n== ADR-0001: one bundle\n", 3),
        ("a.adoc", "=== `UC-W1` Vault work\n", 1),
        ("a.adoc", "|===\n| Id | Title\n\n| DR-2\n| speed\n|===\n", 4),
        ("a.adoc", "|===\n| Id | Title\n| ADR-0001 | x\n|===\n", 3),
        ("a.adoc", '[cols="1,1"]\n|===\n| x\n| y\n\n| xref:d.adoc[UC-W1]\n| z\n|===\n', 6),
        ("a.md", "## DR-2 speed\n", 1),
        ("a.md", "| Id | T |\n|---|---|\n| **ADR-0001** | x |\n", 3),
    ],
)
def test_page_defining_a_record_id_is_flagged(tmp_path, name, text, line):
    rel = f"docs/modules/ROOT/pages/{name}"
    assert _single_source(tmp_path, rel, text) == [(rel, line)]


@pytest.mark.parametrize(
    "text",
    [
        "ADR-0001 and UC-W1 are cited, as DR-2 is.\n",
        "== Why ADR-0001 holds\n",
        "== UC-W12 is another id\n\n== DR-20\n",
        "|===\n| Title | Id\n\n| speed\n| DR-2\n|===\n",
        "----\n== ADR-0001\n----\n",
    ],
)
def test_page_citing_a_record_id_passes(tmp_path, text):
    assert _single_source(tmp_path, "docs/modules/ROOT/pages/a.adoc", text) == []


@pytest.mark.parametrize(
    "cols, columns",
    [
        ("3*", 3),
        ("3", 3),
        ("1,2*", 3),
        ("2*,1", 3),
        ("2*<.^1a,m", 3),
        ("1;2", 2),
        ("3a", 1),
        ("30%,~", 2),
        ("1,", 2),
    ],
)
def test_single_source_counts_the_columns_as_asciidoctor_does(tmp_path, cols, columns):
    row = "| x\n" * (columns - 1)
    text = f'[cols="{cols}"]\n|===\n| h\n{row}| ADR-0001\n{row}|===\n'
    assert _single_source(tmp_path / "first", "docs/a.adoc", text) == [("docs/a.adoc", 3 + columns)]
    if columns > 1:
        text = f'[cols="{cols}"]\n|===\n{row}| ADR-0001\n|===\n'
        assert _single_source(tmp_path / "last", "docs/a.adoc", text) == []


def test_generated_view_may_list_record_ids(tmp_path):
    text = "= Use cases\n\n// GENERATED: by `make skill-inventory`.\n\n|===\n| Id | T\n\n| UC-W1\n| x\n|===\n"
    assert _single_source(tmp_path, "docs/modules/ROOT/pages/use-cases.adoc", text) == []


def test_partly_generated_page_is_hand_written(tmp_path):
    text = "// GENERATED:bundle:summary\n// /GENERATED\n\n== ADR-0001\n"
    assert _single_source(tmp_path, "docs/modules/ROOT/pages/a.adoc", text) != []


def test_single_source_reads_only_docs_and_is_silent_without_tables(tmp_path):
    assert (
        _single_source(
            tmp_path, "architecture/modules/architecture/pages/decisions/a.adoc", "== ADR-0001\n"
        )
        == []
    )
    other = tmp_path / "other"
    _page(other, "docs/a.adoc", "== ADR-0001\n")
    assert lint.record_single_source(other).findings == []
