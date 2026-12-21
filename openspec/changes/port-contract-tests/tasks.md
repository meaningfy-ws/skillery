> Derives from: `port-contract-tests` (EPIC, `proposal.md`)

Impact (2026-12-19, upstream, repo skillery): `test_check_all_runs_separate_targets_in_parallel`,
`test_tc_07_check_contracts_exit_code_and_messages`: 0 impacted, risk UNKNOWN; templates, `tiers.tsv`
and prose are outside the index. No HIGH or CRITICAL. S = `skills/project-setup/assets/templates/quality/check_port_contracts.py`;
P = `tests/test_port_contracts.py`, a `CASES` table of tmp trees, each test written first.

## 1. The script

- [x] 1.1 Ports and contracts (riskiest) · D-1 · D-2 · DEC-2 · DEC-4 · small 60
  Files: S, P
  Tests: `CASES` rows port-without-contract, complete, protocol-port, abcmeta-port, no-adapters, missing-path,
  unparsable (error matrix); `test_quiet_iff_clean` (INV-1); `test_contract_class_missing`.
  Done when: they pass; S imports only the standard library.
- [ ] 1.2 Implementations · D-2 · DEC-1 · DEC-5 · small 35
  Files: S, P
  Tests: `test_new_implementation_untested`, `test_test_class_base_renamed`, `test_test_class_removed`
  (INV-2); rows exempt-adapter, abstract-subclass, fake-under-tests.
- [ ] 1.3 Exceptions · D-2 · DEC-3 · small 25
  Files: S, P
  Tests: rows raises-unproven, raises-tuple, bare-raises-import.
- [ ] 1.4 Help and the drifted fake · D-3 · DEC-1 · DEC-10 · small 20
  Files: S, P
  Tests: `test_help_shows_contract_example`; `test_drifted_fake_fails_shared_suite` runs pytest on a
  tmp tree (`pytest.ini` with `pythonpath = .`): `TestFakeOrderRepository` fails, the stand-in real
  adapter class in `tests/integration/` passes, the contract runs only through its two subclasses.

## 2. Wiring and rule

- [ ] 2.1 Registry row and target · D-4 · DEC-6 · DEC-11 · small 3
  Files: `skills/assurance-profile/assets/tiers.tsv`, `skills/project-setup/assets/templates/root/Makefile.tmpl`,
  `tests/test_project_setup_templates.py`
  Steps: first set the expected lists in `test_check_all_runs_separate_targets_in_parallel`
  (Standard `ADVISORY = check-port-contracts`; Critical `CHECKS` gains it after
  `check-architecture`); then the row and target. Keep: `tests/test_assurance_profile.py` unchanged.
  Done when: both test files pass.
- [ ] 2.2 Scaffold installs the script · D-4 · DEC-9 · small 1
  Files: `skills/project-setup/scripts/scaffold.sh`, `tests/test_project_setup_templates.py`
  Tests: `test_scaffold_installs_port_contract_check` (product: present; doc-only: absent); on the
  fresh skeleton `check_port_contracts.py <pkg> tests` exits 0.
- [ ] 2.3 Rule 5 and CHANGELOG · D-5 · DEC-7 · DEC-10 · small 0
  Files: `skills/cosmic-python/references/testing-checklist.md`, `CHANGELOG.md`
  Steps: replace lines 19 to 20 with D-5's block; Added line "port contract check:
  `check_port_contracts.py`, `make check-port-contracts`". Done when: the file is 1 byte smaller;
  `make lint` green.

## Roadmap

Stage 1: 1.1 to 1.4. Stage 2: 2.1 to 2.3.

## Verification

`uv run pytest tests/test_port_contracts.py tests/test_project_setup_templates.py
tests/test_assurance_profile.py` green, then `make validate`.
