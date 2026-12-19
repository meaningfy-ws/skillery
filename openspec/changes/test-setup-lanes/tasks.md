> Derives from: EPIC `test-setup-lanes` (DEC-1 to DEC-10; `design.md` D-1 to D-6). `<ps>` = `skills/project-setup`, `<t>` = `tests/test_project_setup_templates.py`, `<fx>` = `tests/fixtures/project-setup/lane-dry-runs.json`. One stage; riskiest task 1.2. Impact (upstream): `_lane_outputs`, `LANES`, `_run_lane_check` 0 dependents; templates and references not indexed.

## 1. Stage 1: profiles per lane and the characterisation lane

- [ ] 1.1 Register the profiles, `dev` by default · D-1 · DEC-3 · small 10
  Files: `<ps>/assets/templates/tests/conftest.py`, `<t>`
  Steps: P-1, P-3 red; D-1. Keep: the marker hook. Done when: P-1, P-3 pass.
- [ ] 1.2 Pass `gate` in `make test` only · D-2 · DEC-3 · small 1
  Files: `<ps>/assets/templates/root/Makefile.tmpl`, `<fx>`, `<t>`
  Steps: P-2, L-1 red; D-2; the fixture's `test` entry. Keep: other entries. Done when: P-2, L-1 and `test_every_lane_without_test_control_is_unchanged` pass.
- [ ] 1.3 Name `make test` in rule 10 · D-5 · DEC-8
  Files: `skills/cosmic-python/references/testing-checklist.md`
  Steps: D-5. Done when: `cosmic-python`'s prose size is not above its size before; `make lint` green.
- [ ] 1.4 Name the tester's profile · D-5 · DEC-9
  Files: `skills/epic-delivery/references/team-and-briefs.md`
  Steps: D-5. Done when: the Method holds the flag; `make lint` green.
- [ ] 1.5 Stamp and register `characterisation` · D-3 · DEC-4 · small 3
  Files: `<ps>/assets/templates/tests/conftest.py`, `<ps>/assets/templates/root/pytest.ini`, `<t>`
  Steps: P-4 red; D-3. Done when: P-4 passes.
- [ ] 1.6 Add `test-characterisation` · D-3 · DEC-4 · small 5
  Files: `<ps>/assets/templates/root/Makefile.tmpl`, `<fx>`, `<t>`
  Steps: L-2 red; D-3. Keep: `CHECKS`. Done when: L-2 and `test_the_queue_profile_writes_the_lane_check_and_it_passes` pass.
- [ ] 1.7 Pin first in the modernisation plan · D-4 · DEC-5 · DEC-7
  Files: `<ps>/references/modernizing-existing-projects.md`, `<ps>/references/testing-setup.md`
  Steps: D-4. Keep: *1. Assess*. Done when: `project-setup`'s prose size is not above its size before; `make lint` green.
- [ ] 1.8 CHANGELOG and bundles · DEC-1
  Files: `CHANGELOG.md`
  Steps: `[Unreleased]`, `### Changed`: "project-setup: Hypothesis profiles per lane, a `characterisation` lane; a modernisation pins behaviour first."; `make bundles`. Done when: `make validate` green.

## Roadmap

- [ ] 1.1 to 1.8, in order

## Verification

`make validate` once; `openspec validate test-setup-lanes --strict` with the pinned OpenSpec.
