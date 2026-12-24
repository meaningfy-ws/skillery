> Derives from: the EPIC `static-page-medium`

## 1. The static template and its model step

- [x] 1.1 Record the baseline with today's skill · DEC-1 · small 0
  Files: `openspec/changes/static-page-medium/evidence/baseline.md`
  Steps: run the six turns of
  `openspec/changes/archive/2026-12-23-product-discovery/evidence/baseline-protocol.md#turns` as
  there, the subagent told to read `skills/product-discovery/SKILL.md`, turn 1 ending "show it to
  me as static pages"; score the six questions; count packages installed and commands run before the
  first screen opens, as the success measure defines them.
  Keep: every skill file. Done when: the file holds the score, both counts and the replies, committed
  before task 1.2.
- [x] 1.2 Add the static mode to the model step · D-2 · DEC-2 · small 45
  Files: `skills/product-discovery/assets/template/scripts/prepare_model.py`,
  `tests/test_prepare_model.py`
  Steps: write the `test_static_*` tests named in `design.md`, INV-1 and INV-2, red; then
  `--static`, green.
  Keep: the folder mode's arguments, output and every existing test (lane: `make test`, job
  `validate`; `make prototype-static`, `prototype-e2e`).
  Impact (upstream, 2026-12-24, index 150 commits behind): `build` MEDIUM, `main` MEDIUM; the only
  in-scope caller is the script itself, the other hits are same-named symbols of unrelated files.
  Also `test_static_duplicate_stem_fails`. Done when: `make bundles`, then `make test` green.
- [x] 1.3 Add the static template · D-1 · D-3 · DEC-2 · small 40
  Files: `skills/product-discovery/assets/static/index.html`, `assets/static/app.js`,
  `assets/static/prototype.json`
  Steps: write the three files; open the page after the model step and before it.
  Keep: `assets/template/`. Done when: `make bundles` passes; task 1.6 proves the texts of D-3.
- [x] 1.4 Add the test setup of the static template · D-1 · D-6 · DEC-4 · small 30
  Files: `skills/product-discovery/assets/static/package.json`, `assets/static/package-lock.json`,
  `assets/static/playwright.config.ts`
  Steps: pin `@playwright/test` as `assets/template/package.json` does; make the lock file with
  `npm install --package-lock-only`; never write it by hand.
  Keep: the page files of 1.3. Done when: `npm ci` passes in a copy and `make bundles` passes.
- [x] 1.5 Add the static template's browser test · D-6 · DEC-4 · small 30
  Files: `skills/product-discovery/assets/static/tests/app.spec.ts`, `assets/static/.gitignore`
  Steps: write the home test and the helper that empties the data (D-6).
  Keep: the page files. Done when: `make bundles` passes; task 1.6 proves the test.
- [x] 1.6 Prove the static test and page in the repository · D-3 · D-6 · DEC-2 · DEC-4 · small 0
  Files: `tests/prototype/browser_gate.py`, `tests/prototype/conftest.py`
  Steps: one `npm ci` of a copy of the static template per session. On a copy with the script:
  `No data` before the model step; `npm run e2e` passes on the clean template; with the fixture
  model, a list screen in `app.js` and its two tests of D-6 it passes, one title holding `<b>` shown
  as literal text; it fails, naming the test, on a row typed beside the data, on the data replaced by
  typed rows, and on a removed heading of the earlier home screen; no file of the template but
  `package-lock.json` holds `http://`, `https://` or `fetch(`.
  Keep: the React browser tests. Done when: `make prototype-e2e` green (job `prototype-e2e`).

## 2. The skill

- [x] 2.1 Teach the two media · D-4 · D-5 · D-6 · DEC-1 · DEC-3 · DEC-4 · DEC-5 · DEC-6 · small 0
  Files: `skills/product-discovery/SKILL.md`, `skills/product-discovery/references/static.md`,
  `skills/product-discovery/assets/prototype-seed.md`
  Steps: re-read the three against `develop` (RISK-4); apply D-4 and D-5; `make bundles`,
  `make skill-inventory`.
  Keep: every rule not naming a medium; the body states no stack and grows by at most 600 bytes
  (RISK-5). Done when: `make lint` green.
- [x] 2.2 Add the trigger probes and manual scenarios · D-4 · D-5 · small 0
  Files: `tests/trigger_probes.yaml`, `tests/manual/product-discovery.feature`
  Steps: positive "mock up these screens as a static page so I can see them today", expect
  `product-discovery`; near miss "publish our docs as a static site", expect `technical-writing`,
  `near_miss_of: product-discovery`; copy the scenarios of `features/static-mock.feature`.
  Keep: existing probes. Done when: `make test` green.
- [ ] 2.3 Run the trial after the change · DEC-3 · DEC-4 · small 0
  Files: `openspec/changes/static-page-medium/evidence/trial.md`
  Steps: task 1.1's run again; score and count; compare with the baseline; below 6 of 6, or either
  count above zero, is a finding for the lead.
  Keep: skill files during the run. Done when: the file holds both results.
- [ ] 2.4 Tell users · DEC-1 · small 0
  Files: `README.md`, `CHANGELOG.md`
  Steps: the `product-discovery` row names static pages or React; one line under *Unreleased*.
  Keep: other rows. Done when: `make validate` and `make validate-spine` green.

## Roadmap

- [x] 1.1
- [x] 1.2
- [x] 1.3
- [x] 1.4
- [x] 1.5
- [x] 1.6
- [x] 2.1
- [x] 2.2
- [ ] 2.3
- [ ] 2.4

## Verification

`make validate`, `make validate-spine`, `make prototype-static`, `make prototype-e2e` green, and
`evidence/trial.md` meets the success measure of `proposal.md`.
