> Derives from: `product-discovery` EPIC (`proposal.md`)

`T/` is `skills/product-discovery/assets/template/`, `F/` is `tests/fixtures/prototype/`, `Q/` is
`skills/project-setup/assets/templates/quality/`; `specs/`, `evidence/`, `features/`: this change. `T/` files start from `evidence/spike.md#tested-template-files`.
Impact: no existing symbol touched. `small <n>`: added lines
outside tests and docs. An edit in `Q/` ends with `make bundles`.

`C` is the registry of D-10.

## 1. The screen kind

- [x] 1.1 Report a schema that lacks a table's class · D-3 · small 5
  Files: `Q/check_records.py`, `tests/test_check_records.py`
  Steps: `test_schema_without_class_is_setup_error` (schema copy without `Risk`), red; edit `check`.
  Keep: every message and exit code. Done when: one line, exit 2, no traceback.
  Impact: `check` CRITICAL label, false (D-3); d1 `main` in both record scripts; d2 one.
- [x] 1.2 Check screen rows · D-1 · DEC-4 · DEC-5 · small 25
  Files: `quality/architecture-records/records.yaml`, `Q/check_records.py`, `tests/test_check_records.py`
  Steps: INV-3's tests, `test_screen_passes`, `test_screen_wrong_id_fails`, red; schema, tables.
  Keep: every existing kind. Done when: green, each failure naming `screens.csv` and the row.
  Impact: `TABLES`, `RELATIONS`: 0 callers (constants, used in the two scripts).
- [x] 1.3 Render screens · D-1 · small 1
  Files: `Q/render_records.py`, `tests/test_render_records.py`
  Steps: `test_rdf_screen_serves_use_case` on a copy of the sample with its own `screens.csv`, red
  (`KeyError`); the `ROOT_SLOTS` line.
  Keep: `turtle`. Done when: `SC-1` is one subject with a triple to `UC-W1`.
  Impact: `ROOT_SLOTS`: 0 callers.
- [x] 1.4 Add screen rows to the sample project, after 1.3 · D-8 · small 0
  Files: `tests/fixtures/sample-project/architecture/modules/architecture/examples/screens.csv`, `tests/test_check_records.py`
  Steps: `SC-1` present serving `UC-W1 UC-B1.1`, `SC-2` planned by `add-rate-limit`, the
  sample's open change; `test_no_readers_list_fails` counts every `*.csv`.
  Keep: the other tables. Done when: both record test files pass.
- [x] 1.5 Name the screens in the homes · DEC-4 · D-10 · small 1
  Files: `skills/living-specification/SKILL.md`
  Steps: the cell lists screens and reads "the record tables", with no number.
  Keep: at most 6,144 bytes.
  Done when: the cell names screens and no number of tables; `make lint` green.
- [x] 1.6 Register the screens table, after 1.4 · D-10 · small 1 · not triggered (`C` not on `develop`, 2026-12-22)
  `artefact-governance` adds the row (D-10).
- [x] 1.7 Name the screen kind in a delta of `architecture-records` · D-1 · D-10 · DEC-4 · small 0
  Files: `specs/architecture-records/spec.md`
  Steps: an interim MODIFIED copy of both requirements; 4.2 writes the final one.
  Done when: strict validation passes, and that test where it exists.

## 2. The template and its gates

- [x] 2.1 Turn model instances into JSON and types · D-5 · DEC-6 · small 60
  Files: `T/scripts/prepare_model.py`, `tests/test_prepare_model.py`
  Steps: red first, on a small schema in a temporary folder: INV-2's model tests,
  `test_dates_and_decimals_are_typed`, one test per prepare-model row of the error matrix.
  Keep: no hand-written type. Done when: green.
- [x] 2.2 Write the adapter switch from the domain folders · D-5 · D-6 · DEC-3 · small 25
  Files: `T/scripts/prepare_model.py`, `tests/test_prepare_model.py`
  Steps: `test_domains_wired`, `test_no_domain_writes_empty_module`, `test_bad_domain_name_fails`, red.
  Done when: the output equals the spike's `domains.ts`.
- [x] 2.3 Pin the toolchain · D-5 · D-6 · DEC-3 · small 60
  Files: `T/package.json` (lock generated), `T/tsconfig.json`, `T/vite.config.ts`
  Steps: pins from `evidence/spike.md#pins`; `npm install` once.
  Keep: exact versions. Done when: `npm ci` passes.
- [x] 2.4 Type both adapters against the interface · D-6 · DEC-3 · small 25
  Files: `T/src/adapter.ts`, `T/src/http.ts`, `T/prototype.json`
  Keep: one cast, in `getJson`. Done when: `npm run typecheck` passes.
- [x] 2.5 Show the neutral home screen · D-6 · small 25
  Files: `T/index.html`, `T/src/main.tsx`, `T/src/App.tsx`
  Keep: no project name, no styling system. Done when: `typecheck` and `npm run build` pass.
- [x] 2.6 Lint with the bans · D-7 · DEC-8 · small 45
  Files: `T/eslint.config.js`, `T/.gitignore`
  Keep: `--no-inline-config`. Done when: `npm run lint` passes on the template.
- [x] 2.7 Test the home screen in Chromium · D-7 · small 15
  Files: `T/playwright.config.ts`, `T/tests/app.spec.ts`
  Keep: `ui-testing` UI-2 to UI-7, UI-9; `reuseExistingServer: false`. Done when: `npm run e2e` passes.
- [x] 2.8 Give the fixture a model · D-8 · small 0
  Files: `F/model/schema.yaml`, `F/model/instances/requests.yaml`, `F/prototype.json`
  Steps: class `Request` with a date, a decimal, an enum and a pattern; two instances.
  Done when: `prepare_model.py` exits 0 on it.
- [x] 2.9 Give the fixture its two adapters · D-6 · D-8 · small 0
  Files: `port.ts`, `mock.ts`, `live.ts` in `F/src/domains/requests/`
  Steps: operations `list()` and `get(id: string)`. Done when: `typecheck` passes on template plus overlay.
- [x] 2.10 Give the fixture two screens · D-8 · small 0
  Files: `F/src/App.tsx`, `F/tests/app.spec.ts`
  Steps: a list and a detail screen; the test opens both. Done when: the three gates pass.
- [x] 2.11 Prove the static gates reject faults · D-7 · D-9 · small 8
  Files: `tests/prototype/static_gates.py`, `Makefile`, `.github/workflows/validate.yml`
  Steps: one `npm ci` per session; clean template and fixture pass; the static tests of INV-1 and
  INV-2, `test_bad_instance_stops_gates`, `test_hand_type_fails`, `test_lint_violation_fails`,
  `test_suppression_fails`, `test_skipped_test_fails` (`skip`, `fixme`, `only`, `fail`); each asserts
  the failing file's name. Done when: `make prototype-static` and job `validate` green (Node 22).
- [x] 2.12 Prove the browser gate rejects a fault · D-7 · D-9 · RISK-2 · small 25
  Files: `tests/prototype/browser_gate.py`, `Makefile`, `.github/workflows/validate.yml`
  Steps: clean template and fixture pass; `test_removed_element_fails` names `tests/app.spec.ts`;
  `test_live_build_reads_live` (`/api` answered by the test); `test_model_edit_shows_after_model_step`
  (dev server); the job, in `nightly-issue` `needs`. Keep: Chromium only.
  Done when: `make prototype-e2e` green locally and the job green on the pull request.

## 3. The skill

- [x] 3.1 Record the baseline without the skill · D-11 · DEC-9
  Files: `evidence/baseline.md`
  Steps: the "Before" run of `evidence/baseline-protocol.md#set-up`.
  Done when: replies, scores and date are under `## Before`.
- [x] 3.2 Write the stack reference · D-6 · D-11 · DEC-11
  Files: `skills/product-discovery/references/stack.md`
  Steps: the stack, adding a domain, `uv run npm run dev`, the live mode, shadcn as an option.
  Keep: no token, palette or model path. Done when: 3.3's budget check holds.
- [x] 3.3 Write the skill and its seed form · D-2 · D-3 · D-4 · D-11 · D-12 · DEC-1 · DEC-2 · DEC-7 · DEC-10
  Files: `skills/product-discovery/SKILL.md`, `skills/product-discovery/assets/prototype-seed.md`
  Keep: cite `live-conversation`, `ui-testing`, `architecture`, `conceptual-modelling`,
  `living-specification`; restate none.
  Done when: body at most 6,144 bytes, with references at most 24,576; description at most 320
  characters; `grep -ciE "react|vite|shadcn" SKILL.md` gives 0; the form has DEC-10's eight headings;
  the body states D-12's own pull request, its log lines and the page reading.
- [x] 3.4 Register and route the skill · DEC-9 · D-10 · small 4
  Files: `bundles.yaml`, `skills/skill-orchestration/references/meaningfy-building.md`, `C`
  Steps: bundle `meaningfy-building`; `make bundles`, `make skill-inventory`; where `C` exists, the owner
  of its row `screens` becomes `product-discovery` and `make artefact-overview` runs. Keep: other bundles.
  Done when: a second run of each changes nothing.
- [x] 3.5 Add probes, tripwire and the manual feature · DEC-1 · D-11 · small 10
  Files: `tests/trigger_probes.yaml`, `tests/ownership.yaml`, `tests/manual/product-discovery.feature` (from `features/`)
  Steps: positive "let's brainstorm the product with our business user and sketch the screens"; add
  `near_miss_of: product-discovery` to the existing "write a Playwright test for the login page"; tag
  `prototype-invents-nothing`, owner `product-discovery`, `claim_patterns: ["prototype invents nothing"]`,
  the phrase in the skill's Rules. Done when: `make validate` green.
- [x] 3.6 Equip the UX designer · DEC-12 · small 3
  Files: `skills/epic-delivery/references/team-and-briefs.md`, `skills/test-strategy/references/ui.md`
  Steps: the row reads "with `product-discovery`, its prototype loop only, on an approved seed; a gap
  or a new screen goes to the lead as a question"; `ui.md` no longer calls the design skills external.
  Keep: no new agent. Done when: `grep -rn "the design skills" skills/` prints nothing.
- [x] 3.7 Add the user docs · DEC-9 · small 3
  Files: `README.md`, `CHANGELOG.md`
  Steps: bundle cell, skill count from `bundles.yaml`, an "I want to" row; one `[Unreleased]` line.
  Done when: `make validate` green.
- [x] 3.8 Record the run with the skill · D-11 · DEC-9
  Files: `evidence/baseline.md`
  Steps: the same protocol, its "After" set-up. Done when: six of six under `## After`.

## 4. Acceptance

- [x] 4.1 Run the demo with the owner · DEC-2 · DEC-7 · DEC-10
  Files: `evidence/acceptance.md`
  Steps: the `@manual` feature in the protocol's set-up project (`evidence/baseline-protocol.md#set-up`),
  session started there with `claude --plugin-dir <repository>/bundles/meaningfy-building`; link the CI
  run with the six faults.
  Done when: each scenario has pass or fail, date and environment, and the owner accepts.
- [x] 4.2 Write the final delta on `architecture-records`, last, just before the archive · D-10 · DEC-4 · small 0
  Files: `specs/architecture-records/spec.md`
  Steps: on the archive branch, rebased on `develop`: copy both requirements of 1.7 again from
  `openspec/specs/architecture-records/spec.md` as they then stand, with every kind and relation other
  changes added, then add the screen kind. State no number of tables.
  Done when: against the living spec the two differ only by the screen text; strict validation passes;
  `test_spec_names_every_table`, where it exists, passes on that branch.
  Result 2026-12-23: the delta of 1.7 differs from the living spec only by the screen text, so it stands;
  `validate --strict` (pinned 1.4.1) and the test pass.

## 5. Fix after the rejected demo

D-20, D-21; failures in `evidence/acceptance.md`. No unit test for skill text: scenario first (5.1),
then 4.1 again. `S/` is `skills/product-discovery/`; `S/SKILL.md` stays at most 6,144 bytes (5,819 now).

- [x] 5.1 Add the failing scenario, before any skill edit · D-18 · small 0
  Files: `tests/manual/product-discovery.feature`
  Steps: "Nothing unasked is shown": each message, state and navigation behaviour was said or approved.
  Done when: `make lint` green.
- [x] 5.2 Invent no message or behaviour · D-18 · DEC-2 · small 2
  Files: `S/SKILL.md`
  Steps: under Rules, loading, empty and error messages and the Back button: ask first, or leave out.
  Done when: the rule names them.
- [x] 5.3 Full use case path; ask for the page reading · scenario 5 · D-12 · small 3
  Files: `S/SKILL.md`
  Steps: `file` is `architecture/use-cases/<kebab-name>/spec.md`, unlike `decisions.csv`; ask outright
  whether the page was read, also when the check could not run.
  Done when: a row written so passes this repository's record check.
- [x] 5.4 Records and seed are merged first · scenario 6 · D-21 · small 4
  Files: `S/SKILL.md`, `S/assets/prototype-seed.md`
  Steps: approval ends by saying they merge first, in a pull request without `proposal.md`; the seed
  form opens telling its reader to say so before shaping if unmerged.
  Done when: both files say it.
- [x] 5.5 Missing fields are sent to the fit test · scenario 7 · DEC-10 · D-21 · small 2
  Files: `S/assets/prototype-seed.md`
  Steps: drop the column "Sent to the fit test"; say every field listed is sent (run at intake).
  Done when: no cell can say "not sent".

## Roadmap

- [x] 1.1 to 1.7 → 2.1 to 2.12 → 3.1 to 3.8 → 5.1 to 5.5 → 4.1 → 4.2, each in order

One pull request per stage (stage 5: D-21).

## Verification

`make validate`, `make validate-spine`, `make prototype-static`, `make prototype-e2e` green. The six
faults of `proposal.md#success-measure`, each naming its file: `test_mock_missing_field_fails`,
`test_live_signature_fails`, `test_bad_instance_stops_gates`, `test_screen_unknown_use_case_fails`,
`test_lint_violation_fails`, `test_removed_element_fails`.
