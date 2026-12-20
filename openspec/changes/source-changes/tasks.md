> Derives from: `source-changes` EPIC (`proposal.md`)

Impact (2026-12-20, upstream): the three scripts live under `skills/project-setup/assets/templates/`,
outside the GitNexus index, so every symbol is risk UNKNOWN. Text-search callers of the guard:
`tests/test_check_test_integrity.py`, `scaffold.sh` (its render line), `stage-check` (runs the base's
copy). `check_records.py` arrives with `architecture-records`. No HIGH or CRITICAL. Tasks of
`contracts-in-code` and `mutation-on-changed-code` also edit the guard (RISK-2).
S = `skills/project-setup/assets/templates/quality/`; G = `S/check_test_integrity.py`; T =
`tests/test_check_test_integrity.py` (fixture git repositories in `tmp_path`, as its tests do). Each
test is written first and seen failing. "small n" is the task's estimated added lines of production
code. "Keep" names tests that must still pass unchanged.

## 1. The guard

- [ ] 1.1 The source finding and own lines · D-1 · D-3 · DEC-2 · DEC-4 · small 25
  Files: G, T
  Tests: a changed `architecture/x.md` and a deleted `model/schema.yaml` each give `source changed`;
  it is lifted by a commit message or by a `design.md` the branch adds, not by an open change
  untouched on the base; a change archived on the branch lifts with its `design.md` and its
  decisions log, one archived before the merge base does not; a use case spec gives one finding,
  K4's. Keep: every existing test in T.
- [ ] 1.2 Rewritten decision rows, riskiest · D-2 · DEC-3 · small 35
  Files: G, T
  Tests: a present row edited and one removed give `accepted decision rewritten: <id>`; a planned
  row edited, a new row and a new column give none beyond 1.1's; a line with the ADR id and
  `wording only` lifts it, one without the id does not (two rewritten rows, one line); a base table
  absent, unparsable or without `status` gives none; an unparsable tree table exits 2.
- [ ] 1.3 Rewritten decision prose · D-2 · DEC-3 · small 15
  Files: G, T
  Tests: a present ADR's prose file edited gives the finding; a planned ADR's does not; the base is
  not parsed when neither `decisions.csv` nor a file under `P` changed.
- [ ] 1.4 Archived spec deltas · D-10 · DEC-4 · small 3
  Files: G, T
  Tests: an added `openspec/changes/archive/2026-12-20-x/specs/a/spec.md` gives no finding;
  `openspec/changes/x/specs/a/spec.md` added or deleted still does; `openspec/changes/x/notes/specs/y` does not.

## 2. The archive step and the claimed-row rule

- [ ] 2.1 `flip_records.py` · D-4 · DEC-5 · small 60
  Files: `S/flip_records.py`, `tests/test_flip_records.py`
  Tests: the worked example's output line; `test_flip_changes_only_its_rows` (INV-1) and
  `test_flip_twice_is_flip_once` (INV-2), Hypothesis over quoted and multi-line cells, CRLF, BOM
  and a last line without newline; a BOM table flips; the usage, open-change and missing-folder rows
  of the error matrix; `CHANGE=cache` refused when only `<date>-add-cache` is archived; a table
  without `realised_by` skipped; `os.replace` used (the temporary file is in the
  table's folder).
- [ ] 2.2 The claimed-row rule · D-5 · DEC-8 · small 12
  Files: `S/check_records.py`, `tests/test_check_records.py`
  Tests: `test_planned_row_without_open_change_fails`, `test_cut_change_fails`,
  `test_archived_without_flip_fails`, `test_flip_then_check_passes` (INV-3); without the argument
  the rule is skipped. Keep: the file's LinkML skip.

## 3. The fit check and wiring

- [ ] 3.1 `check_fit.py` · D-6 · DEC-6 · small 70
  Files: `S/check_fit.py`, `tests/test_check_fit.py`
  Tests: the rows of `specs/source-changes/spec.md#scenario-outline-the-fit-of-a-change`, one test each; no open change and a non-development kind exit 0;
  a missing kind exits 2; a task branch `feature/<id>-t2-1` finds `<id>`; CHANGE wins over the
  branch; a record table or a page under ride-along still fails; a git failure exits 2.
- [ ] 3.2 Targets and tier row · D-7 · DEC-7 · small 6
  Files: `skills/project-setup/assets/templates/root/Makefile.tmpl`, `skills/assurance-profile/assets/tiers.tsv`, `tests/test_assurance_profile.py`
  Tests: Standard's advisory list and Critical's check list hold `check-fit`, Script's lists do not;
  `records-flip` and `check-fit` are targets. Keep: `test_every_make_target_is_a_makefile_target`.
- [ ] 3.3 Install the scripts · D-7 · DEC-9 · small 4
  Files: `skills/project-setup/scripts/scaffold.sh`, `tests/test_project_setup_templates.py`
  Tests: a code archetype gets `check_fit.py` and `flip_records.py`, a doc-only one does not; a
  scaffold has `model/schema.yaml` and no `architecture/model/`.

## 4. Skill text

U = `tests/test_source_changes_text.py`: each named file holds its D-8 sentences' key phrases, and
`spec-stewardship/SKILL.md` holds none of the phrases D-8 lists as `living-specification`'s.

- [ ] 4.1 `living-specification` · D-8 · DEC-10 · small 0
  Files: `skills/living-specification/SKILL.md`, U
  Done when: U passes for it; body measured before and after, at most 6,144 bytes (RISK-5).
- [ ] 4.2 `spec-stewardship` · D-8 · DEC-10 · small 0
  Files: `skills/spec-stewardship/SKILL.md`, U
  Done when: U passes; *Records at archive* sits between the archive and `make fix-spec-links`.
- [ ] 4.3 Changelog · DEC-10 · small 0
  Files: `CHANGELOG.md`
  Done when: Added line "source-changes: the integrity guard watches `architecture/` and `model/`,
  `make records-flip` makes an archived change's records present, `make check-fit` reports a
  development change that edits the source".

## Roadmap

Stage 1: 1.1 to 1.4. Stage 2: 2.1, 2.2 (after `architecture-records` lands). Stage 3: 3.1 to 3.3.
Stage 4: 4.1 to 4.3. Proof is these pytest files; no paid run, no scenario run (DEC-12).

## Verification

`make validate` green; T, U and the four new test files pass, the LinkML ones at 1.12.1;
`openspec validate source-changes --strict`.
