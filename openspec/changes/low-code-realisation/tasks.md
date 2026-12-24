> Derives from: the EPIC `low-code-realisation` in `proposal.md`

Impact: every code file is new; no indexed symbol changes. One PR per stage. `PS` is
`skills/platform-realisation`, `T` is `PS/scripts/platform_state`, `EV` is this change's `evidence/`.

## 1. Stage 1: the baseline and the round-trip trial

- [x] 1.1 Commit the trial case, then its two baselines on 5.2.0 · D-11 · DEC-10
  Files: `EV/cases.md`, `EV/measure.md`
  Steps: the case first, neutral, naming no style, in its own commit; then one engineered run to a
  running application and one `low-code` run to its stop, each counted as D-11.
  Keep: the case unchanged afterwards. Done when: the `low-code` row exists and the engineered row
  is the named task 2.0 (D-3 of the delivery decisions).
- [x] 1.2 Add disposable instances and the fixtures · D-5 · D-12
  Files: `tests/platform/compose.yaml`, `tests/platform/fixtures.py`, `Makefile`
  Steps: two instances of each platform, pinned versions, throwaway secrets from the environment;
  `fixtures.py` builds D-5's wired fixture on A; target `platform-roundtrip` (runs 3.4's check).
  Keep: `make test` collects nothing here. Done when: both instances start and A holds the fixtures.
- [x] 1.3 Try the n8n round trip · D-5 · DEC-4
  Files: `EV/roundtrip.md`
  Steps: candidates in order; record commands, volatile fields, lost settings, what can be changed
  as files. Keep: fixture data only. Done when: a row with the candidate chosen, or `none`.
- [x] 1.4 Try the Appsmith round trip · D-5 · DEC-4
  Files: `EV/roundtrip.md`
  Steps: as 1.3; also whether the edition offers Git sync. Done when: the Appsmith row exists.
- [x] 1.5 Try the NocoDB round trip · D-5 · DEC-4
  Files: `EV/roundtrip.md`
  Steps: as 1.3; check views, links and select options one by one. Done when: the NocoDB row exists,
  and the lead has logged it.
- [x] 1.6 Try the three wired together · D-4a · D-5 · DEC-4
  Files: `EV/roundtrip.md`
  Steps: load all three into B with new ids filled; record every place an id or address occurs.
  Done when: the page reads rows and the button's workflow writes one on B, and the lead has logged
  "continue" or stopped the delivery.

## 2. Stage 2: the state tool without platforms

- [x] 2.0 Finish the engineered baseline row (D-11)
  Files: `EV/measure.md`
  Done when: the engineered row holds its measured figures or its capped stop.
- [x] 2.1 Write the snapshot model and normalisation · D-3 · D-4
  Files: `T/models.py`, `T/port.py`, `tests/test_platform_state_models.py`
  Steps: tests first: stable bytes on reordered input, digest, duplicate name refused, placeholders
  written and filled, an unresolved one refused (D-4a).
  Keep: stdlib only. Done when: the tests pass.
- [x] 2.2 Write `capture` and `drift` · D-3 · DEC-2 · DEC-3
  Files: `T/services.py`, `tests/test_platform_state_capture.py`, `tests/platform_fake.py`
  Steps: tests first: INV-2's capture, delete and hand-change tests, the three `drift` results,
  capture refused on a target only behind `HEAD`, all-or-nothing on one failing tool, removal refused
  without `--allow-removal`, dirty folders refused. Done when: the tests pass.
- [x] 2.3 Write the secret gate · D-6 · DEC-5
  Files: `T/secrets.py`, `T/services.py`, `tests/test_platform_state_secrets.py`
  Steps: tests first: each name pattern, number and expression allowed, a listed exception, data fields dropped, URL with password, `gitleaks` absent,
  refused capture leaves `platform/` unchanged, no value in output.
  Done when: the tests pass.
- [x] 2.4 Write `load` and its refusals · D-7 · DEC-3 · DEC-6
  Files: `T/services.py`, `tests/test_platform_state_load.py`
  Steps: tests first: the five refusals, unset `kind` read as `live`, part failure then rerun,
  removal and rename, activity kept, not-kept setting, INV-2's load tests. Done when: the tests pass.
- [x] 2.5 Add the command line · D-3
  Files: `T/cli.py`, `T/__init__.py`, `tests/test_platform_state_cli.py`
  Steps: test first: each command's exit codes on the fake; a missing or malformed `platform.toml`
  exits 2 with one line. Done when: the tests pass.

## 3. Stage 3: the three platforms

- [x] 3.1 Write the n8n adapter · D-5 · D-6
  Files: `T/adapters/n8n.py`, `tests/test_platform_adapter_n8n.py`
  Steps: tests first on responses saved in 1.3: allow-list, all pages read,
  placeholders, `pinData` dropped, activity. Done when: the tests pass and the n8n round trip of 3.4 passes.
- [x] 3.2 Write the Appsmith adapter · D-5 · D-6
  Files: `T/adapters/appsmith.py`, `tests/test_platform_adapter_appsmith.py`
  Steps: as 3.1 with the candidate of 1.4. Done when: the tests pass and its round trip passes.
- [x] 3.3 Write the NocoDB adapter · D-5 · D-6
  Files: `T/adapters/nocodb.py`, `tests/test_platform_adapter_nocodb.py`
  Steps: as 3.1; removal and type change reported as destructive; no record is read.
  Done when: the tests pass and its round trip passes.
- [x] 3.4 Write the round-trip check and the demo rows · D-3 · D-5 · DEC-2
  Files: `T/demo.py`, `tests/platform/roundtrip.py`, `tests/test_platform_state_demo.py`
  Steps: test first: `demo` refuses a `live` target, reads `platform/demo/` (written with
  `linkml-convert` from the model's example instances), skips existing keys, so run twice adds nothing.
  Done when: `make platform-roundtrip` passes for every platform not limited in 1.3 to 1.5.

## 4. Stage 4: the skill, the phases and the status

- [x] 4.1 Write the skill and register it · D-1 · D-8 · DEC-1
  Files: `PS/SKILL.md`, `bundles.yaml`, `facets.yaml`
  Steps: setup (folders, `platform.toml` with targets and `kind`, first capture), build, operation,
  workflow prototype, the cycle, the safety rules, `## Boundary & Related Skills`; `make bundles`,
  `make skill-inventory`. Keep: no rule of another skill restated. Done when: `make lint` passes.
- [x] 4.2 Write the platform references and the config template · D-1 · D-2 · D-8
  Files: `PS/references/{appsmith,nocodb}.md`, `PS/references/n8n.md`, `PS/assets/platform.toml`
  Steps: from `EV/roundtrip.md` only: mechanism, versions, hand steps, what the agent may change
  as files. Done when: every claim traces to a row of the trial.
- [x] 4.3 Add ownership and trigger probes · D-1
  Files: `tests/ownership.yaml`, `tests/trigger_probes.yaml`
  Steps: capability `platform-realisation`; one positive probe, near misses for `development-style`
  and `ui-testing`. Done when: `make lint` and the probe tests pass.
- [x] 4.4 Write the status script · D-10 · DEC-8
  Files: `skills/development-style/scripts/progress.py`, `skills/development-style/assets/within.tsv`, `tests/test_progress.py`
  Steps: INV-1's property test first, `low-code` after `discovery/3` shows `platform/1`, then exit 2 cases. Done when: the tests pass.
- [x] 4.5 Give the phases their owner and the low-code rules · D-9 · D-10 · DEC-7
  Files: `skills/development-style/assets/phases.tsv`, `skills/development-style/SKILL.md`, `tests/test_development_style.py`
  Steps: test first: no phase of the `low-code` path is `planned`; then the data, the order rule and
  the status rule. Keep: `styles.tsv`, `gate.tsv`, `questions.tsv`. Done when: `make test` passes.

## 5. Stage 5: the user page and the trial

- [x] 5.1 Write the first-use page · DEC-9
  Files: `docs/modules/ROOT/pages/bundles/meaningfy-building/low-code.adoc`, `docs/modules/ROOT/pages/bundles/meaningfy-building/index.adoc`, `docs/modules/ROOT/nav.adoc`
  Steps: what to have (instances, keys, `gitleaks`), the first sentence to say, what the status block
  means, how to recreate from git, what git does not hold. No command the reader must compose.
  Done when: `make build-docs` passes and a reader who has not seen the change follows it.
- [x] 5.2 Record the change · DEC-1
  Files: `CHANGELOG.md`, `README.md`
  Steps: an Unreleased entry; the skill's row. Done when: `make lint` passes.
- [x] 5.3 Move the scenarios · D-12
  Files: `tests/features/platform-realisation.feature`, `tests/features/development-styles.feature`
  Steps: move `features/platform-realisation.feature`; put the scenarios of
  `features/development-styles.feature` into `tests/features/development-styles.feature`, replacing
  its planned-phase scenario; each scenario names the test that proves it or is `@manual` with its
  run line. Done when: `make validate` passes.
## Open todos

- Open todo (owner 2026-12-24: trial will be run once we release and deploy) 5.4 Run the trial and measure · D-11 · DEC-10
  Files: `EV/measure.md`, `EV/trial.md`
  Steps: the unchanged case on the released skill in a fresh `low-code` repository, by a person who did
  not build the skill; count; recreate on empty instances from git; record every stop and whether its
  status block was right. Done when: both rows and the pass or fail of the success measure are written.

## Roadmap

- [x] 1.1
- [x] 1.2
- [x] 1.3
- [x] 1.4
- [x] 1.5
- [x] 1.6
- [x] 2.0
- [x] 2.1
- [x] 2.2
- [x] 2.3
- [x] 2.4
- [x] 2.5
- [x] 3.1
- [x] 3.2
- [x] 3.3
- [x] 3.4
- [x] 4.1
- [x] 4.2
- [x] 4.3
- [x] 4.4
- [x] 4.5
- [x] 5.1
- [x] 5.2
- [x] 5.3

## Verification

`make validate` green and `make platform-roundtrip` green. Task 5.4's result against the success
measure is an open todo (D-17).
