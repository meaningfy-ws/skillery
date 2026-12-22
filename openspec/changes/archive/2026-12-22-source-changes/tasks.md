> Derives from: `source-changes` EPIC (`proposal.md`)

`S` = `skills/project-setup/assets/templates/quality`; `G` = `S/check_test_integrity.py`; `TG` =
`tests/test_check_test_integrity.py`; `MK` = `skills/project-setup/assets/templates/root/Makefile.tmpl`;
`SC` = `skills/project-setup/scripts/scaffold.sh`; `TPT` = `tests/test_project_setup_templates.py`;
`U` = `tests/test_source_changes_text.py`. Fixture use: D-9. In each task the named tests are written
first and seen red. Every task keeps the other existing tests green; one that edits `skills/` ends
with `make bundles` (generated: `bundles/`, `quality/setup-manifest.json`). Riskiest: 1.3. Tasks 3.4
and 4.9 run only when `C` (D-7) is on `develop` at the last rebase, each in the commit of the task it
follows, whose edit leaves tests of `artefact-governance` red until then.

Impact, 2026-12-22, upstream, per edited symbol:
- `findings`, `lift`, `read` in `G`: target not found in the index, risk UNKNOWN. Fallback, by grep:
  called only inside `G` (`main`, `read`) and by `TG`.
- `main` in `S/check_records.py`: CRITICAL, 1 direct, 28 in total, lower bound, inflated
  by a clash on the name `main` (inferred by reading); task 2.2 edits it alone.
- New files, templates, Markdown, `SC` and tests: no indexed symbol.

## 1. The guard

- [x] 1.1 Read the branch's own lines · D-3 · DEC-4 · small 20
  Files: `G`, `TG`
  Steps: `test_archived_on_branch_lifts` (its `design.md`, then its log, each lift a finding on
  `.importlinter` and on `openspec/specs/a/spec.md`); rename and change the old archive test as D-9
  says; red; `read()` returns own and all.
  Keep: every other test of `TG`. Done when: both pass, and the renamed test has as many assertions as before.
- [x] 1.2 Report a changed source file · D-1 · D-2 · DEC-2 · small 30
  Relies on: A-1
  Files: `G`, `TG`
  Steps: `test_source_changed`: an edited table, an added `architecture/use-cases/a/spec.md`, a
  deleted `architecture/model/schema.yaml` and an edited `architecture/a.feature` each give exactly one
  `source changed`; root `model/schema.yaml` gives none. `test_source_lifts_from_own_lines`: a commit
  message and a line added to a `design.md` lift; a line of the base does not, its file untouched or
  given an unrelated line; a `realised_by` cell does not. `test_named_contract_is_watched`: present CT-1
  names `contracts/request-api.yaml`, written `./contracts/request-api.yaml` in a second case; an edit,
  then a deletion, is `source changed` until an own line names it; a file named only by a planned row,
  or beside a present row's `https://` cell, is not watched; a `file` cell in `nodes.csv`, a table no
  script names, counts too. Red; D-1 and `named` of D-2.
  Done when: they pass.
- [x] 1.3 Report a present row rewritten · D-2 · DEC-3 · small 45
  Files: `G`, `TG`
  Steps: `test_row_cases_rewritten`, one case per row of the outline "A row in the base and in the
  tree" (`specs/source-changes/spec.md`), asserting whether `rewritten` is there; `test_rewrite_edges`:
  a present ADR row removed gives it, a new column does not, an untouched row beside an unflipped one
  gives nothing (its scenario). `test_wording_only_lifts_its_row`: two rewritten rows, one line, one
  lifted, the other with the spec's reason; `DR-30` for DR-3 and a line whose only id is the record's own
  lift nothing. `test_unreadable_tables`: base absent, or without `status`, none; a tree table without
  `status` exits 2. Red; D-2's rewrite.
  Done when: they pass.
- [x] 1.4 Report a present ADR's prose rewritten · D-2 · DEC-3 · small 15
  Files: `G`, `TG`
  Steps: `test_adr_prose_rewritten`: the page of a present ADR edited, then deleted, `decisions.csv`
  untouched, gives it; a planned ADR's page and a page no row names do not. Red; `pages` of D-2.
  Done when: it passes.
- [x] 1.5 Report a void read-back · D-2 · DEC-14 · small 20
  Files: `G`, `TG`
  Steps: `test_row_cases_void`, 1.3's cases asserting whether `void` is there;
  `test_no_line_lifts_a_void_reading`: the spec's reason, whatever line, `wording only` included.
  Red; D-2's void.
  Done when: they pass.
- [x] 1.6 Report a changed readers list · D-2 · DEC-14 · small 8
  Files: `G`, `TG`
  Steps: `test_readers_changed`: a line with the path alone lifts only `source changed`; one with
  `readers` beside the path lifts both; the spec's reason. Red; D-2's last row.
  Done when: it passes.

## 2. The archive step and the claimed row

- [x] 2.1 Make a change's planned rows present · D-4 · DEC-5 · small 80
  Relies on: A-4
  Files: `S/flip_records.py`, `tests/test_flip_records.py`
  Steps: `test_flip_worked_example` (both output lines; one DR-3 in the present row's place; DR-2 and
  a superseded ADR untouched); `test_flip_refuses`: malformed id, open change, `cache` when only
  `add-cache` is archived, a repeated id, then a non-UTF-8 byte, in the last table: exit 2, no file changed; a table without
  `realised_by` skipped; `test_flip_reads_every_table`: a planned `DN-2` in `nodes.csv`, a table no script
  names, becomes present; `test_flip_changes_only_its_rows` (INV-1) and `test_flip_twice_is_flip_once`
  (INV-2), Hypothesis. Red; D-4.
  Done when: they pass.
- [x] 2.2 Fail a planned row naming no open change · D-5 · DEC-8 · small 15
  Relies on: A-6 (`openspec/changes/add-rate-limit/`)
  Files: `S/check_records.py`, `tests/test_check_records.py`
  Steps: INV-3's five tests; `test_flip_then_check_passes`; `test_claimed_rule_needs_the_folder` (no
  third argument, or no such folder: silent, exit 0). Red; D-5.
  Keep: `check()`; `tests/test_render_records.py`. Done when: they pass and `git diff` shows no changed
  line in `check()`.

## 3. The fit check and the wiring

- [x] 3.1 Check that a development change keeps to its kind · D-6 · DEC-6 · small 70
  Relies on: A-1, A-4
  Files: `S/check_fit.py`, `tests/test_check_fit.py`
  Steps: one test per row of the outline "The fit of a change" (`specs/source-changes/spec.md`);
  `test_fit_finds_the_change` (`feature/add-cache-t2-1` finds `add-cache`; `CHANGE` wins; `main` is
  silent; an archived change is silent); `test_fit_errors` (no kind, a misspelt one, unknown BASE: exit
  2; a kind after a two-line comment is read). Red; D-6.
  Done when: they pass.
- [x] 3.2 Wire the targets and the tier row · D-7 · DEC-5 · DEC-7 · small 12
  Relies on: A-6 (tier row `specs`)
  Files: `MK`, `skills/assurance-profile/assets/tiers.tsv`, `tests/test_assurance_profile.py`
  Steps: `test_fit_levels_by_tier`: `check-fit` in no list at Script, advisory at Standard, enforced
  at Critical; `test_records_targets`: `check-fit` and `records-flip` are targets and `check-records`
  passes `openspec/changes`. Red; D-7.
  Keep: `test_every_make_target_is_a_makefile_target`. Done when: they pass.
- [x] 3.3 Install the two scripts · D-7 · DEC-5 · DEC-6 · small 2
  Relies on: A-2
  Files: `SC`, `TPT`
  Steps: `test_source_scripts_installed`: a Standard product and library hold `check_fit.py` and
  `flip_records.py`; a doc-only project holds `flip_records.py` only; a Script tier product holds
  `check_fit.py` only. `make records-flip CHANGE=add-cache` in the Standard product prints
  `records-flip: add-cache is not archived` and fails. Red; the render lines.
  Done when: it passes.
- [x] 3.4 Cite the two checks in the registry, after 3.2 · D-7 · DEC-7 · small 0
  *(Not built here: moved to `artefact-governance` task 4.1, AM-2. The owner's wave order of 2026-12-22
  lands this change first, so `C` does not exist yet and the second to land makes the edit.)*
  Files: `C`, `docs/development/architecture-artefacts.md` (generated)
  Steps: `test_registry_has_no_problem` is red on `fit`; the ids of D-7; `make artefact-overview`.
  Done when: it passes, and `make artefact-overview` leaves no difference.

## 4. The model's home

- [x] 4.1 Scaffold the model in `architecture/model/` · D-10 · DEC-9 · small 8
  Files: `SC`, `MK`, `TPT`
  Steps: `test_model_home`: a Standard product scaffold has `architecture/model/schema.yaml` and no
  root `model/`, its Makefile sets `MODEL_DIR ?= architecture/model`; neither its output nor a dry
  run's names a root `model/`; in `test_script_skeleton`, `model` becomes `architecture/model` in the
  absent and the present list. Red; D-10.
  Done when: it passes.
- [x] 4.2 Report a model left in `model/` · D-10 · DEC-9 · small 0
  Files: `tests/test_conformance.py`
  Steps: `test_model_left_behind`: a Standard product scaffold is silent on files; with
  `architecture/model/` moved to `model/`, `check_setup.py` prints the spec scenario's two lines.
  Done when: it passes, and fails against the manifest as it was before 4.1.
- [x] 4.3 Move the modelling glob · D-10 · DEC-9 · small 1
  Files: `skills/conceptual-modelling/assets/workflows/modelling.workflow.json`,
  `mods/navigator/lib/modelling-workflow.test.ts`, `mods/navigator/lib/phase.test.ts`
  Steps: in the tests, the writes that enter phase `model` go to `architecture/model/`; red; the glob.
  With `artefact-governance` first, the gate `examples` and its test writes move too (D-10).
  Done when: `make mods` passes.
- [x] 4.4 Move the architecting glob · D-10 · DEC-9 · small 1
  Files: `skills/architecture/assets/workflows/architecting.workflow.json`, `mods/navigator/lib/phase.test.ts`
  Steps: the last write of `toDomain` goes to `architecture/model/core.yaml`; red; the glob.
  Done when: `make mods` passes, the walk still ending `decide`, `domain`.
- [x] 4.5 Move the path in the modelling skills · D-10 · DEC-9 · small 0
  Files: `skills/conceptual-modelling/SKILL.md`,
  `skills/linkml-engineering/references/generation-and-templates.md`, `U`
  Steps: `test_no_root_model_path`, one case per file: no `model/` that is not part of
  `architecture/model/`; the reference holds `SCHEMA = $(MODEL_DIR)/schema.yaml`, not asserted when
  `Makefile.tmpl` holds the recipe (D-10). Red; edit.
  Done when: it passes; `make lint` passes.
- [x] 4.6 Move the path in `project-setup` · D-10 · DEC-9 · small 0
  Files: `skills/project-setup/SKILL.md`, `skills/project-setup/references/interview.md`, `U`
  Steps: add both files to 4.5's test; red; edit.
  Done when: it passes; `make lint` passes.
- [x] 4.7 Tell an existing repository what to do · D-10 · DEC-9 · small 0
  Files: `skills/project-setup/references/modernizing-existing-projects.md`,
  `skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl`, `U`
  Steps: add both files to 4.5's test, and `test_modernizing_names_the_edits`: `MODEL_DIR=model`,
  `check-setup`, and the three `Makefile` edits, targets `check-fit` and `records-flip` and
  `openspec/changes` on `check-records` (RISK-7); red; edit, at most 450 bytes more in the reference.
  Done when: they pass.
- [x] 4.8 Move the path in the documentation · D-10 · DEC-9 · small 0
  Files: `docs/environment/navigator.md`, `use-cases/UC-W20-conceptual-modeller.md`, `U`
  Steps: add both files to 4.5's test; red; edit.
  Done when: it passes; `make validate` finds no stale page.
- [x] 4.9 Move the model in the registry, after 4.1 · D-10 · DEC-9 · small 0
  *(Not built here: moved to `artefact-governance` task 4.1, AM-3, for the same reason as 3.4.)*
  Files: `C`, `docs/development/architecture-artefacts.md` (generated), `tests/test_model_targets.py`
  Steps: `test_registry_has_no_problem` is red on `model: path`; the two paths, and the check ids of D-7
  on both rows; the model paths in the last file, its assertions kept; `make artefact-overview`.
  Done when: both test files pass, and `make artefact-overview` leaves no difference.

## 5. The skill text

- [x] 5.1 State the rule of change · D-8 · DEC-1 · DEC-10 · small 0
  Relies on: A-5
  Files: `skills/living-specification/SKILL.md`, `U`
  Steps: `test_rule_of_change_is_stated` (the three statements of the spec's requirement
  "Stewardship covers the whole source", and D-6's ride-along form in the Quick Start); red; D-8.
  Keep: the homes table. Done when: it passes; the body is at most 6,144 bytes (RISK-4).
- [x] 5.2 Put the archive step in stewardship · D-8 · DEC-5 · DEC-10 · small 0
  Relies on: A-2, A-5
  Files: `skills/spec-stewardship/SKILL.md`, `U`, `tests/test_use_case_form.py`
  Steps: `test_records_at_archive_in_order`: `make check-specs`, `openspec archive`, `make
  specs-absorb`, `make records-flip CHANGE=<id>`, `make specs-project` and `make fix-spec-links` stand
  in this order in the archive steps, no step makes planned rows present by hand, the row of a removed
  use case is still deleted by hand, and `living-specification` is cited for the rule. In
  `test_stewardship_names_use_cases` only the clause on planned rows changes, to `make records-flip`
  (delta `specs/use-case-requirements/spec.md`). Red; D-8.
  Keep: the description; that test's other clauses. Done when: both pass; the file grew by at most 620 bytes.
- [x] 5.3 Write the changelog lines · DEC-2 · DEC-5 · DEC-6 · DEC-9 · small 0
  Files: `CHANGELOG.md`
  Steps: under `## [Unreleased]`, Added: the guard watches `architecture/` and each file a present row
  names, and keeps present records and read-backs; `make records-flip` makes an archived change's records present; `make check-fit` reports
  a development change that edits the source. Changed: the model moves to `architecture/model/`;
  `MODEL_DIR=model` keeps it in place.
  Done when: both entries stand there and `make validate` is green.

## Roadmap

- [x] 1.1 to 1.6
- [x] 2.1, 2.2
- [x] 3.1 to 3.4
- [x] 4.1 to 4.9
- [x] 5.1 to 5.3

## Verification

`make validate` green, `tests/test_flip_records.py`, `tests/test_check_fit.py`, `U` and `TG` run in
CI; the Success measure's seven states rejected (1.2, 1.3, 1.5, 1.6, 2.2, 3.1 twice).
