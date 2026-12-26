# Comparison of stage 5

The body comparison of design.md D-7, run on 2026-12-26 with Python 3.14.3 (the `.venv` of the
worktree, for both sides). Base: c1b1f32c, the commit of `origin/develop` the stage branched from,
in a temporary checkout (`git worktree add --detach`, under the temporary directory) removed after
the run. Head: 1455ea94, task 5.8.

## The body command

Run once at the base and once at the head, each from the root of its checkout:

```
python -c "import ast,hashlib,inspect,textwrap,tools.repo_lint.lint as l;[print(n,hashlib.sha256(ast.dump(ast.parse(textwrap.dedent(inspect.getsource(f)))).encode()).hexdigest()) for n,f in sorted(vars(l).items()) if inspect.isfunction(f)]"
```

| Side | Exit | Lines | sha256 of the output |
|---|---|---|---|
| Base c1b1f32c | 0 | 129 | `55d012506602cc4c11b3fb336b3f5c6e8ed1cf6e5963b929a903ae0f46bd4b9e` |
| Head 1455ea94 | 0 | 129 | `55d012506602cc4c11b3fb336b3f5c6e8ed1cf6e5963b929a903ae0f46bd4b9e` |

`diff` of the two outputs: empty, exit 0. No function body changed. The 129 lines are the 126
functions of the lint and three imported functions (`dataclass`, `TypedDict`, `unquote`).

Two further checks, not asked by D-7. Every top-level name of the base `lint.py` has the same
`ast.dump` in its new module, one excepted: the allowed paths of the retired-name check, which gain
`tools/repo_lint/checks/retired.py` (task 5.8). Every non-blank line of the base `lint.py`,
comments included, is present at the head in `lint.py`, `reading.py` or a new check module; the one
line that differs is an import line (`Iterable, Iterator`, now two lines in the `x as x` form).

## The module of each moved function

`lint.<name>.__module__` at the head; none is defined in `lint.py`, which defines only `main`
(`grep -c '^def ' tools/repo_lint/lint.py` prints 1; `EV/compare-4.md` names no function kept listed).

| Module | Task | Functions |
|---|---|---|
| `tools.repo_lint.reading` | 5.2 | 14: `_read`, `_bundle_list`, `_marketplace_skills`, `_skill_paths`, `_skill_dirs`, `_skill_md`, `_frontmatter`, `_iter_text_files`, `_is_frozen`, `_bundle_membership`, `_primary_skill`, `_adoc_prose`, `_body`, `_agent_skill_lists` |
| `tools.repo_lint.checks.skill_files` | 5.3 | 10: `missing_skill_dirs`, `frontmatter_present_errors`, `frontmatter_errors`, `frontmatter_keys`, `description_too_long`, `description_angle_brackets`, `skill_size_report`, `frontmatter_strict_yaml`, `name_mismatch`, `skill_too_long` |
| `tools.repo_lint.checks.catalogue` | 5.3 | 21: `facets_declared`, `_use_case_folders`, `_use_case_facts`, `_use_case_body`, `_use_case_title_errors`, `_use_case_fact_errors`, `_served_by_errors`, `use_case_catalogue`, `use_case_coverage`, `dependencies_register`, `_dep_bundle`, `_dep_commands`, `_dep_skills`, `_roadmap_ids`, `use_case_changes_registered`, `top_level_folders`, `quality_files`, `_quality_file_errors`, `_register_views`, `doc_register_complete`, `readme_inventory_gaps` |
| `tools.repo_lint.checks.bundles` | 5.4 | 8: `bundle_requirements`, `_requirement_name_errors`, `_requirement_cycles`, `_delegation_errors`, `expected_bundle_membership`, `agent_bundle_membership`, `_primary_skill_errors`, `bundle_gates` |
| `tools.repo_lint.checks.links` | 5.4 | 9: `_is_illustrative`, `_adoc_section_id`, `_adoc_anchors`, `_xref_pages`, `_broken_repo_links`, `_broken_adoc_refs`, `broken_links`, `groomed_spec_purpose`, `normalize_spec_links` |
| `tools.repo_lint.checks.lean` | 5.5 | 12: `_skill_budget`, `_budget_entry_error`, `_prose_size`, `_unquoted`, `_closed`, `_cell_blocks`, `_body_blocks`, `_sentences`, `_marked_line`, `_pointer_errors`, `prose_budget`, `reference_pointers` |
| `tools.repo_lint.checks.ownership` | 5.5 | 9: `cross_skill_paths`, `orphan_agent_references`, `orphan_path_mentions`, `duplicate_fact_candidates`, `ownership_claim_report`, `boundary_section_present`, `agent_skill_alignment`, `_related_map`, `reciprocal_related_report` |
| `tools.repo_lint.checks.foundation` | 5.6 | 12: `wip_isolation`, `_procedures`, `procedure_preload`, `agents_canonical_invariant`, `hooks_inventory_shape`, `_hook_errors`, `mod_bindings_match`, `body_agnosticism`, `activity_tools_table`, `binding_size`, `_orchestration_rows`, `orchestration_coverage` |
| `tools.repo_lint.checks.agent_standard` | 5.6 | 9: `_grants_agent`, `_agent_body_errors`, `_agent_feature_errors`, `agent_conformance`, `agent_persona`, `_lead_workers`, `workflow_lead`, `_criteria_ok`, `workflow_criteria` |
| `tools.repo_lint.checks.role_inventory` | 5.7 | 13: `_str_list`, `_deny_errors`, `_role_errors`, `_inventory_schema_errors`, `_activity_errors`, `_inventory_bundle_errors`, `_role_inventory`, `_tool_allowed`, `role_inventory`, `_agent_row_errors`, `_agent_roles`, `_appetite_paragraph`, `_appetite_of` |
| `tools.repo_lint.checks.retired` | 5.8 | 8: `opencode_retired`, `no_opsx_commands`, `_record_ids`, `_cells`, `_column_count`, `_adoc_entries`, `_markdown_entries`, `record_single_source` |
| `tools.repo_lint.lint` | stays | 1: `main` |

Placement where D-7 left a choice: `bundle_gates` is in `bundles.py`; it uses no helper of another
module. `AGENT_TOOL` and `_grants_agent` have no user inside the lint (`checks/agents.py` reads them
through `lint`) and went with the check defined above them, to `agent_standard.py`. No function is
left without a user by the split beyond those two, which had none inside `lint.py` at the base.

Names that functions of two new modules use, moved to `reading.py` (5.2): `_body`,
`_agent_skill_lists`, `_bundle_membership`, `_primary_skill`, `_INSTALLED_FOLDERS`, and the six the
search found: `_ADOC_VERBATIM`, `_adoc_prose`, `_FENCE`, `_HEADING`, `_CLI_ISM`, `ROLE_INVENTORY`.
None was found later, in 5.3 to 5.8. No new check module imports `lint` or another new check
module; each imports first in a fresh interpreter.

## The lists (D-9)

- `ruff.toml` and `mypy.ini` are unchanged between base and head (`git diff c1b1f32c -- ruff.toml
  mypy.ini` is empty).
- Still listed in area 4, as at the end of stage 4: `tools/repo_lint/contract.py` for `DTZ011` in
  `ruff.toml`. `mypy.ini` holds no section of `tools/repo_lint`.
- New modules: `tools/repo_lint/reading.py` and, under `tools/repo_lint/checks/`, `skill_files.py`,
  `catalogue.py`, `bundles.py`, `links.py`, `lean.py`, `ownership.py`, `foundation.py`,
  `agent_standard.py`, `role_inventory.py`, `retired.py`. None enters a list: `ruff check
  tools/repo_lint` exits 0 and `mypy` reports no issue in 63 source files.

## Left unchanged, and what was not

- Bodies and their order: unchanged (the command above).
- Changed on purpose: the allowed paths of the retired-name check gain one path (5.8); the three
  patches of `_bundle_list` in `tests/test_repo_lint_budget.py` are retargeted to
  `checks.role_inventory`, with one import line added (5.7, D-3's exception); the docstring of
  `checks/__init__.py` states both result shapes (5.8).
- `lint.py` keeps the 12 imported names of the name test in the `x as x` form, and no longer
  imports the modules it does not use (`csv`, `fnmatch`, `json`, `os`, `re`, `subprocess`, `yaml`,
  `skill_inventory`, `bundle_gen`, `roadmap_derive`); the name test holds no module.
- Blank lines between statements were set by `ruff format`; import blocks were sorted by Ruff.

## Gates at the head

- `make validate`, through `quiet-gate.sh`: `PASS make validate @b03295e+dirty log:.gates/stage-5.log`
  (run on the staged files of 5.8, committed unchanged as 1455ea94).
- The lint tests and the name test: 637 passed, after each task.
