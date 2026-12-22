> Derives from: `rules-to-checks` (EPIC, `proposal.md`)

Impact (2026-12-20, grep, no code index): `MESSAGE_FORM` 1 caller; rest rules, templates, prose. No
HIGH or CRITICAL. Tests first. R = `quality/semgrep/report-only/`, Q = `tests/test_quality.py`,
P = `tests/test_project_setup_templates.py`, C = `skills/cosmic-python/references/`. A rule task:
files R`<id>.yaml` (with D-2's end date), R`<id>.py`, its owner file; fixture from D-1, cell from
D-5; done when `semgrep scan --test` (1.185.0), Q and `make lint` pass.

## 1. Stage 1: end dates and test rules

- [x] 1.1 End dates · D-2 · DEC-8 · small 15
  Files: Q, R`mfy-dict-as-model.yaml`, R`mfy-free-string-key.yaml`.
  Tests: `end_date_problems` none, malformed, passed, today; live. Done when: Q passes.
- [x] 1.2 `mfy-test-without-assert`, rule 17 (riskiest) · D-1 · DEC-11 · small 30
  Tests: `ruleid:` a bare test; `ok:` asserts in `with`, `for`, `if`; a reasoned suppression.
- [x] 1.3 `mfy-model-copy-update`, rule 6 · D-1 · DEC-19 · small 12
- [x] 1.4 `mfy-skip-without-issue`, rule 14 · D-1 · DEC-12 · small 20

## 2. Stage 2: layer rules

- [x] 2.1 Contract owner form · D-1 · DEC-10 · small 2
  Files: Q, `docs/development/quality.md`. Lane: `make test`, still proving the three forms.
- [x] 2.2 `mfy-contract-violation-caught` · D-1 · DEC-10 · small 15
  Owner: `skills/design-by-contract/SKILL.md`; also `test_design_by_contract_caps`.
- [x] 2.3 `mfy-model-not-on-strict-base` · D-1 · DEC-6 · small 15
- [x] 2.4 `mfy-adapter-built-in-service`, two cells (riskiest) · D-1 · DEC-6 · small 30
- [x] 2.5 `mfy-io-in-domain` · D-1 · DEC-14 · small 20
- [x] 2.6 `domain-no-io` gains four modules · D-1 · DEC-14 · small 4
  Files: `dot-importlinter.tmpl`, P (`test_domain_no_io_forbids_standard_io`).

## 3. Stage 3: make gates

- [x] 3.1 Edge pass · D-3 · DEC-9 · small 6
  Files: `Makefile.tmpl`, P, C`principles-and-anti-patterns.md`. Tests (Ruff): complexity 6 fails
  in `adapters/`, passes in `services/`.
- [x] 3.2 `check-features` · D-4 · DEC-13 · small 10
  Files: `Makefile.tmpl`, `tiers.tsv`, P. Tests, a stub `PYTEST` printing S1's lines: unbound
  scenario and `ERROR` fail with one line; the example passes silent; a crash fails. Done when: P
  and `tests/test_assurance_profile.py` pass.
- [x] 3.3 Cells of rule 15 and `CC-LSP` · D-5 · DEC-15 · small 0
  Files: C. Done when: Q passes.

## 4. Stage 4: trial and gate

- [x] 4.1 Trial, by the lead · D-5 · DEC-7 · small 0
  `semgrep scan --metrics=off --config quality/semgrep/report-only` on the project of closing round
  Q5; `evidence/trial-run.md`: each finding true or false. A false one: a rule fix and an `# ok:`
  case; still wrong at the close: report-only (RISK-6).

Tasks 4.2 to 4.8, D-5, DEC-7, small 0: `git mv` the rule's two files to `quality/semgrep/rules/`,
delete `report-only; ` from its cell. Lane: `test_semgrep_rule_fixtures_pass[rules]`, local. Done
when: Q passes.

- [x] 4.2 `mfy-test-without-assert`
- [x] 4.3 `mfy-model-copy-update`
- [x] 4.4 `mfy-skip-without-issue`
- [x] 4.5 `mfy-contract-violation-caught`
- [x] 4.6 `mfy-model-not-on-strict-base`
- [x] 4.7 `mfy-adapter-built-in-service` (kept report-only, D-12)
- [x] 4.8 `mfy-io-in-domain` (kept report-only, D-12)
- [x] 4.9 Region and counts · D-5 · DEC-3 · DEC-5 · small 25
  Files: `skills/meaningfy-code-review/SKILL.md`, Q (INV-3, INV-4). Done when: both pass; the file
  smaller and C no larger than at the start (planned -42, -51).
- [x] 4.10 Lists · DEC-16 · small 0
  Files: `quality/README.md` (seven rows), `docs/development/quality.md` (end date), `CHANGELOG.md`.
- [x] 4.11 Scaffold probe, by the lead · INV-5 · small 0
  `evidence/scaffold-probe.md`: a fresh skeleton, the tree's `quality/` as `.quality/`, `make install
  check-all`, exit 0.

## Roadmap

Stage 1: 1.1 to 1.4. Stage 2: 2.1 to 2.6. Stage 3: 3.1 to 3.3, merged into 2 when the lines allow.
Stage 4: 4.1 to 4.11; its PR carries the owner's approval of the moves. Rebase: `Makefile.tmpl` with
`mutation-on-changed-code`; `tiers.tsv` and rule 5 after `port-contract-tests`; Q and
`meaningfy-code-review` after `contracts-in-code`.

## Verification

`make validate`; `openspec validate rules-to-checks --strict`; 4.9 proves measures 1 and 2.
