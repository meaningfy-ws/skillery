> Derives from: EPIC `mutation-on-changed-code`. `<T>` = `skills/project-setup/assets/templates`, `<r>` = `tests/test_mutate_changed.py`, `<x>` = `tests/test_mutation_text.py`, `<sc>` = `tests/scenarios/meaningfy-building/epic-delivery/tester-survivor-rows`. Riskiest: 1.2. Impact: symbols all new.

## 1. Stage 1: the target

- [ ] 1.1 Pin fermut, ignore `.fermut/` · D-1 · D-3 · DEC-10 · small 2
  Files: `requirements-dev.txt`, `<T>/root/dot-gitignore`
  Done when: `.venv/bin/fermut --version` prints `fermut 0.9.3`.
- [ ] 1.2 Print survivors on changed lines · D-2 · DEC-11 · small 45
  Files: `<T>/tests/mutate_changed.py`, `<r>`
  Steps: M-1, M-2, M-6 red; D-2 steps 1, 3, 5. Done when: they pass.
- [ ] 1.3 The exits · D-2 · DEC-11 · small 20
  Files: `<T>/tests/mutate_changed.py`, `<r>`
  Steps: M-3, M-4, M-7, M-8 red; D-2 steps 2, 4. Done when: they pass.
- [ ] 1.4 Tree stays clean · D-2 · DEC-11 · small 5
  Files: `<T>/tests/mutate_changed.py`, `<r>`
  Steps: M-5. Done when: it passes three runs in a row.
- [ ] 1.5 Render the runner; the three targets · D-1 · D-3 · DEC-6 · DEC-7 · DEC-8 · small 15
  Files: `skills/project-setup/scripts/scaffold.sh`, `<T>/root/Makefile.tmpl`, `<r>`
  Steps: M-9, S-3 red; D-3. Keep: `CHECKS`, `ADVISORY`, `check-all`, `ci-*`. Done when: M-9, S-3, `tests/test_project_setup_templates.py` pass.
- [ ] 1.6 Count `# fermut: ignore` · D-6 · DEC-2 · small 1
  Files: `<T>/quality/check_test_integrity.py`, `tests/test_check_test_integrity.py`
  Steps: a red test expecting `suppressions added: 1`. Done when: the file's tests pass.

## 2. Stage 2: the method

- [ ] 2.1 Tester brief step · D-4 · D-7 · DEC-1 · DEC-4 · DEC-5 · small 4
  Files: `skills/epic-delivery/references/team-and-briefs.md`, `<x>`
  Steps: T-1 red. Done when: T-1 passes; `git diff -U0` against the merge base adds ≤ 4 lines, all in *Adversarial tester*.
- [ ] 2.2 Ledger row · D-5 · DEC-3 · small 1
  Files: `skills/epic-delivery/references/stage-loop.md`, `<x>`
  Steps: T-2 red. Done when: T-2 passes.
- [ ] 2.3 Reading a run · D-5 · DEC-3 · small 8
  Files: `skills/test-suite-care/references/measuring.md`, `<x>`
  Steps: T-4 red. Done when: T-4 passes; `make lint` green.
- [ ] 2.4 `ADQ` reason · D-5 · DEC-9 · small 1
  Files: `skills/test-strategy/references/software.md`, `<x>`
  Steps: T-3 red. Done when: T-3 and `tests/test_test_strategy*.py` pass.
- [ ] 2.5 CHANGELOG, bundles · DEC-3
  Files: `CHANGELOG.md`
  Steps: `### Added` line naming the targets and the tester's rows; `make bundles`. Done when: `make validate` green.
- [ ] 2.6 Scenario input and score · DEC-12 · show the owner before starting
  Files: `<sc>/input/`, `<sc>/expected.md`, `<sc>/score`
  Steps: input: the fixture, Critical, committed; `score` holds the 13 survivors: `score: 1` if one row each, valid ending. Done when: right on a good and a reasonless report.
- [ ] 2.7 Scenario run files · DEC-12 · show the owner before starting
  Files: `<sc>/scenario.yaml`, `<sc>/limits.yaml`
  Steps: entry `meaningfy-building:epic-delivery`; prompt: the riskiest task's tester; `Bash(make *)`, `Bash(git *)`. Done when: `tools/scenarios/layout.py` loads it.

## Roadmap

- [ ] 1.1 to 1.6; then 2.1 to 2.5; 2.6, 2.7 if the owner keeps the scenario

## Verification

`make validate`; `openspec validate mutation-on-changed-code --strict`; the *Demo*.
