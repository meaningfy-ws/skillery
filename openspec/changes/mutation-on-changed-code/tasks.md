> Derives from: EPIC `mutation-on-changed-code`. `<T>` = `skills/project-setup/assets/templates`, `<r>` = `tests/test_mutate_changed.py`, `<x>` = `tests/test_mutation_text.py`, `<sc>` = `tests/scenarios/meaningfy-building/epic-delivery/tester-survivor-rows`. Riskiest: 1.3.

Impact, from grep (GitNexus: UNKNOWN or not indexed): 1.8 `SUPPRESSIONS`: read by `suppressions`,
called once, in the same script. 1.3 reads `_git`, `PACKAGE` of `<T>/tests/changed.py`, unedited.

## 1. Stage 1: the target

- [x] 1.1 Re-check the pin, by the lead · D-1 · DEC-2 · small 0
  Files: `evidence/spike-mutation-tool.md`, `design.md`
  Steps: with the newest fermut: `<S>`'s run with a kill, M-5's signals, a red baseline, a comment-only change (a report exists), the marker; its date and licence. Done when: a dated line gives a result per DEC-2 criterion; if all hold, D-1 names that version.
- [x] 1.2 Pin fermut, ignore `.fermut/` · D-1 · D-3 · DEC-10 · small 3
  Files: `requirements-quality.txt`, `.github/workflows/validate.yml`, `<T>/root/dot-gitignore`
  Done when: after `make install`, `.venv/bin/fermut --version` prints the pin.
- [x] 1.3 Print survivors on changed lines · D-2 · DEC-11 · small 50
  Files: `<T>/tests/mutate_changed.py`, `skills/project-setup/scripts/scaffold.sh`, `<r>`
  Steps: M-1, M-2, M-11 red; the render line; D-2 steps 2 to 5. Done when: they pass, in CI too; `ruff check` and `mypy` pass on the rendered runner with the skeleton's config.
- [x] 1.4 Failures and gaps · D-2 · DEC-11 · small 20
  Files: `<T>/tests/mutate_changed.py`, `<r>`
  Steps: M-3, M-4, M-7, M-8, M-12, M-13 red; D-2 step 1 and the failure line. Done when: they pass.
- [x] 1.5 Tree stays clean · D-2 · DEC-11 · small 5
  Files: `<T>/tests/mutate_changed.py`, `<r>`
  Steps: M-5. Done when: it passes three runs in a row.
- [x] 1.6 The `mutate-changed` target · D-1 · D-3 · DEC-6 · small 6
  Files: `<T>/root/Makefile.tmpl`, `<r>`
  Steps: M-6, M-9 red; add S-3. Keep: `CHECKS`, `ADVISORY`, `check-all`, `ci-*`. Done when: M-6 (run, not skipped), M-9, S-3, `tests/test_project_setup_templates.py` pass.
- [x] 1.7 The beartype step · D-3 · DEC-8 · small 6 · cut whole if the owner drops it
  Files: `<T>/root/Makefile.tmpl`, `skills/epic-delivery/references/team-and-briefs.md`, `<r>`
  Steps: M-10 red; the target; D-3's brief line. Keep: as 1.6. Done when: M-10 (not skipped), S-3 pass.
- [x] 1.8 Count `# fermut: ignore` · D-6 · DEC-2 · small 1
  Files: `<T>/quality/check_test_integrity.py`, `tests/test_check_test_integrity.py`
  Steps: a red test expecting `suppressions added: 1`; `make bundles`. Done when: the file's tests and `tests/test_setup_manifest.py` pass.

## 2. Stage 2: the method

- [x] 2.1 Tester brief step · D-4 · DEC-1 · DEC-4 · DEC-5 · small 4
  Files: `skills/epic-delivery/references/team-and-briefs.md`, `<x>`
  Steps: T-1 red. Done when: T-1 passes; `git diff -U0` against the merge base is within D-4's limit, all in *Adversarial tester*.
- [x] 2.2 Ledger row · D-5 · DEC-3 · small 1
  Files: `skills/epic-delivery/references/stage-loop.md`, `<x>`
  Done when: T-2, first red, passes.
- [x] 2.3 Reading a run · D-5 · DEC-3 · small 8
  Files: `skills/test-suite-care/references/measuring.md`, `<x>`
  Steps: T-4 red. Done when: T-4 passes; `make lint` green.
- [x] 2.4 `ADQ` reason · D-5 · DEC-9 · small 1
  Files: `skills/test-strategy/references/software.md`, `<x>`
  Steps: T-3 red. Done when: T-3 and `tests/test_test_strategy*.py` pass.
- [ ] 2.5 Feature and CHANGELOG · DEC-3 · DEC-12 · small 0
  Files: `tests/features/mutation-on-changed-code.feature`, `CHANGELOG.md`
  Steps: one scenario per spec scenario, its header naming the test that proves it; `### Added` line. Done when: `make validate` green.
- [ ] 2.6 Scenario input and score · DEC-12 · show the owner before starting
  Files: `<sc>/input/`, `<sc>/expected.md`, `<sc>/score`
  Steps: input: the fixture, Critical, committed; `score` holds the 13 survivors: `score: 1` if one row each, valid ending. Done when: right on a good and a reasonless report.
- [ ] 2.7 Scenario run files · DEC-12 · show the owner before starting
  Files: `<sc>/scenario.yaml`, `<sc>/limits.yaml`
  Steps: copy both from `small-plan-one-task` beside it; change `id`, the prompt (the riskiest task's tester); add `Bash(make *)`, `Bash(uv run pytest *)`. Done when: `tools/scenarios/layout.py` loads it.

## Roadmap

- [ ] 1.1 to 1.8; then 2.1 to 2.5; 2.6, 2.7 if the owner keeps the scenario

## Verification

`make validate`; the *Demo*.
