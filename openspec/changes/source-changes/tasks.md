> Derives from: `source-changes` EPIC (`proposal.md`)

Impact (2026-12-20, upstream): the scripts sit outside the GitNexus index, so every symbol is risk
UNKNOWN; text-search callers of the guard: `tests/test_check_test_integrity.py`, `scaffold.sh`,
`stage-check`. No HIGH or CRITICAL. Other EPICs also edit the guard (RISK-2).
S = `skills/project-setup/assets/templates/quality/`; G = `S/check_test_integrity.py`; T =
`tests/test_check_test_integrity.py`; F = `tests/fixtures/sample-project/` (`architecture-records`),
copied as D-9 says. Each test is written first and seen failing. "small n": estimated
added production lines. "Keep": tests that must still pass unchanged.

## 1. The guard

- [ ] 1.1 The source finding and own lines · D-1 · D-3 · DEC-2 · DEC-4 · small 30
  Files: G, T
  Tests: a changed `architecture/x.md`, a changed `architecture/use-cases/a/spec.md` and a deleted
  `architecture/model/schema.yaml` each give `source changed`, a changed root `model/schema.yaml` none;
  it is lifted by a commit message or by a `design.md` the branch adds, not by an open change
  untouched on the base; a change archived on the branch lifts with its `design.md` and its
  decisions log and is in `archived`, one archived before the merge base is not. Keep: every
  existing test in T.
- [ ] 1.2 Present rows rewritten, riskiest · D-2 · DEC-3 · small 40
  Files: G, T
  Tests, on F: a present row's meaning cell edited gives `present record rewritten: <id>`; a present
  ADR row removed gives it, a present driver row removed does not; a planned row added beside a
  present one, a planned row edited, a new column and a changed `status` or `read_on` give none; a
  line with the id and `wording only` lifts it, one without the id does not (two rewritten rows, one
  line); after an archive on the branch, a present row equal to the base's planned row of `archived`
  gives none; a base table absent, unparsable or without `status` gives none; an unparsable tree table exits 2.
- [ ] 1.3 Present ADR prose rewritten · D-2 · DEC-3 · small 15
  Files: G, T
  Tests: a present ADR's prose file edited gives the finding; a planned ADR's does not; the base is
  not parsed when neither `decisions.csv` nor a file under `P` changed.
- [ ] 1.4 Read-back void · D-2 · DEC-14 · small 20
  Files: G, T
  Tests, on F: a planned or present row's meaning cell changed with the same `read_on` gives
  `read-back void: <id>`, which no decision line lifts; with a later `read_on` it gives none; a
  draft row's meaning change gives none; after an archive, a present row that differs from the base's
  planned row is compared with that row; a `read_on` that is no date gives the finding.
- [ ] 1.5 Readers list changed · D-2 · DEC-14 · small 8
  Files: G, T
  Tests: a reader added to the readers list of `architecture-records` gives `readers changed`; a line
  naming the path without `readers` lifts `source changed` only; a line with the path and `readers`
  lifts both.

## 2. The archive step and the claimed-row rule

- [ ] 2.1 `flip_records.py` · D-4 · DEC-5 · small 80
  Files: `S/flip_records.py`, `tests/test_flip_records.py`
  Tests, on F: the worked example's two output lines; a replaced DR-3 leaves one DR-3, present, at
  the old present row's place; a planned row of another change and a superseded ADR untouched;
  `test_flip_changes_only_its_rows` (INV-1) and `test_flip_twice_is_flip_once` (INV-2), Hypothesis
  over new and replacing rows, quoted and multi-line cells, CRLF, BOM and a last line without
  newline; two planned rows of one id exit 2, nothing written; a malformed, open or missing change
  exits 2; `CHANGE=cache` refused when only `<date>-add-cache` is archived; a table without
  `realised_by` skipped; the temporary file sits in the table's folder.
- [ ] 2.2 The claimed-row rule · D-5 · DEC-8 · small 12
  Files: `S/check_records.py`, `tests/test_check_records.py`
  Tests, on F: `test_planned_row_without_open_change_fails`, `test_cut_change_fails`,
  `test_archived_without_flip_fails`, `test_flip_then_check_passes` (INV-3); without the argument
  the rule is skipped.

## 3. The fit check and wiring

- [ ] 3.1 `check_fit.py` · D-6 · DEC-6 · small 70
  Files: `S/check_fit.py`, `tests/test_check_fit.py`
  Tests: the rows of `specs/source-changes/spec.md#scenario-outline-the-fit-of-a-change`, one test each; no open change and a non-development kind exit 0;
  a missing kind exits 2; a task branch `feature/<id>-t2-1` finds `<id>`; CHANGE wins over the
  branch; a record table or a page under ride-along still fails; a use case file is skipped; a git
  failure exits 2.
- [ ] 3.2 Targets and tier row · D-7 · DEC-7 · small 6
  Files: `skills/project-setup/assets/templates/root/Makefile.tmpl`, `skills/assurance-profile/assets/tiers.tsv`, `tests/test_assurance_profile.py`
  Tests: Standard's advisory list and Critical's check list hold `check-fit`, Script's lists do not;
  `records-flip` and `check-fit` are targets. Keep: `test_every_make_target_is_a_makefile_target`.
- [ ] 3.3 Install the scripts · D-7 · small 4
  Files: `skills/project-setup/scripts/scaffold.sh`, `tests/test_project_setup_templates.py`
  Tests: a code archetype gets `check_fit.py` and `flip_records.py`, a doc-only one does not.

## 3b. The model's home

- [ ] 3.4 Scaffold the model in `architecture/model/` · D-10 · DEC-9 · small 8
  Files: `skills/project-setup/scripts/scaffold.sh`, `skills/project-setup/assets/templates/root/Makefile.tmpl`, `tests/test_project_setup_templates.py`
  Tests: a product scaffold has `architecture/model/schema.yaml` and no root `model/`; its
  `Makefile` sets `MODEL_DIR ?= architecture/model`.
- [ ] 3.5 Report a model left in `model/` · D-10 · DEC-9 · small 0
  Files: `quality/setup-manifest.json` (by `make bundles`), `tests/test_conformance.py`
  Tests: a Standard scaffold copy whose `architecture/model/` is moved to `model/` gets
  `architecture/model/schema.yaml:1: files: missing` from `check_setup.py`; the untouched copy has
  no `files` line.
- [ ] 3.6 Move the path in `conceptual-modelling` and `architecture` · D-10 · DEC-9 · small 0
  Files: `skills/conceptual-modelling/SKILL.md`, `skills/conceptual-modelling/assets/workflows/modelling.workflow.json`, `skills/architecture/assets/workflows/architecting.workflow.json`
  Done when: `grep -n "model/"` in the three shows only `architecture/model/`; `make lint` passes.
- [ ] 3.7 Move the path in `project-setup` · D-10 · DEC-9 · small 0
  Files: `skills/project-setup/SKILL.md`, `skills/project-setup/references/interview.md`, `skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl`
  Done when: as 3.6 for the three files.
- [ ] 3.8 Move the path in the references · D-10 · DEC-9 · small 0
  Files: `skills/project-setup/references/modernizing-existing-projects.md`, `skills/linkml-engineering/references/generation-and-templates.md`
  Done when: as 3.6; the `generate-models` recipe reads `$(MODEL_DIR)/schema.yaml`;
  `modernizing-existing-projects.md` names `MODEL_DIR` and `check-setup`'s line;
  the build's `grep -rn "model/" skills/` finds no other project model path (a hit gets its own
  task, at most three files, logged by the lead).

## 4. Skill text

U = `tests/test_source_changes_text.py`: each named file holds its D-8 sentences' key phrases, and
`spec-stewardship/SKILL.md` holds none of the phrases D-8 lists as `living-specification`'s.

- [ ] 4.1 `living-specification` · D-8 · DEC-10 · small 0
  Files: `skills/living-specification/SKILL.md`, U
  Done when: U passes for it; body measured before and after, at most 6,144 bytes (RISK-4).
- [ ] 4.2 `spec-stewardship` · D-8 · DEC-10 · small 0
  Files: `skills/spec-stewardship/SKILL.md`, U
  Done when: U passes; *Records at archive* sits between the archive and `make fix-spec-links`.
- [ ] 4.3 Changelog · DEC-10 · small 0
  Files: `CHANGELOG.md`
  Done when: Added line "source-changes: the integrity guard watches `architecture/` and keeps
  present records and read-backs, `make records-flip` makes an archived change's records present,
  `make check-fit` reports a development change that edits the source"; Changed line "the model
  moves to `architecture/model/`; set `MODEL_DIR=model` to keep it in place".

## Roadmap

Stage 1: 1.1 to 1.5. Stage 2: 2.1, 2.2. Stage 3: 3.1 to 3.3. Stage 4: 3.4 to 3.8. Stage 5: 4.1 to 4.3. Proof is these
pytest files; no paid run, no scenario run (DEC-12).

## Verification

`make validate` green; T, U and the four new test files pass in CI (LinkML 1.12.1);
`openspec validate source-changes --strict`.
