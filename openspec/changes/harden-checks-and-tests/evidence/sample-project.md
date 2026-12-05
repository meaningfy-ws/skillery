# Proof 3: the import-contract check on a sample project (IT-06)

Task 3.8, DEC-15 proof 3, D-13. Sample project chosen by the owner on 2026-12-05 (Q-22, D-68):
`mapping-suite-sdk` at `1c3c869` (develop, 2026-11-08), in a throwaway local worktree. Nothing
was committed or pushed in that repository; the worktree was removed afterwards.

Set-up in the worktree only: `scripts/quality/check_contracts.py` copied from this branch, and the
`check-architecture` recipe changed to the template's two steps, with import-linter at the
template's pin (the project uses Poetry; `uvx` stood in for its environment):

```make
check-architecture:
	@ PYTHONPATH=. uvx --from import-linter==2.16 lint-imports --config .importlinter
	@ python3 scripts/quality/check_contracts.py .importlinter
```

## Failing run

`make check-architecture`, exit 2. `lint-imports` 2.16 stops first:

```text
Module 'mapping_suite_sdk.core.entrypoints' does not exist.
make: *** [Makefile:58: check-architecture] Error 1
```

The project's lock pins import-linter 2.9, which keeps all 9 contracts on the same file; 2.16
refuses a contract that names a module that does not exist (finding for step 4). The new check
alone, `python3 scripts/quality/check_contracts.py .importlinter`, exit 1:

```text
.importlinter:1: mapping_suite_sdk: no layers contract is exhaustive over the root package
.importlinter:16: mapping_suite_sdk.core.models.* -> mapping_suite_sdk: no decision comment on the line above
.importlinter:110: mapping_suite_sdk.core.adapters.tracer -> opentelemetry: no decision comment on the line above
.importlinter:111: mapping_suite_sdk.tools.entrypoints.cli -> typer: no decision comment on the line above
.importlinter:112: mapping_suite_sdk.tools.entrypoints.cli.** -> typer: no decision comment on the line above
```

## Passing run

The adoption steps of D-13, applied in the worktree:

1. The stale `mapping_suite_sdk.core.entrypoints` removed from contract 1.
2. An exhaustive `layers` contract over the root package listing every top-level module as
   non-independent siblings (`tools : mapping_suite : mapping_package_v1 : mapping_package_v2 :
   mapping_package_v3 : core : config`). It is a probe, not a layering the project decided:
   `core` imports the version packages, so the real order is the project's to decide.
3. A comment line above each of the four ignored imports, with the placeholder id `D-0` marked
   as a probe; the project has no recorded decision for them.

`make check-architecture`, exit 0:

```text
Every top-level module is listed KEPT
Core models must not depend on adapters or entrypoints KEPT
...
Only the tracer and the CLI import an optional library at module level KEPT (5 ignored imports)
Contracts: 10 kept, 0 broken.
```

## What it shows

- The check finds, on a real project, both things it exists for: no exhaustive root contract, and
  ignored imports with no decision behind them.
- Adoption is one PR of three edits; the decision comments need real decisions, which is the
  point of the check.
- Raising import-linter from 2.9 to 2.16 surfaced a stale module name in the project's own
  contract. The adoption section should say to fix those first.
