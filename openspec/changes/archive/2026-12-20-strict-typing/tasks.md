> Derives from: EPIC `strict-typing` (`proposal.md`). Impact (GitNexus, 2026-12-19): only 2.3's test is indexed, 0 upstream callers. `T` = `skills/project-setup/assets/templates`; `TP` = `tests/test_project_setup_templates.py`.

## 1. Stage 1: measure first (DEC-8, DEC-9)

- [x] 1.1 Take the token baseline · D-5 · DEC-9
- [x] 1.2 Run the ty spike · D-4 · DEC-8

## 2. Stage 2: the strict scaffold (DEC-1 to DEC-7)

- [x] 2.1 Make the mypy template strict · D-1 · DEC-1 · small 15
  Files: `T/root/mypy.ini.tmpl`, `TP`. Steps: a test renders through `scaffold.sh` and one reads the template, both asserting D-1's lines and two comments; then edit. Keep: no-src lines. Done when: both tests pass.
- [x] 2.2 Type-check `tests/` · D-2 · DEC-2 · small 1
  Files: `T/root/Makefile.tmpl`, `TP`. Keep: `CHECKS`. Done when: a recipe test and the `make -n check-all` test pass.
- [x] 2.3 Pyright `off` · D-2, D-6 · DEC-3 · small 3
  Files: `T/root/pyproject.toml.tmpl`, `TP`. Steps: rewrite the pyright test, then edit. Done when: it passes.
- [x] 2.5 Ruff `PGH003`, `ANN401` · DEC-5 · small 2
  Files: `T/root/ruff.toml.tmpl`, `tests/fixtures/quality/ruff/bad.py`. Steps: add a bare-ignore and an `Any` case, then select. Keep: `good.py` silent. Done when: the Ruff fixture tests pass.
- [x] 2.4 Run the strict probe, fix what it names · D-3 · DEC-1, DEC-2
  Files: at most three of `T/tests/conftest.py`, `T/tests/changed.py`, `T/tests/feature/test_example.py`, `skills/project-setup/scripts/scaffold.sh`, `T/root/mypy.ini.tmpl`. Keep: no strict flag relaxed. Done when: `make typecheck lint` passes on a product and a library skeleton.
- [x] 2.6 Suppression rule covers `type: ignore` · DEC-5 · small 1
  Files: `quality/semgrep/suppressions/mfy-suppression-without-reason.{yaml,py}`. Steps: `ruleid` cases (`# type: ignore[arg-type]`, `# TYPE: IGNORE[misc]`), an `ok` case with a reason; then the pattern. Done when: the Semgrep fixture test passes.
- [x] 2.7 Narrow checks row · D-2 · DEC-4 · small 1
  Files: `T/agentic/AGENTS.md.tmpl`, `TP`. Done when: a row test, the gate-shape and size tests pass.
- [x] 2.8 `config-files.md` and changelog (naming RISK-8) · D-8 · DEC-5
  Files: `skills/project-setup/references/config-files.md`, `TP`, `CHANGELOG.md`. Steps: a text test (`type: ignore` named, *Hooks* line gone), then edit. Done when: it passes.
- [x] 2.9 Ratchet asset and step · D-7, D-8 · DEC-7
  Files: `T/root/mypy-ratchet.ini`, `skills/project-setup/references/modernizing-existing-projects.md`, `TP`. Steps: an asset test (D-7's section and comment, no `pretty`), then write. Done when: it and `make lint` pass; D-8's net is at most 0.
- [x] 2.10 Acceptance probe, no paid run (decision 13) · D-3 · DEC-1 to DEC-5
  Files: `tests/manual/strict-typing.feature` (from `features/strict-typing.feature`), `evidence/acceptance.md`. Steps: run each scenario on fresh skeletons; record name, result, date, environment. Done when: all pass, or each failure is a `D-n` with a fix task.
- [x] 2.11 Library skeleton passes its full gate · D-9
  Files: `T/root/dot-coveragerc`, `TP`. Done when: `make check-all` exits 0 on a fresh library skeleton.
- [x] 2.12 Reason form mypy accepts · D-10
  Files: `config-files.md`, `CHANGELOG.md`, `TP`. Steps: test `# type: ignore[<code>]  # -- <reason>`, then edit. Done when: it passes.

## Roadmap

- [x] 1.1
- [x] 1.2
- [x] 2.1
- [x] 2.2
- [x] 2.3
- [x] 2.5
- [x] 2.4
- [x] 2.6
- [x] 2.7
- [x] 2.8
- [x] 2.9
- [x] 2.10
- [x] 2.11
- [x] 2.12

## Verification

`make validate` green; `evidence/acceptance.md` records every scenario passing.
