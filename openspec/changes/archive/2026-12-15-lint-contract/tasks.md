> Derives from: EPIC `lint-contract` (`proposal.md`). Each task: tests first, at most three files, one behaviour. `· small <n>` marks a task for bundling, `n` its estimated added lines outside tests and docs. Impact: GitNexus `impact(upstream)`, index 64 commits behind HEAD, so indicative; a task creating only new symbols has none. `make lint` and `make test` stay green after every task.

## 1. Stage 1: the contract and its harness (DEC-2, 3, 5, 6, 7, 8, 10, 11)

- [x] 1.1 `tools/repo_lint/contract.py`, `tools/repo_lint/registry.yaml` (`checks: []`), `tests/test_lint_contract.py`: `Finding`, `Exempt`, `CheckResult`, `Report`; `load_registry` with its three errors; `run(repo)` over `ALL_CHECKS`, the legacy advisory tuple, then the rows; a crash becomes a blocking finding; exit 1 iff a blocking finding (`design.md#d-1`, INV-5). Impact: new symbols only.
- [x] 1.2 `tools/repo_lint/lint.py`, `tests/test_lint_contract.py`: first pin the pre-change `main` output on a failing and a clean synthetic tree as two snapshots; then `main` calls `contract.run` and `render_text` (imported inside `main`), and `ADVISORY_CHECKS` (label, function) replaces `_print_trigger_notes`; both snapshots still match (`design.md#d-2`, `design.md#d-1`). Impact:
  - `main` LOW; d=1 `tools/repo_lint/__main__.py`, `tools/repo_lint/lint.py`, `tests/test_repo_lint.py::test_cli_returns_zero`; 11 call sites unresolved (lower bound)
  - `_print_trigger_notes` LOW; d=1 `main`; d=2 `__main__.py`, `test_cli_returns_zero`
- [x] 1.3 `tools/repo_lint/contract.py` `write_json`, `tests/test_lint_contract.py`: the D-3 object, keys and findings sorted, `overdue` from `REPO_LINT_DATE` or today (`design.md#d-3`, INV-3) · small 40
- [x] 1.4 `tools/repo_lint/lint.py` `main` `--json <path>`, `Makefile` `lint` adds `--json .gates/lint.json`, `tests/test_lint_contract.py`: an unwritable path prints one stderr line and exits 1 (`design.md#d-3`). Impact: `main` LOW (as 1.2) · small 15
- [x] 1.5 `tools/repo_lint/checks/__init__.py`, `tests/test_lint_fixtures.py`: the harness parametrized over the real registry's rows, and a self-test with a toy row whose fail tree passes, which must fail (`design.md#d-5`, INV-2). Impact: new symbols only.
- [x] 1.6 `tools/repo_lint/checks/contract_checks.py` (`requirement_ids`, `check_cites_requirement`), its `registry.yaml` row (`LI-2`, blocking), `tests/lint_fixtures/check_cites_requirement.yaml`: first read economy-rules' archived design for the catalogue's shape and adapt `requirement_ids` only (`design.md#d-4`, INV-1, A-1). Impact: new symbols only.
- [x] 1.7 `contract_checks.py` `check_has_fixture`, its row (`LI-3`, blocking), `tests/lint_fixtures/check_has_fixture.yaml` (`design.md#d-4`, INV-2). Impact: new symbols only · small 30
- [x] 1.8 `contract_checks.py` `check_declares_level`, its row (`LI-4`, blocking), `tests/lint_fixtures/check_declares_level.yaml` (`design.md#d-4`, INV-1) · small 30
- [x] 1.9 `tests/test_lint_contract.py`: the legacy ratchet with the 52 names of 2026-12-15 (one example each for add and rename); INV-3 property, two full-repository runs with `socket.socket` raising, byte-identical JSON; INV-5 one example per path (`design.md#d-7`, INV-3, INV-4, INV-5)

## 2. Stage 2: probe coverage on the contract, docs (DEC-9)

- [x] 2.1 `tools/repo_lint/checks/probe_coverage.py`, its `registry.yaml` row (`SK-2`, blocking), `tests/lint_fixtures/probe_coverage.yaml`: pass tree a listed skill with a probe and a procedure without one; fail tree one `expect` each for an unknown skill, a procedure probe and a listed skill with no probe; the procedure is reported exempt (`design.md#d-6`). Impact: reads `_skill_dirs` and `_procedures`, edits neither (`_procedures` LOW, d=1 `procedure_preload`, `trigger_probe_report`).
- [x] 2.2 `tools/repo_lint/lint.py`, `tests/test_repo_lint.py`, `tests/test_repo_lint_negative.py`: remove `trigger_probe_report` and its `ADVISORY_CHECKS` row; remove `test_trigger_probes_reference_real_skills`, `test_probe_expecting_a_procedure_is_an_error`, `test_trigger_probe_coverage_leaves_procedures_out` (cases now in the fixture); add one example in `test_repo_lint_negative.py` that a tree without `tests/trigger_probes.yaml` gives a `probe_coverage` finding (`design.md#d-6`, `design.md#d-7`). Impact:
  - `trigger_probe_report` LOW, exact; d=1 the three tests above and `_print_trigger_notes` (`ADVISORY_CHECKS` after 1.2); d=2 `main`
- [x] 2.3 `docs/development/governance.md` "Adding a check" (at most 12 lines, pointing to `openspec/specs/lint-contract/spec.md` after archive and to this design), `CHANGELOG.md` line (`design.md#the-check-contract`) · small 0

## Open todos

- [ ] OQ-1 Move the lint into core (CO-3) in a later EPIC; why: DEC-4 kept it Skillery-only (`design.md#open-questions`).
- [ ] OQ-2 Owner: drop the roadmap's direct fix "trigger probes for the six skills" or define a procedure probe; why: it conflicts with DEC-9 and would turn `probe_coverage` red (`design.md#open-questions`).
- [ ] OQ-3 A check that each requirement enforced by `lint` has a check (LI-5 coverage); why: cut by R-0021 (`design.md#open-questions`).
- [ ] OQ-4 Each later EPIC moves the legacy checks it changes onto the contract; why: DEC-2 (`design.md#d-7`).
- [ ] OQ-5 Owner validates DEC-2 to DEC-11 and X-1 to X-10; why: decided by recommendation while away (`inputs/qa.md`).

## Roadmap

- [x] 1.1 · 1.2 · 1.3 · 1.4 · 1.5 · 1.6 · 1.7 · 1.8 · 1.9
- [x] 2.1 · 2.2 · 2.3

## Verification

`make validate` and `make validate-spine` green on each stage's head commit (X-8, local gates);
`openspec validate lint-contract --strict`; the stage report records `make lint`'s time (`design.md#d-8`);
the clarity gate in `evidence/clarity-gate.md`.
