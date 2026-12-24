> Derives from: the EPIC `static-page-medium`

## 1. The static template and its model step

- [ ] 1.1 Record the baseline with today's skill · DEC-1 · small 0
  Files: `openspec/changes/static-page-medium/evidence/baseline.md`
  Steps: run the six turns of
  `openspec/changes/archive/2026-12-23-product-discovery/evidence/baseline-protocol.md#turns` as
  there, the subagent told to read `skills/product-discovery/SKILL.md`, turn 1 ending "show it to
  me as static pages"; score the six questions; count packages installed and commands run before the
  first screen opens, as the success measure defines them.
  Keep: every skill file. Done when: the file holds the score, both counts and the replies, committed
  before task 1.2.
- [ ] 1.2 Add the static mode to the model step · D-2 · DEC-2 · small 45
  Files: `skills/product-discovery/assets/template/scripts/prepare_model.py`,
  `tests/test_prepare_model.py`
  Steps: write the `test_static_*` tests named in `design.md`, INV-1 and INV-2, red; then
  `--static`, green.
  Keep: the folder mode's arguments, output and every existing test (lane: `make test`, job
  `validate`; `make prototype-static`, `prototype-e2e`).
  Impact (upstream, 2026-12-24, index 150 commits behind): `build` MEDIUM, `main` MEDIUM; the only
  in-scope caller is the script itself, the other hits are same-named symbols of unrelated files.
  Also `test_static_duplicate_stem_fails`. Done when: `make bundles`, then `make test` green.
- [ ] 1.3 Add the static template · D-1 · D-3 · DEC-2 · small 40
  Files: `skills/product-discovery/assets/static/index.html`, `assets/static/app.js`,
  `assets/static/prototype.json`
  Steps: write the three files; open the page after the model step and before it.
  Keep: `assets/template/`. Done when: `make bundles` passes; task 1.4 proves the texts of D-3.
- [ ] 1.4 Test the static page in a browser · D-1 · D-3 · DEC-2 · small 3
  Files: `tests/prototype/browser_gate.py`, `skills/product-discovery/assets/static/.gitignore`
  Steps: a test copies the static template and the script to a temporary folder and opens
  `index.html` by file address with the installed Playwright, no web server: `No data` before the
  model step, `No screens yet.` after it; with the fixture model and a list added to `app.js`, the
  instance titles show, one holding `<b>` as literal text; no file of `assets/static/` holds
  `http://`, `https://` or `fetch(`.
  Keep: the React browser tests. Done when: `make bundles`, then `make prototype-e2e` green (job
  `prototype-e2e`).

## 2. The skill

- [ ] 2.1 Teach the two media · D-4 · D-5 · DEC-1 · DEC-3 · DEC-4 · DEC-5 · DEC-6 · small 0
  Files: `skills/product-discovery/SKILL.md`, `skills/product-discovery/references/static.md`,
  `skills/product-discovery/assets/prototype-seed.md`
  Steps: re-read the three against `develop` (RISK-4); apply D-4 and D-5; `make bundles`,
  `make skill-inventory`.
  Keep: every rule not naming a medium; the body states no stack and grows by at most 600 bytes
  (RISK-5). Done when: `make lint` green.
- [ ] 2.2 Add the trigger probes and manual scenarios · D-4 · D-5 · small 0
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

- [ ] 1.1
- [ ] 1.2
- [ ] 1.3
- [ ] 1.4
- [ ] 2.1
- [ ] 2.2
- [ ] 2.3
- [ ] 2.4

## Verification

`make validate`, `make validate-spine`, `make prototype-static`, `make prototype-e2e` green, and
`evidence/trial.md` meets the success measure of `proposal.md`.
