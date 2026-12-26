"""Repository self-consistency guardrail.

The repo embodies its own cosmic-python thesis: a thin read layer (bundles.yaml
via tools.bundle_gen + skill files) feeds pure check functions; ``main`` is the
entrypoint. Each public ``*_errors``/``*_gaps``/``*_mismatch`` function returns
a list of human-readable problems ([] == clean) so checks compose and test
trivially.
"""

from __future__ import annotations

import sys
from collections.abc import Iterable as Iterable
from collections.abc import Iterator as Iterator
from dataclasses import dataclass as dataclass
from functools import partial as partial
from pathlib import Path
from typing import TypedDict as TypedDict
from urllib.parse import unquote as unquote

from tools.repo_lint import contract
from tools.repo_lint.checks.agent_standard import _AGENT_FEATURES as _AGENT_FEATURES
from tools.repo_lint.checks.agent_standard import _CONTRACT_LABELS as _CONTRACT_LABELS
from tools.repo_lint.checks.agent_standard import _FENCED as _FENCED
from tools.repo_lint.checks.agent_standard import _INPUT_BULLET as _INPUT_BULLET
from tools.repo_lint.checks.agent_standard import _MODEL_ALIAS_ERROR as _MODEL_ALIAS_ERROR
from tools.repo_lint.checks.agent_standard import _PERSONA as _PERSONA
from tools.repo_lint.checks.agent_standard import _ROLE_LINE as _ROLE_LINE
from tools.repo_lint.checks.agent_standard import _SKILLS_STEP as _SKILLS_STEP
from tools.repo_lint.checks.agent_standard import AGENT_TOOL as AGENT_TOOL
from tools.repo_lint.checks.agent_standard import CRITERIA_KEYS as CRITERIA_KEYS
from tools.repo_lint.checks.agent_standard import HUMAN_SESSION as HUMAN_SESSION
from tools.repo_lint.checks.agent_standard import LEAD_TYPE as LEAD_TYPE
from tools.repo_lint.checks.agent_standard import MAX_AGENT_BODY_LINES as MAX_AGENT_BODY_LINES
from tools.repo_lint.checks.agent_standard import SCHEDULED_TYPE as SCHEDULED_TYPE
from tools.repo_lint.checks.agent_standard import _agent_body_errors as _agent_body_errors
from tools.repo_lint.checks.agent_standard import _agent_feature_errors as _agent_feature_errors
from tools.repo_lint.checks.agent_standard import _criteria_ok as _criteria_ok
from tools.repo_lint.checks.agent_standard import _grants_agent as _grants_agent
from tools.repo_lint.checks.agent_standard import _lead_workers as _lead_workers
from tools.repo_lint.checks.agent_standard import agent_conformance as agent_conformance
from tools.repo_lint.checks.agent_standard import agent_persona as agent_persona
from tools.repo_lint.checks.agent_standard import workflow_criteria as workflow_criteria
from tools.repo_lint.checks.agent_standard import workflow_lead as workflow_lead
from tools.repo_lint.checks.bundles import _ON_TRAIL as _ON_TRAIL
from tools.repo_lint.checks.bundles import _VISITED as _VISITED
from tools.repo_lint.checks.bundles import CORE_BUNDLE as CORE_BUNDLE
from tools.repo_lint.checks.bundles import _delegation_errors as _delegation_errors
from tools.repo_lint.checks.bundles import _primary_skill_errors as _primary_skill_errors
from tools.repo_lint.checks.bundles import _requirement_cycles as _requirement_cycles
from tools.repo_lint.checks.bundles import _requirement_name_errors as _requirement_name_errors
from tools.repo_lint.checks.bundles import agent_bundle_membership as agent_bundle_membership
from tools.repo_lint.checks.bundles import bundle_gates as bundle_gates
from tools.repo_lint.checks.bundles import bundle_requirements as bundle_requirements
from tools.repo_lint.checks.bundles import expected_bundle_membership as expected_bundle_membership
from tools.repo_lint.checks.catalogue import _COMMIT as _COMMIT
from tools.repo_lint.checks.catalogue import _DEP_BUNDLE as _DEP_BUNDLE
from tools.repo_lint.checks.catalogue import _DEP_OPTIONAL as _DEP_OPTIONAL
from tools.repo_lint.checks.catalogue import _DEP_REQUIRED as _DEP_REQUIRED
from tools.repo_lint.checks.catalogue import _DEP_SKILLS as _DEP_SKILLS
from tools.repo_lint.checks.catalogue import _FIXTURE_SUFFIX as _FIXTURE_SUFFIX
from tools.repo_lint.checks.catalogue import _GENERATED_FOLDERS as _GENERATED_FOLDERS
from tools.repo_lint.checks.catalogue import _KEBAB as _KEBAB
from tools.repo_lint.checks.catalogue import _MCP_SERVER_KIND as _MCP_SERVER_KIND
from tools.repo_lint.checks.catalogue import _QUALITY_DIR as _QUALITY_DIR
from tools.repo_lint.checks.catalogue import _QUALITY_RULE_SUFFIXES as _QUALITY_RULE_SUFFIXES
from tools.repo_lint.checks.catalogue import _REGISTER_FILE as _REGISTER_FILE
from tools.repo_lint.checks.catalogue import _REGISTER_SECTION as _REGISTER_SECTION
from tools.repo_lint.checks.catalogue import _REGISTER_VIEW as _REGISTER_VIEW
from tools.repo_lint.checks.catalogue import _SERVED_BY as _SERVED_BY
from tools.repo_lint.checks.catalogue import _SKILL_KIND as _SKILL_KIND
from tools.repo_lint.checks.catalogue import _SKILLS_CLI as _SKILLS_CLI
from tools.repo_lint.checks.catalogue import _UC_AND as _UC_AND
from tools.repo_lint.checks.catalogue import _UC_CATALOGUE_FIELDS as _UC_CATALOGUE_FIELDS
from tools.repo_lint.checks.catalogue import _UC_SCENARIO_PARTS as _UC_SCENARIO_PARTS
from tools.repo_lint.checks.catalogue import _UC_SPEC_FIELDS as _UC_SPEC_FIELDS
from tools.repo_lint.checks.catalogue import _UC_THEN as _UC_THEN
from tools.repo_lint.checks.catalogue import _YML_SUFFIX as _YML_SUFFIX
from tools.repo_lint.checks.catalogue import FACETS_FILE as FACETS_FILE
from tools.repo_lint.checks.catalogue import ROADMAP as ROADMAP
from tools.repo_lint.checks.catalogue import TOP_LEVEL_FOLDERS as TOP_LEVEL_FOLDERS
from tools.repo_lint.checks.catalogue import USE_CASE_SECTIONS as USE_CASE_SECTIONS
from tools.repo_lint.checks.catalogue import _dep_bundle as _dep_bundle
from tools.repo_lint.checks.catalogue import _dep_commands as _dep_commands
from tools.repo_lint.checks.catalogue import _dep_skills as _dep_skills
from tools.repo_lint.checks.catalogue import _quality_file_errors as _quality_file_errors
from tools.repo_lint.checks.catalogue import _register_views as _register_views
from tools.repo_lint.checks.catalogue import _roadmap_ids as _roadmap_ids
from tools.repo_lint.checks.catalogue import _served_by_errors as _served_by_errors
from tools.repo_lint.checks.catalogue import _use_case_body as _use_case_body
from tools.repo_lint.checks.catalogue import _use_case_fact_errors as _use_case_fact_errors
from tools.repo_lint.checks.catalogue import _use_case_facts as _use_case_facts
from tools.repo_lint.checks.catalogue import _use_case_folders as _use_case_folders
from tools.repo_lint.checks.catalogue import _use_case_title_errors as _use_case_title_errors
from tools.repo_lint.checks.catalogue import dependencies_register as dependencies_register
from tools.repo_lint.checks.catalogue import doc_register_complete as doc_register_complete
from tools.repo_lint.checks.catalogue import facets_declared as facets_declared
from tools.repo_lint.checks.catalogue import quality_files as quality_files
from tools.repo_lint.checks.catalogue import readme_inventory_gaps as readme_inventory_gaps
from tools.repo_lint.checks.catalogue import top_level_folders as top_level_folders
from tools.repo_lint.checks.catalogue import use_case_catalogue as use_case_catalogue
from tools.repo_lint.checks.catalogue import (
    use_case_changes_registered as use_case_changes_registered,
)
from tools.repo_lint.checks.catalogue import use_case_coverage as use_case_coverage
from tools.repo_lint.checks.foundation import _BACKTICKED as _BACKTICKED
from tools.repo_lint.checks.foundation import _BEFORE_COLON as _BEFORE_COLON
from tools.repo_lint.checks.foundation import _BODY_AGNOSTIC_ALLOWLIST as _BODY_AGNOSTIC_ALLOWLIST
from tools.repo_lint.checks.foundation import _BUDGET_LINE as _BUDGET_LINE
from tools.repo_lint.checks.foundation import _GITNEXUS_BLOCK_START as _GITNEXUS_BLOCK_START
from tools.repo_lint.checks.foundation import _INVENTORY_LEAD as _INVENTORY_LEAD
from tools.repo_lint.checks.foundation import _LEAD_AGENT as _LEAD_AGENT
from tools.repo_lint.checks.foundation import _MOD_MECHANISM as _MOD_MECHANISM
from tools.repo_lint.checks.foundation import _MOD_MODULES as _MOD_MODULES
from tools.repo_lint.checks.foundation import _ORCH_SKILL as _ORCH_SKILL
from tools.repo_lint.checks.foundation import _VALID_MECHANISM as _VALID_MECHANISM
from tools.repo_lint.checks.foundation import _VALID_PHASE as _VALID_PHASE
from tools.repo_lint.checks.foundation import BINDING_TEMPLATE as BINDING_TEMPLATE
from tools.repo_lint.checks.foundation import HOOKS_INVENTORY as HOOKS_INVENTORY
from tools.repo_lint.checks.foundation import VERSION_FILE as VERSION_FILE
from tools.repo_lint.checks.foundation import _Hook as _Hook
from tools.repo_lint.checks.foundation import _hook_errors as _hook_errors
from tools.repo_lint.checks.foundation import _orchestration_rows as _orchestration_rows
from tools.repo_lint.checks.foundation import _procedures as _procedures
from tools.repo_lint.checks.foundation import activity_tools_table as activity_tools_table
from tools.repo_lint.checks.foundation import (
    agents_canonical_invariant as agents_canonical_invariant,
)
from tools.repo_lint.checks.foundation import binding_size as binding_size
from tools.repo_lint.checks.foundation import body_agnosticism as body_agnosticism
from tools.repo_lint.checks.foundation import hooks_inventory_shape as hooks_inventory_shape
from tools.repo_lint.checks.foundation import mod_bindings_match as mod_bindings_match
from tools.repo_lint.checks.foundation import orchestration_coverage as orchestration_coverage
from tools.repo_lint.checks.foundation import procedure_preload as procedure_preload
from tools.repo_lint.checks.foundation import wip_isolation as wip_isolation
from tools.repo_lint.checks.lean import _BUDGET_CHECK as _BUDGET_CHECK
from tools.repo_lint.checks.lean import _CLOSING_LIST as _CLOSING_LIST
from tools.repo_lint.checks.lean import _EXEMPTIONS as _EXEMPTIONS
from tools.repo_lint.checks.lean import _HEADING_BLOCK as _HEADING_BLOCK
from tools.repo_lint.checks.lean import _LIST_ITEM as _LIST_ITEM
from tools.repo_lint.checks.lean import _MENTION as _MENTION
from tools.repo_lint.checks.lean import _OTHER as _OTHER
from tools.repo_lint.checks.lean import _POINTER_FORM as _POINTER_FORM
from tools.repo_lint.checks.lean import _POINTER_RULE as _POINTER_RULE
from tools.repo_lint.checks.lean import _POINTERS_CHECK as _POINTERS_CHECK
from tools.repo_lint.checks.lean import _PTR as _PTR
from tools.repo_lint.checks.lean import _QUOTE as _QUOTE
from tools.repo_lint.checks.lean import _SENTENCE_END as _SENTENCE_END
from tools.repo_lint.checks.lean import _TABLE_SEP as _TABLE_SEP
from tools.repo_lint.checks.lean import _URL_MARK as _URL_MARK
from tools.repo_lint.checks.lean import _Block as _Block
from tools.repo_lint.checks.lean import _body_blocks as _body_blocks
from tools.repo_lint.checks.lean import _budget_entry_error as _budget_entry_error
from tools.repo_lint.checks.lean import _cell_blocks as _cell_blocks
from tools.repo_lint.checks.lean import _closed as _closed
from tools.repo_lint.checks.lean import _marked_line as _marked_line
from tools.repo_lint.checks.lean import _OwnReferences as _OwnReferences
from tools.repo_lint.checks.lean import _pointer_errors as _pointer_errors
from tools.repo_lint.checks.lean import _prose_size as _prose_size
from tools.repo_lint.checks.lean import _sentences as _sentences
from tools.repo_lint.checks.lean import _skill_budget as _skill_budget
from tools.repo_lint.checks.lean import _unquoted as _unquoted
from tools.repo_lint.checks.lean import prose_budget as prose_budget
from tools.repo_lint.checks.lean import reference_pointers as reference_pointers
from tools.repo_lint.checks.links import _ADOC_CODE_SPAN as _ADOC_CODE_SPAN
from tools.repo_lint.checks.links import _ADOC_FILE_LINK as _ADOC_FILE_LINK
from tools.repo_lint.checks.links import _ADOC_HEADING as _ADOC_HEADING
from tools.repo_lint.checks.links import _ADOC_ID as _ADOC_ID
from tools.repo_lint.checks.links import _ADOC_REF as _ADOC_REF
from tools.repo_lint.checks.links import _ANTORA_MODULES as _ANTORA_MODULES
from tools.repo_lint.checks.links import _ARCHIVE_PLACEHOLDER as _ARCHIVE_PLACEHOLDER
from tools.repo_lint.checks.links import _FILE_ADDRESS as _FILE_ADDRESS
from tools.repo_lint.checks.links import _LINKABLE_TOPDIRS as _LINKABLE_TOPDIRS
from tools.repo_lint.checks.links import _REFERENCES_DIR as _REFERENCES_DIR
from tools.repo_lint.checks.links import _REL_LINK as _REL_LINK
from tools.repo_lint.checks.links import _REPO_LINK as _REPO_LINK
from tools.repo_lint.checks.links import _TEMPLATE_DIR as _TEMPLATE_DIR
from tools.repo_lint.checks.links import _XREF_UNRESOLVED_MARKS as _XREF_UNRESOLVED_MARKS
from tools.repo_lint.checks.links import _adoc_anchors as _adoc_anchors
from tools.repo_lint.checks.links import _adoc_section_id as _adoc_section_id
from tools.repo_lint.checks.links import _broken_adoc_refs as _broken_adoc_refs
from tools.repo_lint.checks.links import _broken_repo_links as _broken_repo_links
from tools.repo_lint.checks.links import _is_illustrative as _is_illustrative
from tools.repo_lint.checks.links import _xref_pages as _xref_pages
from tools.repo_lint.checks.links import broken_links as broken_links
from tools.repo_lint.checks.links import groomed_spec_purpose as groomed_spec_purpose
from tools.repo_lint.checks.links import normalize_spec_links as normalize_spec_links
from tools.repo_lint.checks.ownership import _BOUNDARY_HEADING as _BOUNDARY_HEADING
from tools.repo_lint.checks.ownership import _RELATED_PARA as _RELATED_PARA
from tools.repo_lint.checks.ownership import _related_map as _related_map
from tools.repo_lint.checks.ownership import agent_skill_alignment as agent_skill_alignment
from tools.repo_lint.checks.ownership import boundary_section_present as boundary_section_present
from tools.repo_lint.checks.ownership import cross_skill_paths as cross_skill_paths
from tools.repo_lint.checks.ownership import duplicate_fact_candidates as duplicate_fact_candidates
from tools.repo_lint.checks.ownership import orphan_agent_references as orphan_agent_references
from tools.repo_lint.checks.ownership import orphan_path_mentions as orphan_path_mentions
from tools.repo_lint.checks.ownership import ownership_claim_report as ownership_claim_report
from tools.repo_lint.checks.ownership import reciprocal_related_report as reciprocal_related_report
from tools.repo_lint.checks.retired import _CELL_MARK as _CELL_MARK
from tools.repo_lint.checks.retired import _COLS_COMMA as _COLS_COMMA
from tools.repo_lint.checks.retired import _GENERATED_PAGE as _GENERATED_PAGE
from tools.repo_lint.checks.retired import _LEADING_MARKUP as _LEADING_MARKUP
from tools.repo_lint.checks.retired import _OPENCODE_ALLOWED as _OPENCODE_ALLOWED
from tools.repo_lint.checks.retired import _OPENCODE_MESSAGE as _OPENCODE_MESSAGE
from tools.repo_lint.checks.retired import _OPENCODE_NOTE as _OPENCODE_NOTE
from tools.repo_lint.checks.retired import _OPENCODE_NOTE_PAGE as _OPENCODE_NOTE_PAGE
from tools.repo_lint.checks.retired import _OPENCODE_RE as _OPENCODE_RE
from tools.repo_lint.checks.retired import _OPSX_EXEMPT as _OPSX_EXEMPT
from tools.repo_lint.checks.retired import _OPSX_GUIDE as _OPSX_GUIDE
from tools.repo_lint.checks.retired import _OPSX_MAP as _OPSX_MAP
from tools.repo_lint.checks.retired import _OPSX_PATHS as _OPSX_PATHS
from tools.repo_lint.checks.retired import _OPSX_RE as _OPSX_RE
from tools.repo_lint.checks.retired import _RECORD_TABLES as _RECORD_TABLES
from tools.repo_lint.checks.retired import _adoc_entries as _adoc_entries
from tools.repo_lint.checks.retired import _cells as _cells
from tools.repo_lint.checks.retired import _column_count as _column_count
from tools.repo_lint.checks.retired import _markdown_entries as _markdown_entries
from tools.repo_lint.checks.retired import _record_ids as _record_ids
from tools.repo_lint.checks.retired import no_opsx_commands as no_opsx_commands
from tools.repo_lint.checks.retired import opencode_retired as opencode_retired
from tools.repo_lint.checks.retired import record_single_source as record_single_source
from tools.repo_lint.checks.role_inventory import _ACTIVITIES_KEY as _ACTIVITIES_KEY
from tools.repo_lint.checks.role_inventory import _BEFORE_AND_AFTER as _BEFORE_AND_AFTER
from tools.repo_lint.checks.role_inventory import _BUNDLES_KEY as _BUNDLES_KEY
from tools.repo_lint.checks.role_inventory import _DENY_KEY as _DENY_KEY
from tools.repo_lint.checks.role_inventory import _EFFORT_KEY as _EFFORT_KEY
from tools.repo_lint.checks.role_inventory import _EFFORTS as _EFFORTS
from tools.repo_lint.checks.role_inventory import _EVERY_KEY as _EVERY_KEY
from tools.repo_lint.checks.role_inventory import _FAMILIES_KEY as _FAMILIES_KEY
from tools.repo_lint.checks.role_inventory import _INV_ACTIVITY as _INV_ACTIVITY
from tools.repo_lint.checks.role_inventory import _INV_DENY as _INV_DENY
from tools.repo_lint.checks.role_inventory import _INV_ROLE_OPTIONAL as _INV_ROLE_OPTIONAL
from tools.repo_lint.checks.role_inventory import _INV_ROLE_REQUIRED as _INV_ROLE_REQUIRED
from tools.repo_lint.checks.role_inventory import _INV_TOP as _INV_TOP
from tools.repo_lint.checks.role_inventory import _MATCH_KEY as _MATCH_KEY
from tools.repo_lint.checks.role_inventory import _MODEL_KEY as _MODEL_KEY
from tools.repo_lint.checks.role_inventory import _MODES as _MODES
from tools.repo_lint.checks.role_inventory import _MODES_KEY as _MODES_KEY
from tools.repo_lint.checks.role_inventory import _NO_AGENT_KEY as _NO_AGENT_KEY
from tools.repo_lint.checks.role_inventory import _ROLES_KEY as _ROLES_KEY
from tools.repo_lint.checks.role_inventory import _SPAWN_KEY as _SPAWN_KEY
from tools.repo_lint.checks.role_inventory import _SPAWNS as _SPAWNS
from tools.repo_lint.checks.role_inventory import _TOOLS_KEY as _TOOLS_KEY
from tools.repo_lint.checks.role_inventory import _activity_errors as _activity_errors
from tools.repo_lint.checks.role_inventory import _agent_roles as _agent_roles
from tools.repo_lint.checks.role_inventory import _agent_row_errors as _agent_row_errors
from tools.repo_lint.checks.role_inventory import _AgentRole as _AgentRole
from tools.repo_lint.checks.role_inventory import _appetite_of as _appetite_of
from tools.repo_lint.checks.role_inventory import _appetite_paragraph as _appetite_paragraph
from tools.repo_lint.checks.role_inventory import _deny_errors as _deny_errors
from tools.repo_lint.checks.role_inventory import _Inventory as _Inventory
from tools.repo_lint.checks.role_inventory import (
    _inventory_bundle_errors as _inventory_bundle_errors,
)
from tools.repo_lint.checks.role_inventory import (
    _inventory_schema_errors as _inventory_schema_errors,
)
from tools.repo_lint.checks.role_inventory import _role_errors as _role_errors
from tools.repo_lint.checks.role_inventory import _role_inventory as _role_inventory
from tools.repo_lint.checks.role_inventory import _RoleRow as _RoleRow
from tools.repo_lint.checks.role_inventory import _str_list as _str_list
from tools.repo_lint.checks.role_inventory import _tool_allowed as _tool_allowed
from tools.repo_lint.checks.role_inventory import role_inventory as role_inventory
from tools.repo_lint.checks.skill_files import _ANGLE_BRACKETS as _ANGLE_BRACKETS
from tools.repo_lint.checks.skill_files import (
    description_angle_brackets as description_angle_brackets,
)
from tools.repo_lint.checks.skill_files import description_too_long as description_too_long
from tools.repo_lint.checks.skill_files import frontmatter_errors as frontmatter_errors
from tools.repo_lint.checks.skill_files import frontmatter_keys as frontmatter_keys
from tools.repo_lint.checks.skill_files import (
    frontmatter_present_errors as frontmatter_present_errors,
)
from tools.repo_lint.checks.skill_files import frontmatter_strict_yaml as frontmatter_strict_yaml
from tools.repo_lint.checks.skill_files import missing_skill_dirs as missing_skill_dirs
from tools.repo_lint.checks.skill_files import name_mismatch as name_mismatch
from tools.repo_lint.checks.skill_files import skill_size_report as skill_size_report
from tools.repo_lint.checks.skill_files import skill_too_long as skill_too_long
from tools.repo_lint.contract import CheckResult as CheckResult
from tools.repo_lint.contract import Finding as Finding
from tools.repo_lint.reading import _ADOC_SUFFIX as _ADOC_SUFFIX
from tools.repo_lint.reading import _ADOC_VERBATIM as _ADOC_VERBATIM
from tools.repo_lint.reading import _ARCHIVE_PREFIX as _ARCHIVE_PREFIX
from tools.repo_lint.reading import _CLI_ISM as _CLI_ISM
from tools.repo_lint.reading import _DELEGATES as _DELEGATES
from tools.repo_lint.reading import _DOCS_DIR as _DOCS_DIR
from tools.repo_lint.reading import _DOCS_SKIP_DIRS as _DOCS_SKIP_DIRS
from tools.repo_lint.reading import _FENCE as _FENCE
from tools.repo_lint.reading import _FRONTMATTER as _FRONTMATTER
from tools.repo_lint.reading import _HEADING as _HEADING
from tools.repo_lint.reading import _INSTALLED_FOLDERS as _INSTALLED_FOLDERS
from tools.repo_lint.reading import _MD_LINK as _MD_LINK
from tools.repo_lint.reading import _NAMESPACE_MARK as _NAMESPACE_MARK
from tools.repo_lint.reading import _PAGES_DIR as _PAGES_DIR
from tools.repo_lint.reading import _PYCACHE as _PYCACHE
from tools.repo_lint.reading import _SKIP_DIRS as _SKIP_DIRS
from tools.repo_lint.reading import _TEMPLATE_SUFFIX as _TEMPLATE_SUFFIX
from tools.repo_lint.reading import ALL_AGENT_NAMES as ALL_AGENT_NAMES
from tools.repo_lint.reading import CLAUDE_ONLY_SKILL_KEYS as CLAUDE_ONLY_SKILL_KEYS
from tools.repo_lint.reading import EXTERNAL_SKILLS as EXTERNAL_SKILLS
from tools.repo_lint.reading import FROZEN_GLOBS as FROZEN_GLOBS
from tools.repo_lint.reading import HIDE_KEY as HIDE_KEY
from tools.repo_lint.reading import LEAN_BODY_TARGET as LEAN_BODY_TARGET
from tools.repo_lint.reading import MAX_DESCRIPTION_CHARS as MAX_DESCRIPTION_CHARS
from tools.repo_lint.reading import MAX_SKILL_LINES as MAX_SKILL_LINES
from tools.repo_lint.reading import PROSE_BUDGET as PROSE_BUDGET
from tools.repo_lint.reading import README as README
from tools.repo_lint.reading import ROLE_INVENTORY as ROLE_INVENTORY
from tools.repo_lint.reading import SKILL_BUDGET_FILE as SKILL_BUDGET_FILE
from tools.repo_lint.reading import SKILLS_DIR as SKILLS_DIR
from tools.repo_lint.reading import SPEC_SKILL_KEYS as SPEC_SKILL_KEYS
from tools.repo_lint.reading import _adoc_prose as _adoc_prose
from tools.repo_lint.reading import _agent_skill_lists as _agent_skill_lists
from tools.repo_lint.reading import _body as _body
from tools.repo_lint.reading import _bundle_list as _bundle_list
from tools.repo_lint.reading import _bundle_membership as _bundle_membership
from tools.repo_lint.reading import _frontmatter as _frontmatter
from tools.repo_lint.reading import _is_frozen as _is_frozen
from tools.repo_lint.reading import _iter_text_files as _iter_text_files
from tools.repo_lint.reading import _marketplace_skills as _marketplace_skills
from tools.repo_lint.reading import _primary_skill as _primary_skill
from tools.repo_lint.reading import _read as _read
from tools.repo_lint.reading import _skill_dirs as _skill_dirs
from tools.repo_lint.reading import _skill_md as _skill_md
from tools.repo_lint.reading import _skill_paths as _skill_paths
from tools.skill_inventory import USE_CASE_STATUSES as USE_CASE_STATUSES
from tools.skill_inventory import USE_CASES_DIR as USE_CASES_DIR

ALL_CHECKS = (
    missing_skill_dirs,
    wip_isolation,
    frontmatter_present_errors,
    frontmatter_errors,
    frontmatter_strict_yaml,
    frontmatter_keys,
    description_too_long,
    description_angle_brackets,
    procedure_preload,
    name_mismatch,
    expected_bundle_membership,
    agent_bundle_membership,
    broken_links,
    skill_too_long,
    orphan_agent_references,
    boundary_section_present,
    agent_skill_alignment,
    agent_conformance,
    agent_persona,
    workflow_lead,
    workflow_criteria,
    groomed_spec_purpose,
    agents_canonical_invariant,
    hooks_inventory_shape,
    mod_bindings_match,
    body_agnosticism,
    bundle_gates,
    facets_declared,
    bundle_requirements,
    doc_register_complete,
    use_case_catalogue,
    cross_skill_paths,
    use_case_coverage,
    use_case_changes_registered,
    dependencies_register,
    top_level_folders,
    quality_files,
    prose_budget,
    reference_pointers,
    activity_tools_table,
    binding_size,
    role_inventory,
    opencode_retired,
    orchestration_coverage,
)

# The method checks (skill-crafting-method DEC-6, H-6): they hold in any catalogue repo with a
# `skills/` directory. The rest of ALL_CHECKS guards skillery's own tree and distribution.
METHOD_CHECKS = (
    frontmatter_present_errors,
    frontmatter_errors,
    frontmatter_strict_yaml,
    name_mismatch,
    skill_too_long,
    boundary_section_present,
    frontmatter_keys,
    description_too_long,
    description_angle_brackets,
    body_agnosticism,
    prose_budget,
    reference_pointers,
)


# Legacy advisory reports (label, function): run by `contract.run`, printed as non-blocking notes.
ADVISORY_CHECKS = (
    ("ownership-tripwire (Q5.2=B)", ownership_claim_report),
    ("reciprocal-Related (DEC-12 advisory)", reciprocal_related_report),
    ("lean body target", skill_size_report),
)


# -------------------------------------------------------------- entrypoint
_FIX_FLAG, _JSON_FLAG = "--fix", "--json"


def main(argv: list[str] | None = None) -> int:
    args = list(argv or [])
    fix = _FIX_FLAG in args
    args = [a for a in args if a != _FIX_FLAG]
    json_path = None
    if _JSON_FLAG in args:
        i = args.index(_JSON_FLAG)
        if i + 1 >= len(args):
            print("--json needs a path", file=sys.stderr)
            return 1
        json_path = Path(args[i + 1])
        del args[i : i + 2]
    repo = Path(args[0]) if args else Path(__file__).resolve().parents[2]
    if fix:
        for f in normalize_spec_links(repo):
            print(f"fixed spec link: {f}")
    try:
        report = contract.run(repo, legacy=ALL_CHECKS, advisory=ADVISORY_CHECKS)
    except contract.RegistryError as exc:
        print(exc)
        return 1
    candidates = duplicate_fact_candidates(repo) if report.exit_code else []
    sys.stdout.write(contract.render_text(report, candidates))
    if json_path is not None:
        try:
            contract.write_json(report, json_path)
        except OSError as exc:
            print(f"cannot write {json_path}: {exc.strerror or exc}", file=sys.stderr)
            return 1
    return report.exit_code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
