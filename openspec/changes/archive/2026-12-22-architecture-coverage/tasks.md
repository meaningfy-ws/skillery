> Derives from: `architecture-coverage` EPIC (`proposal.md`)

`Y` = `quality/architecture-records/records.yaml`; `Q` = `skills/project-setup/assets/templates/quality`;
`A` = `skills/project-setup/assets/templates/architecture/modules/architecture`; `F` =
`tests/fixtures/sample-project/architecture/modules/architecture/examples`; `TC` =
`tests/test_check_records.py`; `TR` = `tests/test_render_records.py`; `TPT` =
`tests/test_project_setup_templates.py`; `TX` = `tests/test_architecture_coverage_text.py` (new); `SCH` =
`evidence/schema.md`; `TXT` = `evidence/texts.md`. In each task the named test is written first and seen
red; it is done when that test and the existing ones pass. A task that edits `skills/` or `Y` ends with
`make bundles` (generated files). A planned row in a test names `add-rate-limit`. Riskiest: 1.5.

Impact lines are upstream callers, from grep, index stale. IC = `TABLES`, `RELATIONS`: read by `check`,
`load_rows`, `dangling_references` and `render_records.py`; `check` is called by both scripts' `main`.

## 1. The records

- [x] 1.1 Check nodes and `runs_on` · D-1 · D-2 · DEC-3 · small 31
  Files: `Y`, `Q/check_records.py`, `TC`
  Steps: `SCH#nodes`; `test_new_relation_dangling_fails` (case `runs_on`), `test_empty_relation_cells_pass`,
  `test_node_without_environment_fails`, `test_blank_cell_fails` (`environment`),
  `test_new_kind_id_form_fails` (`N-1`), `test_deleted_node_fails`, `test_replaced_node_table_fails`; the
  tests write their own node table.
  Impact: IC
- [x] 1.2 Check stakeholders and `owned_by` · D-2 · DEC-7 · DEC-8 · small 23
  Files: `Y`, `Q/check_records.py`, `TC`
  Steps: `SCH#stakeholders`; cases `owned_by` and `S-1`; `test_stakeholder_needs_no_expectation`.
  Impact: IC
- [x] 1.3 Check `guarded_by` · DEC-5 · small 7
  Files: `Y`, `Q/check_records.py`, `TC`
  Steps: `SCH#guard`; case `guarded_by`.
  Impact: IC
- [x] 1.4 Accept `kind`, `priority` and `measure`, still optional · D-2 · DEC-4 · DEC-8 · small 24
  Files: `Y`, `TC`
  Steps: `SCH#risk-columns`; `test_risk_kind_fails` (`issue`), `test_priority_form_fails` (`0` on RK-1 and
  on DR-5), case `measure` of `test_blank_cell_fails`.
  Impact: `Y` is read by both scripts, `TC`, `TR`
- [x] 1.5 Check `concerns` and `mitigated_by` over several kinds · D-1 · DEC-5 · small 16
  Files: `Y`, `Q/check_records.py`, `TC`
  Steps: `SCH#risk-links`; cases `concerns` and `mitigated_by`; `test_risk_link_to_wrong_kind_fails`;
  `test_appended_risk_dangling_fails`, `test_appended_risks_dangling_fail`.
  Keep: `RELATIONS` holds one string per slot; the script names no id prefix.
  Impact: IC; `dangling_references` is called by `check` only
- [x] 1.6 Render the two tables and five relations · DEC-2 · small 2
  Files: `Q/render_records.py`, `TR`
  Steps: `SCH#rdf`; `test_rdf_holds_the_new_relations`: a copy with the rows of `SCH#sample-rows` gives a
  triple per relation. Red with a `KeyError`; so before 1.9 adds `nodes.csv` to `F`.
  Impact: `ROOT_SLOTS` is read in `render_records.py` only
- [x] 1.7 Fill the sample risk row · DEC-4 · small 0
  Files: `F/risks.csv`, `TC`
  Steps: `SCH#sample-rows`; `test_sample_fills_each_new_column` (case `risks.csv`). `test_extra_cell_fails`
  moves to `rules.csv`, "row 2", same assertion: it still proves that a surplus cell fails, in `make test`.
  Keep: RK-1 cites no decision; two existing tests expect only DR-2 to cite ADR-0001.
  Impact: `F` is read by `TC`, `TR`
- [x] 1.8 Require `kind`, and priority and measure once planned · D-2 · DEC-4 · small 14
  Files: `Y`, `TC`
  Steps: `SCH#risk-rule`; `test_present_risk_needs_priority_and_measure` (present and planned),
  `test_appended_risk_without_priority_fails`, `test_appended_risks_without_priority_fail`,
  `test_old_risk_table_fails` (present: three lines; draft: one), `test_draft_risk_needs_neither`; the empty
  case of `test_risk_kind_fails`.
  Impact: as 1.4
- [x] 1.9 Add the sample node · DEC-3 · small 0
  Files: `F/nodes.csv`, `F/components.csv`, `TC`
  Steps: `SCH#sample-rows`; case `components.csv`; `test_no_readers_list_fails` counts every `*.csv`.
  Impact: as 1.7
- [x] 1.10 Add the sample stakeholder and guard · DEC-5 · DEC-7 · small 0
  Files: `F/stakeholders.csv`, `F/contracts.csv`, `TC`
  Steps: `SCH#sample-rows`; cases `stakeholders.csv` and `contracts.csv`.
  Impact: as 1.7
- [x] 1.11 Give the drivers tables their two columns · DEC-8 · small 2
  Files: `F/drivers.csv`, `A/examples/drivers.csv`, `TC`
  Steps: `SCH#sample-rows`; case `drivers.csv`; `test_template_headers_match_schema` holds both headers.
  Impact: as 1.7; `scaffold.sh` copies `A`

## 2. The page and the text

- [x] 2.1 Ship the node and component headers · D-3 · small 2
  Files: `A/examples/nodes.csv`, `A/examples/components.csv`, `TC`
  Steps: `SHIPPED` in `test_template_headers_match_schema` gains both names.
  Impact: `scaffold.sh` copies `A`; `TPT`
- [x] 2.2 Ship the stakeholder and contract headers · D-3 · small 2
  Files: `A/examples/stakeholders.csv`, `A/examples/contracts.csv`, `TC`
  Steps: as 2.1.
  Impact: as 2.1
- [x] 2.3 Ship the risk and rule headers · D-3 · small 2
  Files: `A/examples/risks.csv`, `A/examples/rules.csv`, `TC`
  Steps: as 2.1.
  Impact: as 2.1
- [x] 2.4 Show the four sections by include · D-4 · DEC-2 · small 45
  Files: `A/pages/index.adoc`, `TPT`
  Steps: `TXT#page-sections`; `test_page_includes_are_shipped` (the eight includes in that order,
  `rules.csv` last, each a shipped file, no typed row); `test_scaffold_ships_the_included_tables`.
  Impact: as 2.1
- [x] 2.5 State the records rule in the `architecture` skill · D-5 · DEC-6 · DEC-9 · RISK-5 · small 5
  Files: `skills/architecture/SKILL.md`, `TX`
  Steps: `TXT#architecture-skill`, cut 1 with it; `test_skill_names_the_record_kinds_and_the_risk_rule`.
  Impact: none, prose
- [x] 2.6 Say when the rows are written · D-5 · DEC-4 · DEC-9 · small 9
  Files: `skills/architecture/references/architecture-index-page.md`,
  `skills/architecture/references/business-requirements-to-architecture.md`, `TX`
  Steps: `TXT#architecture-skill`, cuts 2 to 6 first; `test_references_name_the_new_cells`.
  Done when: the test passes and body plus references are 24,576 bytes or less (`make lint`).
  Impact: none, prose
- [x] 2.7 Correct two rows of the homes table · DEC-6 · small 2
  Files: `skills/living-specification/SKILL.md`, `TX`
  Steps: `TXT#homes-table`; `test_homes_place_standing_risks_in_the_records`: no number of tables.
  Impact: `tests/test_use_case_form.py` reads the table
- [x] 2.8 Document the tables · D-7 · DEC-12 · RISK-1 · RISK-5 · small 0
  Files: `docs/development/architecture-records.md`, `TX`
  Steps: `TXT#how-to-page`; `test_how_to_lists_every_table` (each name of `TABLES`);
  `test_how_to_orders_the_move`: `QUALITY_VERSION`, the scripts, the headers, the columns, the sections.
  Impact: none, prose
- [x] 2.9 Add the CHANGELOG line and the owner's scenarios · DEC-11 · small 0
  Files: `CHANGELOG.md`, `tests/manual/architecture-coverage.feature`, `TX`
  Steps: `test_changelog_names_the_new_tables`; copy `features/architecture-coverage.feature`.
  Impact: none
- [x] 2.10 Fail an archive that loses a record kind from the spec · D-6 · RISK-4 · small 0
  Files: `TX`
  Steps: `test_spec_names_every_table`: each name of `TABLES` and each slot of `RELATIONS` stands in
  `openspec/specs/architecture-records/spec.md` or in an open change's delta of it. Red: the same rule on a
  spec text without `nodes.csv` names that table.
  Impact: none
- [x] 2.11 Prove the measure on a fresh scaffold · D-3 · DEC-2 · small 0
  Files: `evidence/acceptance.md`
  Steps: `evidence/acceptance-steps.md#set-up` to its end.
  Done when: 8 of 8, 5 of 5 and both builds with no message are recorded.
  Impact: none
- [x] 2.12 Keep both texts of the two shared requirements · D-6 · RISK-4 · small 0
  Not triggered, 2026-12-22: the living spec on `develop` does not name `screens.csv`; checked again at the
  archive, after merging `develop` at `6b924e51`, same result.
  Trigger: `openspec/specs/architecture-records/spec.md` names `screens.csv` when this change is about to
  be archived. If not, tick it "not triggered".
  Files: `specs/architecture-records/spec.md`
  Steps: copy both requirements from the living spec, add this change's text again, validate strictly.
  Done when: `test_spec_names_every_table` passes on the archive branch.
  Impact: none
- [x] 2.13 Flip the rows of every table · D-6 · RISK-6 · small 3
  Not triggered, 2026-12-22: `flip_records.py` is on `develop` but reads every `*.csv`, sorted, not a list.
  Trigger: `Q/flip_records.py` is on `develop` at the last rebase and names its tables in a list. If not,
  tick it "not triggered".
  Files: `Q/flip_records.py`, `tests/test_flip_records.py`
  Steps: `test_flip_reads_every_table`: a planned `DN-2` in `nodes.csv` becomes present; red; read every
  `*.csv` of the folder, sorted (`evidence/amendments.md#am-1`).
  Impact: the file is not in the tree; grep when triggered

## Roadmap

1. Records: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 1.10, 1.11
2. Page and text, after stage 1: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11, 2.12, 2.13

## Verification

- Each stage: `make lint`, then `make validate` once before the pull request.
- INV-1 to INV-3: the tests `design.md#invariants` names, one per path.
- Release: 4.7.0 is not cut before this change is merged (RISK-1).
- The owner's demo: `tests/manual/architecture-coverage.feature`, on a fresh scaffold.
