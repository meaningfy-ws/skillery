"""The present messages of the repository lint, whole and in order.

Written before `tools/repo_lint` is cleaned (own-code-repository-tools D-4): the other tests mostly
assert a part of a message, so each test here builds a tree where one check fires and asserts the
whole returned list. It states what the code does today.
"""

import json
from datetime import date
from pathlib import Path

import pytest
import yaml

from tests.test_repo_lint_negative import (
    _GOOD_BODY,
    _agent,
    _bundles,
    _feature,
    _good_fm,
    _skill,
    _worker,
)
from tools.repo_lint import contract, lint
from tools.repo_lint.checks import (
    agents,
    contract_checks,
    plan_shape,
    role_inventory,
    roles,
    skill_types,
    workflow_contract,
)
from tools.repo_lint.contract import CheckResult, Entry, Exempt, Finding, Report

INVENTORY = "skills/guardrails/assets/role-inventory.json"
BUDGET = "skill-budget.yaml"
OVER_BUDGET = "x" * 25000


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# ------------------------------------------------------------------ skill files
def test_description_with_an_angle_bracket_is_named_per_skill(tmp_path):
    _write(tmp_path, "skills/a/SKILL.md", "---\nname: a\ndescription: use the <tag>\n---\n")
    _write(tmp_path, "skills/b/SKILL.md", "---\nname: b\ndescription: more > less\n---\n")
    _skill(tmp_path, "c")
    assert lint.description_angle_brackets(tmp_path) == [
        "a: description contains '<' or '>'; Claude Desktop drops it as an XML tag",
        "b: description contains '<' or '>'; Claude Desktop drops it as an XML tag",
    ]


# ------------------------------------------------------------------ use cases
_USE_CASE = """# {uid} {title}

**Primary actor:** the developer · **Level:** user

**Trigger:** something happens.

The catalogue SHALL ensure that it works.
**Level:** user

**Brief Description:** d
**Stakeholders and Interests:** s
**Out of Scope:** o
**Artefacts:** a
**Evidence:** e
**Feedback Loop:** f
**Slices:** s
**Open Points:** none

- **GIVEN** a thing

#### Scenario: {uid}.MS main
- **WHEN** x
- **THEN** y

#### Scenario: {uid}.E1 extension
- **WHEN** x
- **THEN** y
{guarantee}"""
_UC = "architecture/use-cases"


def test_use_case_catalogue_reports_every_fault_of_the_form_in_order(tmp_path):
    _write(tmp_path, "facets.yaml", "facets:\n  area:\n    build: x\n")
    _skill(tmp_path, "s1")
    _agent(tmp_path, "a1")
    _write(tmp_path, f"{_UC}/bad-title/spec.md", "nothing of the form\n")
    _write(tmp_path, f"{_UC}/bad-title/catalogue.yaml", "- a list\n")
    (tmp_path / _UC / "empty").mkdir()
    good = _USE_CASE.format(uid="UC-W1", title="First thing", guarantee="- **AND** z\n")
    _write(tmp_path, f"{_UC}/first-thing/spec.md", good)
    _write(tmp_path, f"{_UC}/first-thing/catalogue.yaml", "{}\n")
    _write(
        tmp_path,
        f"{_UC}/other-name/spec.md",
        _USE_CASE.format(uid="UC-W1", title="First thing", guarantee=""),
    )
    _write(
        tmp_path,
        f"{_UC}/other-name/catalogue.yaml",
        "id: x\ntrigger: t\narea: nope\nstatus: odd\nserved_by: [a]\n",
    )
    _write(
        tmp_path,
        f"{_UC}/second-thing-use-case/spec.md",
        _USE_CASE.format(uid="UC-W2", title="Second thing", guarantee="- **AND** z\n"),
    )
    _write(
        tmp_path,
        f"{_UC}/second-thing-use-case/catalogue.yaml",
        "area: build\nstatus: covered\nserved_by:\n  agents: [a1, ghost]\n  skills: [s1, nope]\n",
    )
    bad, other, second = f"{_UC}/bad-title", f"{_UC}/other-name", f"{_UC}/second-thing-use-case"
    assert lint.use_case_catalogue(tmp_path) == [
        f"{bad}/spec.md: missing 'id'",
        f"{bad}/spec.md: missing 'title'",
        f"{bad}/spec.md: missing 'primary_actor'",
        f"{bad}/spec.md: missing 'trigger'",
        f"{bad}/spec.md: missing 'success_guarantee'",
        f"{bad}/spec.md: no '**Brief Description:**' block",
        f"{bad}/spec.md: no '**Stakeholders and Interests:**' block",
        f"{bad}/spec.md: no '**Out of Scope:**' block",
        f"{bad}/spec.md: no '**Artefacts:**' block",
        f"{bad}/spec.md: no '**Evidence:**' block",
        f"{bad}/spec.md: no '**Feedback Loop:**' block",
        f"{bad}/spec.md: no '**Slices:**' block",
        f"{bad}/spec.md: no '**Open Points:**' block",
        f"{bad}/spec.md: no Preconditions (GIVEN)",
        f"{bad}/spec.md: no Main Success Scenario (.MS)",
        f"{bad}/spec.md: no Extensions (.E)",
        f"{bad}/catalogue.yaml: not a YAML mapping",
        f"{_UC}/empty: no spec.md",
        f"{_UC}/empty: no catalogue.yaml",
        f"{_UC}/first-thing/catalogue.yaml: missing 'area'",
        f"{_UC}/first-thing/catalogue.yaml: missing 'served_by'",
        f"{_UC}/first-thing/catalogue.yaml: missing 'status'",
        f"{other}/spec.md: folder does not match the title 'First thing'",
        f"{other}/spec.md: duplicate id 'UC-W1' (also {_UC}/first-thing/spec.md)",
        f"{other}/spec.md: no Minimal Guarantees (AND under an extension's THEN) in UC-W1.E1",
        f"{other}/catalogue.yaml: 'id' belongs in spec.md only",
        f"{other}/catalogue.yaml: 'trigger' belongs in spec.md only",
        f"{other}/catalogue.yaml: area 'nope' is not in facets.yaml",
        f"{other}/catalogue.yaml: status 'odd'; allowed: covered, partial, missing",
        f"{other}/catalogue.yaml: served_by must be {{agents: [...], skills: [...]}}",
        f"{second}/spec.md: suffix '-use-case' without a capability 'openspec/specs/second-thing'",
        f"{second}/catalogue.yaml: served_by agent 'ghost' is not in agents/",
        f"{second}/catalogue.yaml: served_by skill 'nope' is not in skills/",
    ]


# ------------------------------------------------------------------ dependencies
_COMMIT = "0123456789012345678901234567890123456789"
_DEPENDENCIES = f"""- name: skills-cli
  kind: cli-tool
  source: s
  pin: "1.2.3"
  provenance: p
  used_by: u
  claude_install: c
- just a string
- name: odd
  kind: nonsense
  extra: 1
  optional: "yes"
  skills: nope
- name: srv
  kind: mcp-server
  source: s
  pin: p
  provenance: p
  used_by: u
  claude_install: c
- name: ext
  kind: plugin
  source: s
  pin: abc
  provenance: p
  used_by: u
  claude_install: "npx skills@9.9.9 add x --skill one two --yes"
  bundle: ghost
  skills: [one, Bad_Name, local, one]
- name: nob
  kind: skill
  source: s
  pin: "{_COMMIT}"
  provenance: p
  used_by: u
  claude_install: c
  bundle: 3
  skills:
    - x
"""


def test_dependencies_register_reports_every_fault_of_an_entry_in_order(tmp_path):
    _skill(tmp_path, "local")
    _bundles(tmp_path, [{"name": "b", "skills": ["local"]}])
    _write(tmp_path, "dependencies.yaml", _DEPENDENCIES)
    f = "dependencies.yaml"
    assert lint.dependencies_register(tmp_path) == [
        f"{f}: entry 'just a string' is not a mapping",
        f"{f}: 'odd' unknown key 'extra'",
        f"{f}: 'odd' missing 'source'",
        f"{f}: 'odd' missing 'pin'",
        f"{f}: 'odd' missing 'provenance'",
        f"{f}: 'odd' missing 'used_by'",
        f"{f}: 'odd' missing 'claude_install'",
        f"{f}: 'odd' 'optional' must be true or false",
        f"{f}: 'odd' kind 'nonsense'; allowed: plugin, skill, cli-tool, mcp-server, service, framework",
        f"{f}: 'odd' 'skills' must be a list",
        f"{f}: 'srv' missing 'transport' (required for an mcp-server)",
        f"{f}: 'ext' skill name 'Bad_Name' is not kebab-case",
        f"{f}: 'ext' skill 'local' is a skills/ directory of this catalogue",
        f"{f}: 'ext' skill 'one' is already listed by 'ext'",
        f"{f}: 'ext' bundle 'ghost' is not a bundle of bundles.yaml",
        f"{f}: 'ext' 'bundle' needs kind 'skill'",
        f"{f}: 'ext' 'pin' must start with a 40-character commit",
        f"{f}: 'ext' 'claude_install' names skills 'one two', not 'one Bad_Name local one'",
        f"{f}: 'ext' 'claude_install' uses skills@9.9.9, not the skills-cli pin 1.2.3",
        f"{f}: 'nob' 'bundle' must be a bundle name",
        f"{f}: 'nob' 'claude_install' must carry '#{_COMMIT}'",
        f"{f}: line 13: 'skills:' must be an inline list of bare names, `skills: [a, b]`",
        f"{f}: line 38: 'skills:' must be an inline list of bare names, `skills: [a, b]`",
    ]


def test_dependencies_register_that_is_no_list_is_one_message(tmp_path):
    _write(tmp_path, "dependencies.yaml", "name: x\n")
    assert lint.dependencies_register(tmp_path) == ["dependencies.yaml: must be a list of entries"]


# ------------------------------------------------------------------ quality files
def test_quality_files_reports_each_file_that_is_no_check(tmp_path):
    _write(tmp_path, "quality/README.md", "`a.yaml` and `semgrep/ok.yaml`\n")
    for rel in ("a.yaml", "b.json", "notes.txt", "semgrep/ok.yaml", "semgrep/ok.py"):
        _write(tmp_path, f"quality/{rel}", "x\n")
    for rel in ("semgrep/r.yml", "semgrep/x.py", "sub/README.md", "__pycache__/z.pyc"):
        _write(tmp_path, f"quality/{rel}", "x\n")
    assert lint.quality_files(tmp_path) == [
        "quality/b.json: not named in quality/README.md (write `b.json` in backticks)",
        "quality/notes.txt: not a check; allowed are .yaml, .yml, .json, .ini, "
        "a Semgrep fixture .py and the root README.md",
        "quality/semgrep/r.yml: a Semgrep rule is a .yaml file",
        "quality/semgrep/x.py: a .py is allowed only as the fixture of a rule .yaml of the same name",
        "quality/sub/README.md: a nested README.md is prose; only quality/README.md is allowed",
    ]


# ------------------------------------------------------------------ links between skills
def test_cross_skill_paths_names_the_skill_or_the_outside_target(tmp_path):
    _skill(
        tmp_path,
        "a",
        body="[x](../b/SKILL.md) [y](../../README.md#top) [z](references/r.md) "
        "[w](https://example.org) [q](#anchor)",
    )
    _skill(tmp_path, "b")
    assert lint.cross_skill_paths(tmp_path) == [
        "skills/a/SKILL.md: links into skill 'b' (../b/SKILL.md); name the skill instead",
        "skills/a/SKILL.md: links outside its skill folder (../../README.md); "
        "state the fact or name the owning skill",
    ]


# ------------------------------------------------------------------ bundles
_REQUIRING = """bundles:
  - {name: meaningfy-core, skills: [c1], requires: [x-b]}
  - {name: a, skills: [a1], requires: [b, ghost, meaningfy-core]}
  - {name: b, skills: [b1], requires: [a]}
  - {name: x-b, skills: [x1]}
"""


def test_bundle_requirements_reports_names_cycles_and_edges_in_order(tmp_path):
    _write(tmp_path, "bundles.yaml", _REQUIRING)
    _skill(tmp_path, "a1", body="**Delegates:** `b1`, `c1`, `x1`")
    _skill(tmp_path, "b1")
    _skill(tmp_path, "c1", body="**Delegates:** `a1`")
    _skill(tmp_path, "w", body="**Delegates:** `a1`")
    _skill(tmp_path, "x1")
    assert lint.bundle_requirements(tmp_path) == [
        "bundle 'a' requires unknown bundle 'ghost'",
        "bundle 'a' lists 'meaningfy-core', which is implicit",
        "'meaningfy-core' must require nothing",
        "bundle requirement cycle: a -> b -> a",
        "'a1' (a) delegates to 'x1' (x-b), but 'a' does not require 'x-b': "
        "add it to requires or reword the hand-off as Related",
        "'c1' (meaningfy-core) delegates to 'a1' (a); meaningfy-core requires nothing: "
        "reword the hand-off as Related",
    ]


def test_agent_bundle_membership_reports_each_agent_in_name_order(tmp_path):
    for name in ("s1", "s2"):
        _skill(tmp_path, name)
    _bundles(
        tmp_path,
        [
            {"name": "b1", "skills": ["s1"], "agents": ["x", "ghost"]},
            {"name": "b2", "skills": ["s2"], "agents": ["x", "y"]},
        ],
    )
    _agent(tmp_path, "x")
    _agent(
        tmp_path,
        "y",
        {"name": "y", "description": "x", "skills": ["plug:in", "stream-coding", "s1"]},
    )
    assert lint.agent_bundle_membership(tmp_path) == [
        "bundles.yaml lists agent 'ghost' but agents/ghost.md does not exist",
        "agent 'x' is in multiple bundles: b1, b2",
        "agent 'y' is in bundle 'b2' but its primary skill 's1' is not",
    ]


# ------------------------------------------------------------------ links
_REPO_URL = "https://github.com/meaningfy-ws/skillery"


def test_broken_links_of_a_markdown_file_in_reading_order(tmp_path):
    _write(tmp_path, "docs/x.md", "fine\n")
    _write(
        tmp_path,
        "README.md",
        f"[a](missing.md) [b](docs/x.md) [c]({_REPO_URL}/blob/develop/nope.md) [d](#frag) "
        f"[e](mailto:x@y) [f]({_REPO_URL}/tree/develop/docs) [g](gone/%20a.md#top)\n",
    )
    _write(tmp_path, "template/x.md", "[a](placeholder.md)\n")
    _write(tmp_path, "skills/s/references/r.md", "[a](placeholder.md)\n")
    assert lint.broken_links(tmp_path) == [
        "README.md -> missing.md",
        f"README.md -> {_REPO_URL}/blob/develop/nope.md",
        "README.md -> gone/%20a.md#top",
    ]


def test_broken_links_of_an_asciidoc_page_in_reading_order(tmp_path):
    pages = "docs/modules/ROOT/pages"
    _write(tmp_path, f"{pages}/q.adoc", "= Q\n\n== Here\n")
    _write(
        tmp_path,
        f"{pages}/p.adoc",
        "= P\n\nxref:gone.adoc[x] <<nowhere>> link:files/none.txt[f] xref:other:comp:page.adoc[s]\n"
        f"xref:q.adoc#missing[z] xref:q.adoc#here[ok] <<PLACEHOLDER>> {_REPO_URL}/blob/develop/no.md\n",
    )
    assert lint.broken_links(tmp_path) == [
        f"{pages}/p.adoc -> {_REPO_URL}/blob/develop/no.md",
        f"{pages}/p.adoc -> files/none.txt",
        f"{pages}/p.adoc -> gone.adoc",
        f"{pages}/p.adoc -> #nowhere",
        f"{pages}/p.adoc -> q.adoc#missing",
    ]


# ------------------------------------------------------------------ the lean standard
@pytest.mark.parametrize(
    "text, reason",
    [
        ("- a\n", "the top level is not a mapping of pending and over_budget"),
        ("other: 1\n", "unknown top-level key other"),
        ("pending: [a]\n", "pending and over_budget must be mappings"),
        ("pending: {a: []}\n", "a: pending needs a non-empty list of checks"),
        ("pending: {a: [nope]}\n", "a: nope is not a check (budget, pointers)"),
        ("pending: {a: [budget, budget]}\n", "a: a check is named twice"),
        ("over_budget: {a: 3}\n", "a: the reason for its exception is not text"),
        ("pending: [\n", "not valid YAML (while parsing a flow node)"),
    ],
)
def test_malformed_skill_budget_is_one_message_and_silences_the_pointers(tmp_path, text, reason):
    _skill(tmp_path, "a")
    _write(tmp_path, BUDGET, text)
    assert lint.prose_budget(tmp_path) == [f"{BUDGET}: {reason}"]
    assert lint.reference_pointers(tmp_path) == []


_SKILL_BUDGET = """pending:
  ghost: [budget]
  both: [budget, pointers]
  small: [budget]
over_budget:
  both: big
  noreason:
  within: fine
  gone: x
"""


def test_prose_budget_reports_the_file_then_each_skill_in_name_order(tmp_path):
    _write(tmp_path, BUDGET, _SKILL_BUDGET)
    _skill(tmp_path, "both", body=OVER_BUDGET)
    _skill(tmp_path, "huge", body=OVER_BUDGET)
    _write(tmp_path, "skills/huge/references/r.md", "0123456789")
    for name in ("noreason", "small", "within"):
        _skill(tmp_path, name)
    assert lint.prose_budget(tmp_path) == [
        f"{BUDGET}: ghost is not a skill",
        f"{BUDGET}: gone is not a skill",
        f"{BUDGET}: both is exempt from the budget twice (pending and over_budget)",
        f"{BUDGET}: both passes pointers; remove it from pending",
        "huge: prose is 25013 bytes (body 25003, references 10); budget 24576",
        f"{BUDGET}: noreason has no reason for its exception",
        f"{BUDGET}: small passes budget; remove it from pending",
        f"{BUDGET}: within is within budget (7 bytes); remove its exception",
    ]


_POINTING = """---
name: p
description: x
---

# Title

Read `references/guide.md` when you start: it adds the steps.

See references/other.md for more. Also [the guide](references/guide.md) e.g. here.
Open guide.md and `other.md` if stuck: it gives the rest.

- item with guide.md inside

| cell | `other.md` |
|---|---|

> quoted references/guide.md line

```text
references/guide.md
```

## See `guide.md`

## References

last line names [other](<references/other.md>)"""


def test_reference_pointers_reports_each_pointer_outside_the_form_by_line(tmp_path):
    _write(tmp_path, "skills/p/SKILL.md", _POINTING)
    _write(tmp_path, "skills/p/references/guide.md", "g\n")
    _write(tmp_path, "skills/p/references/other.md", "o\n")
    rule = '"Read <file> when <situation>: it adds <what>."'
    assert lint.reference_pointers(tmp_path) == [
        f"p: line 10: pointer to references/other.md is not {rule}",
        f"p: line 10: pointer to references/guide.md is not {rule}",
        f"p: line 13: pointer to guide.md is not {rule}",
        f"p: line 15: pointer to other.md is not {rule}",
        f"p: line 18: pointer to references/guide.md is not {rule}",
        f"p: line 24: pointer to guide.md is not {rule}",
        'p: line 26: heading "References" closes the body with a list of references',
        f"p: line 28: pointer to references/other.md is not {rule}",
    ]


# ------------------------------------------------------------------ specs
def test_groomed_spec_purpose_names_each_spec_with_the_placeholder(tmp_path):
    _write(tmp_path, "openspec/specs/a/spec.md", "## Purpose\nTBD - created by archiving x\n")
    _write(tmp_path, "openspec/specs/b/spec.md", "## Purpose\nDone.\n")
    assert lint.groomed_spec_purpose(tmp_path) == [
        "openspec/specs/a/spec.md: Purpose still holds the archive placeholder"
    ]


def test_normalize_spec_links_rewrites_the_over_deep_links_and_lists_them(tmp_path):
    _skill(tmp_path, "s")
    deep, right = "../../../../skills/s/SKILL.md", "../../../skills/s/SKILL.md"
    spec = _write(
        tmp_path,
        "openspec/specs/cap/spec.md",
        f"[a]({deep}#x) [b](../../../../nowhere/x.md) [c](../../../../skills/gone.md) [d]({right})\n",
    )
    assert lint.normalize_spec_links(tmp_path) == [f"openspec/specs/cap/spec.md: {deep} -> {right}"]
    assert spec.read_text(encoding="utf-8") == (
        f"[a]({right}#x) [b](../../../../nowhere/x.md) [c](../../../../skills/gone.md) [d]({right})\n"
    )


def test_main_with_fix_prints_each_fixed_link_first(tmp_path, capsys):
    _skill(tmp_path, "s")
    _write(tmp_path, "openspec/specs/cap/spec.md", "[a](../../../../skills/s/SKILL.md)\n")
    assert lint.main(["--fix", str(tmp_path)]) == 1
    assert capsys.readouterr().out.startswith(
        "fixed spec link: openspec/specs/cap/spec.md: ../../../../skills/s/SKILL.md -> "
        "../../../skills/s/SKILL.md\nFAIL — "
    )


def test_main_with_json_and_no_path_fails_and_says_so(capsys):
    assert lint.main(["--json"]) == 1
    assert capsys.readouterr() == ("", "--json needs a path\n")


# ------------------------------------------------------------------ agents
def test_agent_skill_alignment_names_each_unknown_skill(tmp_path):
    _skill(tmp_path, "s1")
    _agent(tmp_path, "x", {"name": "x", "skills": ["s1", "plug:in", "stream-coding", "ghost"]})
    _agent(tmp_path, "y", {"name": "y", "skills": ["nope"]})
    assert lint.agent_skill_alignment(tmp_path) == [
        "agent 'x' lists unknown skill 'ghost'",
        "agent 'y' lists unknown skill 'nope'",
    ]


def test_agents_canonical_invariant_reports_a_missing_binding_and_a_thick_pointer(tmp_path):
    _write(tmp_path, "CLAUDE.md", "<!-- gitnexus:start -->\n")
    assert lint.agents_canonical_invariant(tmp_path) == [
        "AGENTS.md is missing",
        "CLAUDE.md does not point to AGENTS.md (it must be a thin pointer)",
        "CLAUDE.md contains a gitnexus block (it lives in AGENTS.md only)",
    ]


_HOOKS = """version: 0.9.0
hooks:
  - intent: no id
  - id: a
    intent: i
    provenance: p
    bindings:
      - {mechanism: git, phase: quality}
  - id: a
    bindings:
      - {mechanism: bad, phase: worse}
      -
  - id: b
    intent: i
    provenance: p
"""


def test_hooks_inventory_shape_reports_every_fault_of_a_hook_in_order(tmp_path):
    _write(tmp_path, "VERSION", "1.0.0\n")
    _write(tmp_path, "hooks.yaml", _HOOKS)
    assert lint.hooks_inventory_shape(tmp_path) == [
        "inventory version '0.9.0' != VERSION '1.0.0'",
        "a hook has no 'id'",
        "duplicate hook id 'a'",
        "hook 'a' has no 'intent'",
        "hook 'a' has no 'provenance'",
        "hook 'a': bad mechanism 'bad'",
        "hook 'a': bad phase 'worse'",
        "hook 'a': bad mechanism 'None'",
        "hook 'a': bad phase 'None'",
        "hook 'b' has no bindings",
    ]


def test_hooks_inventory_that_is_missing_or_unparsable_is_one_message(tmp_path):
    assert lint.hooks_inventory_shape(tmp_path) == ["hooks.yaml is missing"]
    _write(tmp_path, "hooks.yaml", "hooks: [\n")
    with pytest.raises(yaml.YAMLError) as caught:
        yaml.safe_load("hooks: [\n")
    assert lint.hooks_inventory_shape(tmp_path) == [f"hooks.yaml failed to parse: {caught.value}"]


def test_mod_bindings_match_reports_intents_rules_and_plain_mods(tmp_path):
    hooks = [
        {"id": "a", "bindings": [{"mechanism": "mod"}]},
        {"id": "b", "bindings": [{"mechanism": "git"}, {"mechanism": "mod"}]},
        {"id": "plain1", "bindings": [{"mechanism": "mod"}]},
        {"id": "c", "bindings": [{"mechanism": "git"}]},
        "not a hook",
    ]
    _write(tmp_path, "hooks.yaml", yaml.safe_dump({"hooks": hooks}))
    _write(tmp_path, "mods/m/lib/strict.ts", "id: 'a', // id: 'commented'\nid: 'z',\n")
    _write(tmp_path, "mods/plain1/hooks.json", '{"hooks": {}}')
    _write(tmp_path, "mods/plain2/hooks.json", '{"hooks": {}}')
    _write(tmp_path, "mods/modular/hooks.json", '{"modules": []}')
    _write(tmp_path, "mods/broken/hooks.json", "not json")
    assert lint.mod_bindings_match(tmp_path) == [
        "hooks.yaml: mod hook 'b' has no rule in mods/*/lib/strict.ts",
        "mods/*/lib/strict.ts: rule 'z' has no mod hook in hooks.yaml",
        "mods/plain2: plain mod has no mod hook 'plain2' in hooks.yaml",
    ]


_LONG_BODY = (
    "You are the **X**.\n\n## Dispatch contract\n- **Output:** o\n- **Input:** i\n"
    "- **Refuses:** r\n\nsee .claude/settings\n" + "line\n" * 40
)
_DISORDERED_BODY = _GOOD_BODY.replace("- **Input:** a task.\n", "").replace(
    "- **Refuses:** committing.", "- **Refuses:** committing.\n- **Input:** a task."
)


def test_agent_conformance_reports_body_then_feature_per_agent(tmp_path):
    _agent(tmp_path, "v", {**_good_fm("v"), "model": "gpt"})
    _agent(tmp_path, "w", _good_fm("w"), _DISORDERED_BODY)
    _agent(tmp_path, "x", {**_good_fm(), "skills": ["cosmic-python", "other"]}, _LONG_BODY)
    _feature(tmp_path, "x", ["cosmic-python"], outline=False)
    _write(tmp_path, "agents/y.md", "no frontmatter\n")
    feature = "tests/features/agents/x.feature"
    assert lint.agent_conformance(tmp_path) == [
        "agents/w.md: dispatch contract labels are not in the order Input, Output, Side effects, Refuses",
        "agents/w.md: no tests/features/agents/w.feature",
        "agents/x.md: body is 48 lines (> 40)",
        "agents/x.md: dispatch contract has no '**Side effects:**'",
        "agents/x.md: no '## Report' section",
        "agents/x.md: body has a CLI-specific (/opsx:, /openspec-* or .claude/) reference",
        f"{feature} has no Scenario Outline with Examples",
        f"{feature} Background does not name skill 'other'",
        "agents/y.md: frontmatter is rejected (agent 'y': frontmatter is not valid YAML "
        "(no frontmatter block))",
    ]


def test_workflow_lead_reports_each_workflow_then_each_lead_without_one(tmp_path):
    human = "- **Input:** a human session.\n"
    _worker(tmp_path, "l", "lead", "host1")
    _worker(tmp_path, "m", "lead", "host2")
    _worker(tmp_path, "n", "lead", "nohost")
    _worker(tmp_path, "s", "scheduled", "host1", human)
    _worker(tmp_path, "t", "scheduled", "host2")
    _write(tmp_path, "skills/host1/assets/workflows/w.workflow.json", '{"owner": "host1"}')
    _write(
        tmp_path,
        "skills/host2/assets/workflows/v.workflow.json",
        '{"owner": "host2", "activate": {"agents": ["other"]}}',
    )
    assert lint.workflow_lead(tmp_path) == [
        "skills/host1/assets/workflows/w.workflow.json: has 2 lead agents (l, s); exactly one "
        "is required (docs/modules/ROOT/pages/development/workflows.adoc)",
        "skills/host2/assets/workflows/v.workflow.json: lead 'm' is not in its top-level "
        "activate.agents",
        "agents/n.md: a lead agent's primary skill 'nohost' hosts no workflow "
        "(docs/modules/ROOT/pages/development/agent-template.adoc)",
    ]


# ------------------------------------------------------------------ the role inventory
def test_activity_tools_table_reports_each_agent_of_a_row_in_order(tmp_path):
    rows = [
        {
            "activity": "build",
            "agents": ["lead", "ghost", "impl"],
            "use": "`Read`, `mcp__x__a`, `Bash`",
        },
        "not a row",
    ]
    _write(tmp_path, INVENTORY, json.dumps({"activities": rows}))
    _agent(tmp_path, "team-lead", {"name": "team-lead", "tools": ["Read", "Bash"]})
    _agent(tmp_path, "impl", {"name": "impl", "tools": ["mcp__*", "Read"]})
    assert lint.activity_tools_table(tmp_path) == [
        "activity-tools row 'build': agent 'team-lead' does not carry tool 'mcp__x__a'",
        "activity-tools row 'build': unknown agent 'ghost'",
        "activity-tools row 'build': agent 'impl' does not carry tool 'Bash'",
    ]


_BAD_INVENTORY = {
    "extra": 1,
    "models": {"opus": "claude-opus-9", "sonnet": "claude-sonnet-9"},
    "runs": {"w": "gpt"},
    "modes": {"r1": "loud"},
    "command_families": {"git": "not a list"},
    "every_subagent": {
        "deny_commands": [
            "str",
            {"id": "d1", "match": "x", "bogus": 1},
            {"id": "d1", "match": ["a"], "message": "m"},
        ]
    },
    "roles": {
        "r": "not an object",
        "s": {
            "model": "gpt",
            "effort": "huge",
            "spawn": "odd",
            "no_agent_reason": 3,
            "agents": "x",
            "bypass": ["nofam"],
            "tools": {"allow": "x"},
            "zzz": 1,
            "deny_commands": "no list",
        },
        "t": {},
    },
    "activities": ["x", {"activity": "a", "odd": 1}],
}


def test_role_inventory_reports_every_fault_of_the_schema_in_order(tmp_path):
    (tmp_path / "agents").mkdir()
    _write(tmp_path, INVENTORY, json.dumps(_BAD_INVENTORY))
    p = INVENTORY
    assert lint.role_inventory(tmp_path) == [
        f"{p} has unknown key 'extra'",
        f"{p} lacks required key `bundles`",
        f"{p}: `command_families` must map a family id to a list of patterns",
        f"{p}: run 'w' takes 'gpt', not one of the catalogue's models: opus, sonnet",
        f"{p}: mode 'r1' is 'loud', not one of warn, deny",
        f"{p}: every_subagent.deny_commands entry 'str' must be an object",
        f"{p}: every_subagent deny entry has unknown key 'bogus'",
        f"{p}: every_subagent deny entry 'd1' lacks `message`",
        f"{p}: every_subagent deny entry 'd1': `match` must be a list of strings",
        f"{p}: deny id 'd1' is not unique (every_subagent)",
        f"{p}: role 'r' must be an object",
        f"{p}: role 's' has unknown key 'zzz'",
        f"{p}: role 's' takes 'gpt', not one of the catalogue's models: opus, sonnet",
        f"{p}: role 's' has effort 'huge', not one of low, medium, high, xhigh, max",
        f"{p}: role 's' has spawn 'odd', not one of named, model, reason",
        f"{p}: role 's': `no_agent_reason` must be a string",
        f"{p}: role 's': `agents` must be a list of strings",
        f"{p}: role 's' bypasses 'nofam', which is not in command_families",
        f"{p}: role 's': `tools` must be an object with one key `allow`, a list of strings",
        f"{p}: role 's'.deny_commands must be a list",
        f"{p}: role 't' lacks required key `model`",
        f"{p}: role 't' lacks required key `agents`",
        f"{p}: role 't' lacks required key `spawn`",
        f"{p}: role 't' lacks required key `bypass`",
        f"{p}: role 't' lacks required key `deny_commands`",
        f"{p}: activities entry 'x' must be an object",
        f"{p}: activity 'a' has unknown key 'odd'",
        f"{p}: activity 'a' lacks `agents`",
        f"{p}: activity 'a' lacks `use`",
        f"{p}: activity 'a' lacks `fallback`",
    ]


def test_role_inventory_reports_the_wrong_kind_of_each_top_level_key(tmp_path):
    (tmp_path / "agents").mkdir()
    _skill(tmp_path, "s1")
    _bundles(tmp_path, [{"name": "b", "skills": ["s1"]}])
    doc = {
        "bundles": ["zz"],
        "models": [],
        "runs": [],
        "modes": [],
        "command_families": {},
        "every_subagent": 3,
        "roles": {},
        "activities": {},
    }
    _write(tmp_path, INVENTORY, json.dumps(doc))
    assert lint.role_inventory(tmp_path) == [
        f"{INVENTORY}: `models` must map a model alias to its pinned id",
        f"{INVENTORY}: `runs` must map a kind of work to a model alias",
        f"{INVENTORY}: `modes` must be an object of rule to mode",
        f"{INVENTORY}: `every_subagent` must be an object with `deny_commands`",
        f"{INVENTORY}: `activities` must be a list",
        f"{INVENTORY}: `bundles` differs from bundles.yaml (not in bundles.yaml: ['zz']; missing: ['b'])",
    ]
    assert lint._inventory_schema_errors(tmp_path, {**doc, "roles": []})[0] == (
        f"{INVENTORY}: `roles` must be an object of role id to row"
    )


@pytest.mark.parametrize(
    "provenance, listed, extra",
    [
        ("Meaningfy", ["b", "moved"], None),
        ("Meaningfy", ["b", "moved", "zz"], ["zz"]),
        ("MIT", ["b", "moved"], ["moved"]),
    ],
)
def test_role_inventory_may_list_a_meaningfy_plugin_of_the_register(
    tmp_path, provenance, listed, extra
):
    """The navigator governs the agents of a plugin that moved to another marketplace too."""
    _bundles(tmp_path, [{"name": "b"}])
    entry = {"name": "moved", "kind": "plugin", "provenance": provenance}
    _write(tmp_path, "dependencies.yaml", yaml.safe_dump([entry]))
    text = f"`bundles` differs from bundles.yaml (not in bundles.yaml: {extra}; missing: [])"
    assert role_inventory._inventory_bundle_errors(tmp_path, {"bundles": listed}) == (
        [f"{INVENTORY}: {text}"] if extra else []
    )


@pytest.mark.parametrize(
    "text, message",
    [
        (None, f"{INVENTORY} does not exist"),
        ("[]", f"{INVENTORY}: the top level must be an object"),
        ('{"roles": []}', f"{INVENTORY}: `roles` must be an object of role id to row"),
        (
            "{",
            f"{INVENTORY} is not valid JSON (Expecting property name enclosed in double quotes: "
            "line 1 column 2 (char 1))",
        ),
    ],
)
def test_role_inventory_that_cannot_be_read_is_one_message(tmp_path, text, message):
    (tmp_path / "agents").mkdir()
    if text is not None:
        _write(tmp_path, INVENTORY, text)
    assert lint.role_inventory(tmp_path) == [message]


def _role(model: str, names: list[str], **more: object) -> dict:
    return {
        "model": model,
        "agents": names,
        "spawn": "named",
        "bypass": [],
        "deny_commands": [],
        **more,
    }


def test_role_inventory_reports_each_agent_against_its_row(tmp_path):
    _skill(tmp_path, "s1")
    _bundles(tmp_path, [{"name": "b", "skills": ["s1"]}])
    doc = {
        "bundles": ["b"],
        "models": {"opus": "claude-opus-9", "sonnet": "claude-sonnet-9"},
        "runs": {},
        "modes": {},
        "command_families": {},
        "every_subagent": {"deny_commands": []},
        "roles": {
            "lead": _role("opus", ["a1", "dup"], effort="high", tools={"allow": ["Read", "Agent"]}),
            "worker": _role("sonnet", ["dup", "a2", "a3"]),
        },
        "activities": [],
    }
    _write(tmp_path, INVENTORY, json.dumps(doc))
    _agent(
        tmp_path,
        "a1",
        {
            "name": "a1",
            "model": "sonnet",
            "effort": "low",
            "tools": ["Read", "Bash", "Agent(x)"],
            "metadata": {"role": "worker"},
        },
    )
    _agent(tmp_path, "a2", {"name": "a2", "model": "sonnet"})
    _agent(
        tmp_path,
        "dup",
        {"name": "dup", "model": "opus", "effort": "high", "metadata": {"role": "lead"}},
    )
    _agent(tmp_path, "zed", {"name": "zed"})
    assert lint.role_inventory(tmp_path) == [
        f"{INVENTORY}: agent 'dup' stands in the `agents` of roles 'lead' and 'worker' (INV-1)",
        "agents/a1.md: metadata.role is 'worker', but agent 'a1' stands in role 'lead'",
        f"agents/a1.md: role 'lead' takes model 'opus' in {INVENTORY}, agent 'a1' declares 'sonnet'",
        f"agents/a1.md: role 'lead' takes effort 'high' in {INVENTORY}, agent 'a1' declares 'low'",
        "agents/a1.md: tool 'Bash' of agent 'a1' matches no `tools.allow` pattern of role 'lead'",
        "agents/a2.md: no metadata.role as a string (role 'worker' is its row)",
        "agents/dup.md: agent 'dup' has no `tools` list, so it inherits every tool and "
        "`tools.allow` is no ceiling for role 'lead'",
        f"agents/zed.md: agent 'zed' stands in no row's `agents` of {INVENTORY}",
    ]


def test_role_agent_or_reason_names_each_role_without_an_agent_or_a_reason(tmp_path):
    _skill(tmp_path, "s1")
    _bundles(tmp_path, [{"name": "b", "skills": ["s1"]}])
    doc = {
        "bundles": ["b"],
        "models": {"opus": "claude-opus-9", "sonnet": "claude-sonnet-9"},
        "runs": {},
        "modes": {},
        "command_families": {},
        "every_subagent": {"deny_commands": []},
        "roles": {
            "lead": _role("opus", ["a1"]),
            "idle": _role("sonnet", []),
            "blank": _role("sonnet", [], no_agent_reason="  "),
            "spare": _role("sonnet", [], no_agent_reason="played by the session"),
        },
        "activities": [],
    }
    _write(tmp_path, INVENTORY, json.dumps(doc))
    _agent(tmp_path, "a1", {"name": "a1", "model": "opus", "metadata": {"role": "lead"}})
    assert roles.role_agent_or_reason(tmp_path).findings == [
        Finding(
            INVENTORY,
            None,
            f"role '{rid}' is declared by no catalogue agent and has no `no_agent_reason`",
            f"add a non-empty `no_agent_reason` to row '{rid}', or give an agent `metadata.role: {rid}`",
        )
        for rid in ("idle", "blank")
    ]


# ------------------------------------------------------------------ removed commands, records
def _findings(rel: str, fix: str, *rows: tuple[int | None, str]) -> list[Finding]:
    return [Finding(rel, line, message, fix) for line, message in rows]


def test_no_opsx_commands_reports_each_command_by_file_and_line(tmp_path):
    guide = "docs/modules/ROOT/pages/development/upgrading-to-5.adoc"
    _skill(tmp_path, "a", body="use /opsx:new")
    _write(
        tmp_path,
        guide,
        "= Up\n\n== Move to OpenSpec 2.4.2\n/opsx:apply maps\n\n== Next\n/opsx:verify\n",
    )
    _write(tmp_path, "mods/navigator/hook.ts", "/opsx:apply\n")
    _write(tmp_path, "mods/x/fixtures/f.txt", "/opsx:apply\n")
    _write(tmp_path, "README.md", "run /opsx:apply then /opsx:archive\nfine\n/opsx:\n")
    fix = "name the `/openspec-…` skill instead (design D-4)"
    assert lint.no_opsx_commands(tmp_path) == CheckResult(
        _findings("skills/a/SKILL.md", fix, (6, "`/opsx:new` was removed by OpenSpec 2.0.0"))
        + _findings(guide, fix, (7, "`/opsx:verify` was removed by OpenSpec 2.0.0"))
        + _findings(
            "README.md",
            fix,
            (1, "`/opsx:apply` was removed by OpenSpec 2.0.0"),
            (1, "`/opsx:archive` was removed by OpenSpec 2.0.0"),
            (3, "`/opsx:` was removed by OpenSpec 2.0.0"),
        )
    )


_RECORD_PAGE = """= Title

== UC-1 The case

== About UC-1

[cols="2*"]
|===
|Id |Text
|*UC-1* |x
|see |UC-1
|ADR-2
|y
|===
== UC-10 other
"""
_RECORD_MARKDOWN = """# UC-1 heading
| ADR-2 | x |
```text
# UC-1 in code
```
text UC-1
"""


def test_record_single_source_reports_each_heading_and_first_cell_with_an_id(tmp_path):
    examples = "architecture/modules/architecture/examples"
    _write(tmp_path, f"{examples}/use-cases.csv", "id,title\nUC-1,x\n")
    _write(tmp_path, f"{examples}/decisions.csv", "id\nADR-2\n")
    _write(tmp_path, "docs/a.adoc", _RECORD_PAGE)
    _write(tmp_path, "docs/b.md", _RECORD_MARKDOWN)
    _write(tmp_path, "docs/gen.md", "GENERATED by a tool\n# UC-1 heading\n")
    _write(tmp_path, "notes/c.md", "# UC-1 heading\n")
    fix = "cite the id in prose, or generate the view from the record"
    uc, adr = "defines the record id 'UC-1'", "defines the record id 'ADR-2'"
    assert lint.record_single_source(tmp_path) == CheckResult(
        _findings("docs/a.adoc", fix, (3, uc), (10, uc), (12, adr))
        + _findings("docs/b.md", fix, (1, uc), (2, adr))
    )


_ORCH_DEPENDENCIES = """- name: ext
  kind: skill
  bundle: b2
  skills: [e1, e2]
- name: free
  skills: [f1]
- just a string
"""


def test_orchestration_coverage_reports_rows_then_skills_then_register(tmp_path):
    for name in ("skill-orchestration", "s1", "s2", "loose"):
        _skill(tmp_path, name)
    _bundles(
        tmp_path,
        [{"name": "b1", "skills": ["skill-orchestration", "s1"]}, {"name": "b2", "skills": ["s2"]}],
    )
    _write(tmp_path, "dependencies.yaml", _ORCH_DEPENDENCIES)
    refs = "skills/skill-orchestration/references"
    _write(
        tmp_path,
        f"{refs}/b1.md",
        "| Need | Skill | External |\n|---|---|---|\n"
        "| a | `s1`, `ghost` | `e1`: note `x`; `plug:f1`; `nope` |\n",
    )
    _write(tmp_path, f"{refs}/zz.md", "| h | h |\n|---|---|\n| a | `s1` |\n")
    so = "skill-orchestration:"
    assert lint.orchestration_coverage(tmp_path) == [
        f"{so} references/b1.md row 1 names 'ghost', which is not a skill or agent",
        f"{so} references/b1.md row 1 names 'e1', which belongs to bundle 'b2'",
        f"{so} references/b1.md row 1 names 'nope', which is not registered",
        f"{so} references/zz.md is not a bundle",
        f"{so} skills/loose is in no row",
        f"{so} skills/s2 is in no row; add it to {refs}/b2.md",
        f"{so} 'e2' is registered and in no row",
    ]


# ------------------------------------------------------------------ the shape of a change
_CHANGES = "openspec/changes"
_APPETITE = "## Appetite\n\n{}\n"


def _changes_tree(root: Path) -> None:
    _write(root, plan_shape.CHANGE_BUDGETS_FILE, '{"SMALL": 100, "LARGE": 1000}')
    _write(root, f"{_CHANGES}/archive/x/tasks.md", "x\n")
    _write(root, f"{_CHANGES}/a-shaping/proposal.md", "# x\n")
    _write(root, f"{_CHANGES}/b-noprop/tasks.md", "x\n")
    _write(root, f"{_CHANGES}/c-huge/proposal.md", _APPETITE.format("HUGE"))
    _write(root, f"{_CHANGES}/c-huge/design.md", "x\n")
    _write(root, f"{_CHANGES}/d-none/proposal.md", _APPETITE.format("medium sized thing"))
    _write(root, f"{_CHANGES}/d-none/tasks.md", "x\n")
    _write(root, f"{_CHANGES}/e-nopara/proposal.md", "# x\n")
    _write(root, f"{_CHANGES}/e-nopara/tasks.md", "x\n")
    _write(root, f"{_CHANGES}/f-ok/proposal.md", _APPETITE.format("SMALL"))
    _write(root, f"{_CHANGES}/f-ok/tasks.md", "x\n")
    _write(root, f"{_CHANGES}/g-big/proposal.md", _APPETITE.format("SMALL"))
    _write(root, f"{_CHANGES}/g-big/tasks.md", "x" * 100)


def test_change_budget_reports_each_change_without_a_usable_appetite(tmp_path):
    _changes_tree(tmp_path)
    declare = "declare one appetite under ## Appetite in proposal.md"
    no_para = "no budget, no appetite paragraph under ## Appetite in proposal.md"
    assert plan_shape.change_budget(tmp_path) == CheckResult(
        [
            Finding(
                f"{_CHANGES}/b-noprop",
                None,
                f"b-noprop: {no_para}",
                "add proposal.md with an appetite",
            ),
            Finding(
                f"{_CHANGES}/c-huge",
                None,
                "c-huge: HUGE has no PLAN; split it",
                "split the change, or delete design.md and tasks.md",
            ),
            Finding(
                f"{_CHANGES}/d-none",
                None,
                "d-none: no budget, the appetite is not found in proposal.md under ## Appetite "
                "(read: 'medium sized thing')",
                declare,
            ),
            Finding(f"{_CHANGES}/e-nopara", None, f"e-nopara: {no_para}", declare),
        ]
    )


def test_change_budget_note_reports_the_change_over_its_budget(tmp_path):
    _changes_tree(tmp_path)
    assert plan_shape.change_budget_note(tmp_path) == CheckResult(
        [
            Finding(
                f"{_CHANGES}/g-big",
                None,
                "g-big: 119 bytes in proposal+design+tasks, over the SMALL budget of 100 "
                "(a strong recommendation)",
                "stay within it, or say why in evidence/decisions-log.md",
            )
        ]
    )


def test_changes_without_the_budgets_file_are_one_finding_and_no_note(tmp_path):
    (tmp_path / _CHANGES / "a").mkdir(parents=True)
    rel = plan_shape.CHANGE_BUDGETS_FILE
    assert plan_shape.change_budget(tmp_path) == CheckResult(
        [
            Finding(
                rel,
                None,
                f"{rel} is missing or malformed",
                "restore the appetite to byte-budget object",
            )
        ]
    )
    assert plan_shape.change_budget_note(tmp_path) == CheckResult()


_DESIGN = """# Design
STATUS: draft
## D-1 first
See D-1, D-2 and DEC-7.
This was superseded
by D-1. Amended later.
## Delivery decisions
two D-9 and `D-8` and old design D-5, D-6
As delivered D-3.
"""


def test_plan_lint_reports_markers_then_unresolved_ids_per_file(tmp_path):
    (tmp_path / _CHANGES / "two").mkdir(parents=True)
    (tmp_path / _CHANGES / "archive" / "2026-01-01-old").mkdir(parents=True)
    _write(tmp_path, f"{_CHANGES}/one/proposal.md", "**DEC-1** decided. D-1 here.\n")
    _write(tmp_path, f"{_CHANGES}/one/design.md", _DESIGN)
    _write(tmp_path, f"{_CHANGES}/one/tasks.md", "- [ ] 1 do DEC-1 and D-4\n")
    _write(tmp_path, f"{_CHANGES}/one/evidence/decisions-log.md", "2026-01-01 · D-3 · x\n")
    design = f"{_CHANGES}/one/design.md"
    unresolved = "define it, drop it, or name the change that owns it"
    amended = "Amendment: 'Amended' or 'As delivered'"
    assert plan_shape.plan_lint(tmp_path) == CheckResult(
        [
            Finding(
                design, 2, "Banner: a STATUS banner", "delete it; history lives in the git log"
            ),
            Finding(
                design,
                7,
                "Log in design: a '## Delivery decisions' heading",
                "move it to evidence/decisions-log.md",
            ),
            Finding(design, 5, "Superseded: 'superseded by'", "rewrite the decision in place"),
            Finding(design, 6, amended, "rewrite the text in place"),
            Finding(design, 9, amended, "rewrite the text in place"),
            Finding(design, 4, "Unresolved id: D-2 is defined nowhere in the change", unresolved),
            Finding(design, 4, "Unresolved id: DEC-7 is defined nowhere in the change", unresolved),
            Finding(
                f"{_CHANGES}/one/tasks.md",
                1,
                "Unresolved id: D-4 is defined nowhere in the change",
                unresolved,
            ),
        ]
    )


_KINDS = (
    "## Kinds\n\n| Kind | x |\n|---|---|\n| `feature` | a |\n| `repair` | b |\n\n"
    "## Other\n| z | z |\n"
)


def test_shape_kind_reports_each_proposal_without_a_known_kind(tmp_path):
    _write(tmp_path, plan_shape.KINDS_FILE, _KINDS)
    (tmp_path / _CHANGES / "a").mkdir(parents=True)
    _write(tmp_path, f"{_CHANGES}/b/proposal.md", "# x\n")
    _write(tmp_path, f"{_CHANGES}/c/proposal.md", "## Kind\n\n<!-- c -->\n\n## Next\n")
    _write(tmp_path, f"{_CHANGES}/d/proposal.md", "# t\n\n## Kind\n\n**Odd.** more\n")
    _write(tmp_path, f"{_CHANGES}/e/proposal.md", "## Kind\nfeature\n")
    fix = (
        "name one kind as the first word under `## Kind`; see the kinds table "
        "in epic-planning's references/plan-shapes.md"
    )
    assert plan_shape.shape_kind(tmp_path) == CheckResult(
        [
            Finding(f"{_CHANGES}/b/proposal.md", None, "b: no `## Kind` section", fix),
            Finding(f"{_CHANGES}/c/proposal.md", 1, "c: `## Kind` is empty", fix),
            Finding(
                f"{_CHANGES}/d/proposal.md",
                3,
                "d: unknown kind 'odd'; known: feature, repair",
                fix,
            ),
        ]
    )


def test_shape_kind_without_the_kinds_table_is_one_finding(tmp_path):
    (tmp_path / _CHANGES / "a").mkdir(parents=True)
    rel = plan_shape.KINDS_FILE
    assert plan_shape.shape_kind(tmp_path) == CheckResult(
        [
            Finding(
                rel,
                None,
                f"no kinds found in the table under `## Kinds` of {rel}",
                "restore the kinds table",
            )
        ]
    )


# ------------------------------------------------------------------ skill types
def _typed(root: Path, name: str, metadata: str) -> None:
    _write(root, f"skills/{name}/SKILL.md", f"---\nname: {name}\ndescription: x\n{metadata}---\n")


def test_skill_type_declared_reports_each_skill_then_each_agent(tmp_path):
    _write(
        tmp_path, "facets.yaml", "skill_facets:\n  type:\n    methodology: m\n    knowledge: k\n"
    )
    _typed(tmp_path, "a", "metadata: {type: knowledge, invocation: x, posture: y}\n")
    _typed(tmp_path, "b", "")
    _typed(tmp_path, "c", "metadata: {type: 3}\n")
    _typed(tmp_path, "d", "metadata: {type: odd}\n")
    _typed(tmp_path, "e", "metadata: {type: methodology}\n")
    for name in ("a", "e"):
        _write(tmp_path, f"skills/{name}/assets/workflows/w.workflow.json", "{}")
    _write(tmp_path, "agents/x.md", "---\nname: x\nmetadata: {type: knowledge, posture: p}\n---\n")
    a, retired = "skills/a/SKILL.md", "remove it (skill-types DEC-2, DEC-3)"
    assert skill_types.skill_type_declared(tmp_path) == CheckResult(
        [
            Finding(a, None, "retired key metadata.invocation", retired),
            Finding(a, None, "retired key metadata.posture", retired),
            Finding(
                a,
                None,
                "owns assets/workflows/w.workflow.json but type is knowledge",
                "type: methodology, or move the workflow",
            ),
            Finding(
                "skills/b/SKILL.md",
                None,
                "missing metadata.type",
                "add type: one of methodology, knowledge",
            ),
            Finding(
                "skills/d/SKILL.md",
                None,
                "type is odd; allowed: methodology, knowledge",
                "set one value",
            ),
            Finding("agents/x.md", None, "retired key metadata.posture", retired),
            Finding(
                "agents/x.md",
                None,
                "metadata.type is for skills",
                "remove it; the agent kind is top-level type:",
            ),
        ],
        [Exempt("skills/c/SKILL.md", "non-string: metadata rule reports it")],
    )


def test_skill_type_declared_without_the_vocabulary_is_one_finding(tmp_path):
    _skill(tmp_path, "a")
    assert skill_types.skill_type_declared(tmp_path) == CheckResult(
        [Finding("facets.yaml", None, "no skill_facets.type", "add the block (D-1)")]
    )


# ------------------------------------------------------------------ the registry's own rows
_REGISTRY = """checks:
  - {id: a, level: blocking}
  - {id: b, level: loud}
  - {id: c}
  - {id: d, level: advisory}
  - {id: e, level: advisory, owner: me, due: soon}
  - {id: f, level: advisory, owner: me, due: 2027-01-31}
  - just a string
"""


def test_check_declares_level_reports_each_row_in_file_order(tmp_path):
    rel = contract_checks.REGISTRY_REL
    _write(tmp_path, rel, _REGISTRY)
    level = "to one of blocking, advisory"
    assert contract_checks.check_declares_level(tmp_path) == CheckResult(
        [
            Finding(rel, None, "row b has level 'loud'", f"set `level:` of row b {level}"),
            Finding(rel, None, "row c has no valid level", f"set `level:` of row c {level}"),
            Finding(rel, None, "row d is advisory without `owner`", "add `owner: <name>` to row d"),
            Finding(rel, None, "row d is advisory without `due`", "add `due: YYYY-MM-DD` to row d"),
            Finding(
                rel,
                None,
                "row e has `due` 'soon', not an ISO date",
                "set `due:` of row e to YYYY-MM-DD",
            ),
        ]
    )


# ------------------------------------------------------------------ agent frontmatter and contract
_AGENT_DOC = "docs/modules/ROOT/pages/development/agent-template.adoc"
_AGENT_SCHEMA = "type: object\nrequired: [name, description]\n"


def test_agent_frontmatter_reports_schema_then_cross_field_per_agent(tmp_path):
    _write(tmp_path, agents.SCHEMA_REL, _AGENT_SCHEMA)
    _agent(
        tmp_path,
        "a",
        {
            "name": "other",
            "description": "Does <example> things",
            "type": "lead",
            "omitClaudeMd": True,
            "model": "opus",
        },
    )
    _agent(tmp_path, "b", {"name": "b", "tools": ["Read"]})
    _write(tmp_path, "agents/c.md", "no frontmatter\n")
    a_fix = f"fix the frontmatter of agents/a.md ({_AGENT_DOC})"
    assert agents.agent_frontmatter(tmp_path) == CheckResult(
        [
            Finding("agents/a.md", None, message, a_fix)
            for message in (
                "no 'tools' list and 'disallowedTools' does not deny 'Agent'",
                "'omitClaudeMd' is only for delegated agents "
                "(a lead keeps the project instructions)",
                "name 'other' does not match the filename",
                "description must say when to use the agent ('Use when …')",
                "description carries <example> blocks; examples belong in "
                "tests/features/agents/a.feature",
                "a lead agent's description must say 'Not for delegation'",
            )
        ]
        + [
            Finding(
                "agents/b.md",
                None,
                "frontmatter $: 'description' is a required property",
                f"match {agents.SCHEMA_REL} ({_AGENT_DOC})",
            ),
            Finding(
                "agents/c.md",
                None,
                "frontmatter is rejected (agent 'c': frontmatter is not valid YAML "
                "(no frontmatter block))",
                f"fix the frontmatter of agents/c.md ({_AGENT_DOC})",
            ),
        ]
    )


def test_agent_frontmatter_without_a_usable_schema_is_one_finding(tmp_path):
    rel = agents.SCHEMA_REL
    _agent(tmp_path, "a")
    _write(tmp_path, rel, "- a list\n")
    assert agents.agent_frontmatter(tmp_path) == CheckResult(
        [
            Finding(
                rel,
                None,
                f"{rel} missing or unparseable: not a mapping",
                f"restore a parseable JSON Schema at {rel}",
            )
        ]
    )


def test_agent_mcp_deferred_reports_the_agent_listing_an_mcp_tool_alone(tmp_path):
    _agent(tmp_path, "m", {"name": "m", "tools": ["mcp__x__y", "Read"]})
    _agent(tmp_path, "n", {"name": "n", "tools": ["mcp__x__y", "ToolSearch"]})
    _agent(tmp_path, "o", {"name": "o"})
    _write(tmp_path, "agents/p.md", "no frontmatter\n")
    assert agents.agent_mcp_deferred(tmp_path) == CheckResult(
        [
            Finding(
                "agents/m.md",
                None,
                "lists an MCP tool without 'ToolSearch' (every MCP definition loads at start)",
                "add 'ToolSearch' to the tools of agents/m.md, which keeps the definitions as "
                f"names ({_AGENT_DOC})",
            )
        ]
    )


def _contract_body(*lines: str) -> str:
    return "## Dispatch contract\n" + "".join(f"- {line}\n" for line in lines)


def _lead(name: str, skills: list[str]) -> dict[str, object]:
    return {**_good_fm(name), "type": "lead", "skills": skills}


def test_agent_iteration_contract_reports_goal_stop_and_phases_per_agent(tmp_path):
    phases = {"phases": [{"id": "p1"}, {"id": "p2"}, {"id": "p3"}]}
    _write(tmp_path, "skills/host/assets/workflows/w.workflow.json", json.dumps(phases))
    _write(tmp_path, "skills/broken/assets/workflows/w.workflow.json", "{}")
    stop = "**Stop:** when told."
    _agent(tmp_path, "a", _good_fm("a"), _contract_body("**Input:** x"))
    _agent(tmp_path, "b", _good_fm("b"), _contract_body("**Goal:** do it.", stop))
    whole = "**Goal:** covers `p1` to `p3`, done when x."
    _agent(tmp_path, "c", _lead("c", ["host"]), _contract_body(whole, stop))
    no_phase = "**Goal:** done when all is fine."
    _agent(tmp_path, "d", _lead("d", ["host"]), _contract_body(no_phase, stop))
    _agent(tmp_path, "e", _lead("e", ["plug:x", "nohost"]), _contract_body(no_phase, stop))
    _agent(tmp_path, "f", _lead("f", ["broken"]), _contract_body(no_phase, stop))
    _write(tmp_path, "agents/g.md", "no frontmatter\n")
    rows = [
        ("a", "dispatch contract has no '**Goal:**' (add a Goal naming what one session covers)"),
        ("a", "dispatch contract has no '**Stop:**' (say when the agent stops and returns)"),
        ("b", "goal has no 'done when' (say when the goal is reached)"),
        ("c", "goal spans the whole workflow w"),
        ("d", "goal names no phase of w"),
    ]
    assert agents.agent_iteration_contract(tmp_path) == CheckResult(
        [
            Finding(
                f"agents/{name}.md",
                None,
                message,
                f"fix the dispatch contract of agents/{name}.md ({_AGENT_DOC})",
            )
            for name, message in rows
        ]
    )


# ------------------------------------------------------------------ workflow files
_WF_SCHEMA = workflow_contract.SCHEMA_REL
_WORKFLOW_SCHEMA = """type: object
required: [name]
properties:
  phases: {type: array}
$defs:
  override:
    type: object
    required: [extends]
"""


def _workflow(root: Path, skill: str, name: str, text: str) -> str:
    rel = f"skills/{skill}/assets/workflows/{name}.workflow.json"
    _write(root, rel, text)
    return rel


def test_workflow_schema_reports_the_first_error_of_each_file(tmp_path):
    _write(tmp_path, _WF_SCHEMA, _WORKFLOW_SCHEMA)
    bad = _workflow(tmp_path, "a", "bad", "not json")
    noname = _workflow(tmp_path, "a", "noname", "{}")
    _workflow(tmp_path, "a", "ok", '{"name": "x"}')
    deep = _workflow(tmp_path, "b", "deep", '{"name": "x", "phases": 3}')
    _write(tmp_path, "docs/navigator/o.workflow.json", "{}")
    fix = f"fix the file to match {_WF_SCHEMA}"
    assert workflow_contract.workflow_schema(tmp_path) == CheckResult(
        [
            Finding(
                bad,
                None,
                "not valid JSON: Expecting value: line 1 column 1 (char 0)",
                "make the file one valid JSON object",
            ),
            Finding(noname, None, "$: 'name' is a required property", fix),
            Finding(deep, None, "$.phases: 3 is not of type 'array'", fix),
            Finding(
                "docs/navigator/o.workflow.json",
                None,
                "$: 'extends' is a required property",
                fix,
            ),
        ]
    )


@pytest.mark.parametrize(
    "schema, finding",
    [
        (
            "- a list\n",
            Finding(
                _WF_SCHEMA,
                None,
                f"{_WF_SCHEMA} missing or unparseable: not a mapping",
                f"create {_WF_SCHEMA}, the one workflow schema",
            ),
        ),
        (
            "type: 3\n",
            Finding(
                _WF_SCHEMA,
                None,
                "not a valid JSON Schema: $.type: 3 is not valid under any of the given schemas",
                "correct the schema; no workflow file is checked until it is valid",
            ),
        ),
        (
            "type: object\n",
            Finding(
                _WF_SCHEMA,
                None,
                "has no $defs/override, the form of a repository's own file",
                "add $defs/override; no workflow file is checked without it",
            ),
        ),
        (
            _WORKFLOW_SCHEMA,
            Finding(
                workflow_contract.DEFAULTS_GLOB,
                None,
                "no default workflow file matches this path",
                "restore the files, or correct DEFAULTS_GLOB when they moved",
            ),
        ),
    ],
)
def test_workflow_schema_that_cannot_judge_a_file_is_one_finding(tmp_path, schema, finding):
    _write(tmp_path, _WF_SCHEMA, schema)
    assert workflow_contract.workflow_schema(tmp_path) == CheckResult([finding])


def test_workflow_schema_with_a_dangling_ref_stops_at_the_first_file(tmp_path):
    _write(tmp_path, _WF_SCHEMA, "$ref: '#/$defs/nope'\n$defs:\n  override: {}\n")
    _workflow(tmp_path, "a", "one", "{}")
    _workflow(tmp_path, "a", "two", "{}")
    assert workflow_contract.workflow_schema(tmp_path) == CheckResult(
        [
            Finding(
                _WF_SCHEMA,
                None,
                "a $ref does not resolve: PointerToNowhere: '/$defs/nope' does not exist within "
                "{'$ref': '#/$defs/nope', '$defs': {'override': {}}}",
                "correct the $ref",
            )
        ]
    )


def test_workflow_decision_policy_names_each_workflow_without_escalate(tmp_path):
    named = _workflow(tmp_path, "a", "w", '{"name": "n1"}')
    unnamed = _workflow(tmp_path, "b", "v", '{"decisions": {}}')
    _workflow(tmp_path, "c", "u", '{"decisions": []}')
    _workflow(tmp_path, "d", "t", '{"decisions": {"escalate": []}}')
    _workflow(tmp_path, "e", "s", "[]")
    fix = "add `decisions: {escalate: [...]}` naming what goes to the developer"
    assert workflow_contract.workflow_decision_policy(tmp_path) == CheckResult(
        [
            Finding(named, None, "workflow 'n1' has no `decisions.escalate`", fix),
            Finding(unnamed, None, f"workflow '{unnamed}' has no `decisions.escalate`", fix),
        ]
    )


_REFS_WORKFLOW = {
    "name": "wf",
    "phases": [
        {
            "id": "p1",
            "loads": ["s1", "s1/missing.md", "/x", "far", "ext", "free", "ghost", 3],
            "proponent": "lead",
            "opponent": {"role": "nobody", "none_yet": "nowhere"},
            "next": [
                {"phase": "p2"},
                {"phase": "gone"},
                {"phase": "wf:p2"},
                {"phase": "other:p9"},
                "str",
            ],
        },
        {"id": "p2", "proponent": "ghost-role", "opponent": {"none_yet": "real-change"}},
        {"proponent": 3, "opponent": {"none_yet": "epic-1"}, "next": [{"phase": "nope"}]},
        "str",
    ],
}
_REFS_DEPENDENCIES = (
    "- name: ext\n  kind: skill\n  bundle: b2\n  skills: [e1]\n- name: free\n  kind: skill\n- str\n"
)


def test_workflow_refs_resolve_reports_loads_roles_and_next_per_phase(tmp_path):
    for name in ("c1", "own", "s1", "far", "lone"):
        _skill(tmp_path, name)
    _bundles(
        tmp_path,
        [
            {"name": "meaningfy-core", "skills": ["c1"]},
            {"name": "b1", "skills": ["own", "s1"]},
            {"name": "b2", "skills": ["far"]},
        ],
    )
    _write(tmp_path, "dependencies.yaml", _REFS_DEPENDENCIES)
    roles, roadmap = workflow_contract.ROLES_REL, workflow_contract.ROADMAP_REL
    _write(tmp_path, roles, '{"roles": {"lead": {}}}')
    _write(tmp_path, roadmap, "initiatives:\n  - epics:\n      - id: epic-1\n  - str\n")
    (tmp_path / _CHANGES / "real-change").mkdir(parents=True)
    rel = _workflow(tmp_path, "own", "w", json.dumps(_REFS_WORKFLOW))
    lone = _workflow(tmp_path, "lone", "l", '{"phases": [{"id": "q", "loads": ["s1"]}]}')
    no_load = "which is no skills/ folder, no file under one and no external of dependencies.yaml"
    load_fix = "name an existing skill, a file under it or a dependencies.yaml skill"
    reach_fix = "drop the load, or ask the owner to require the bundle"
    role_fix = f"use a key of `roles` in {roles}"
    no_next = "is no phase of this file and no `<workflow>:<phase>` of a default file"
    next_fix = "name a phase id of the file, or `<workflow>:<phase>`"
    rows = [
        (f"phase 'p1' loads 's1/missing.md', {no_load}", load_fix),
        (f"phase 'p1' loads '/x', {no_load}", load_fix),
        ("phase 'p1' loads 'far' (b2), not required by b1", reach_fix),
        ("phase 'p1' loads 'ext' (b2), not required by b1", reach_fix),
        (f"phase 'p1' loads 'ghost', {no_load}", load_fix),
        (f"phase 'p1' opponent role 'nobody' is not a role of {roles}", role_fix),
        (
            f"phase 'p1' none_yet 'nowhere' is no change folder (not archive) and no epic of "
            f"{roadmap}",
            f"name the EPIC that will fill the opponent, in {_CHANGES} or {roadmap}",
        ),
        (f"phase 'p1' next.phase 'gone' {no_next}", next_fix),
        (f"phase 'p1' next.phase 'other:p9' {no_next}", next_fix),
        (f"phase 'p2' proponent 'ghost-role' is not a role of {roles}", role_fix),
        (f"phase '2' next.phase 'nope' {no_next}", next_fix),
    ]
    assert workflow_contract.workflow_refs_resolve(tmp_path) == CheckResult(
        [Finding(rel, None, message, fix) for message, fix in rows],
        [Exempt(lone, "owning skill in no bundle")],
    )


def test_workflow_refs_resolve_reports_each_missing_register_once(tmp_path):
    phase = {"id": "p", "loads": ["ghost", "more"], "proponent": "x", "opponent": {"none_yet": "y"}}
    _workflow(tmp_path, "own", "w", json.dumps({"phases": [phase, phase]}))
    assert workflow_contract.workflow_refs_resolve(tmp_path) == CheckResult(
        [
            Finding(
                name,
                None,
                f"{name} missing or unparseable: [Errno 2] No such file or directory: "
                f"'{tmp_path / name}'",
                f"restore {name}; references that need it are not checked",
            )
            for name in (
                "dependencies.yaml",
                workflow_contract.ROLES_REL,
                workflow_contract.ROADMAP_REL,
            )
        ]
    )


# ------------------------------------------------------------------ the runner's text
def _legacy(message: str) -> CheckResult:
    return CheckResult([Finding("", None, message, None)])


def _report() -> Report:
    crash = Finding("", None, "check crashed: X: y", "fix the check so it does not raise")
    row = CheckResult(
        [Finding("f.md", 3, "wrong", "fix it"), Finding("g.md", None, "wrong2", "fix2")],
        [Exempt("h.md", "why")],
    )
    return Report(
        [
            Entry("legacy_check", None, "blocking", True, _legacy("bad thing")),
            Entry("note label", None, "advisory", True, _legacy("a note")),
            Entry("row-a", "REQ-1", "blocking", False, row),
            Entry("row-b", None, "advisory", False, _legacy("soft"), "me", "2020-01-01"),
            Entry("row-c", None, "advisory", False, CheckResult([crash])),
            Entry("row-d", None, "blocking", False, CheckResult()),
        ]
    )


_TEXT = """FAIL — 4 problem(s):
  - legacy_check: bad thing
  - row-a [REQ-1]: f.md:3: wrong — fix: fix it
  - row-a [REQ-1]: g.md: wrong2 — fix: fix2
  - row-c: check crashed: X: y — fix: fix the check so it does not raise

(assist) 1 duplicate-fact candidate(s) for manual G-DUP review:
  ? dup one

(assist) 1 note label note(s) — non-blocking:
  ? a note

(assist) 1 row-b note(s) — non-blocking:
  ? row-b: soft
(assist) row-a: 1 exempt: h.md (why)
"""


def test_render_text_prints_problems_candidates_notes_and_exemptions():
    assert contract.render_text(_report(), ["dup one"]) == _TEXT


def test_blocking_findings_are_those_of_blocking_and_crashed_entries():
    report = _report()
    assert [f.message for f in report.blocking_findings] == [
        "bad thing",
        "wrong",
        "wrong2",
        "check crashed: X: y",
    ]
    assert report.exit_code == 1


def test_json_object_gives_each_entry_its_status_and_overdue_from_the_run_date(monkeypatch):
    monkeypatch.setenv("REPO_LINT_DATE", "2026-01-01")
    checks = contract.to_json_object(_report())["checks"]
    assert [(c["id"], c["status"], c["overdue"]) for c in checks] == [
        ("legacy_check", "fail", False),
        ("note label", "note", False),
        ("row-a", "fail", False),
        ("row-b", "note", True),
        ("row-c", "fail", False),
        ("row-d", "pass", False),
    ]


class _FixedDay(date):
    @classmethod
    def today(cls) -> "_FixedDay":
        return cls(2030, 1, 2)


def test_run_date_is_today_without_the_variable_or_with_an_empty_one(monkeypatch):
    monkeypatch.setattr(contract, "date", _FixedDay)
    monkeypatch.delenv("REPO_LINT_DATE", raising=False)
    assert contract._run_date() == "2030-01-02"
    monkeypatch.setenv("REPO_LINT_DATE", "")
    assert contract._run_date() == "2030-01-02"
