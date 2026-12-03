## Why

Stage 1 of `harden-checks-and-tests` put the checks in place (PR #246: `quality/`, Ruff, Semgrep, ls-lint, checkmake), but the catalogue they enforce still did not say which check covers which rule. A reader could not tell whether a rule is enforced by a tool or left to review. This PR is the rest of stage 1, the prose side, in the order of design D-62.

## What

- `cosmic-python`:
  - every row of the four catalogue tables and all 21 testing-checklist items now carries a *Checked by* value: Ruff codes, a Semgrep rule, import-linter, ls-lint, a `make` target, or "review only, because …" (design D-3, D-42, D-43);
  - new anti-pattern `AP-SPARQL-FROM-STRINGS`, checked by Semgrep `mfy-sparql-built-from-strings`;
  - the additions (3,373 bytes) took the skill's 1,954 free bytes plus a cut of 1,419 bytes inside the skill (D-47, D-61). No house rule or rule meaning was dropped once the review's F-2 and F-3 were fixed (D-65). Figures are in `evidence/budget-1-12.md`. Stage 2's task 2.5 needs its own cut.
- `tests/test_quality.py`: a collector fails any catalogue entry or checklist item without a value. TC-04 and TC-05 are switched on, so each value parses and cross-checks against the rule files, the Ruff selection and the `make` targets.
- `test-strategy`: the software `VER` gap row for this EPIC becomes `CHK-150` (Ruff selection), `CHK-151` (Semgrep rules) and `CHK-152` (ls-lint and checkmake).
- `CHANGELOG.md`: an *Added* entry.
- Task 1.16 was mostly met already (D-64): `quality/README.md` and the README row are complete, and #215 was closed on 2026-11-15 with its comment.
- `meaningfy-code-review` is not edited (DEC-17).

## How it was tested

- `tests/test_quality.py`: red first (3 failed: the live parse cases and the cross-check on empty values), then green (139 passed).
- Full gates, final run (T3) on `65899e3` after the fix pass: `make validate`, exit 0; pytest 1714 passed, 25 skipped, 7 deselected (112 s). `openspec validate harden-checks-and-tests --strict`: valid. First run on `a4042b4`: the same counts.
- Merge: by the developer's grant for this stage, with `--admin` without waiting for CI (design D-63).

## Results

```text
result: stage=1 role=reviewer lens=L1+L2 findings=5 accepted=3
result: stage=1 role=reviewer lens=L3+L4+L5 findings=6 accepted=1
result: stage=1 role=checker verdict=pass findings=2 accepted=2
```

- Accepted (design D-65), each re-labelled Critical with its reason:
  - F-1: the `CHK-152` owner (raised by both runs). Lead-fixed.
  - F-2: the hand-over table the house standard requires. Fixed by a fixer.
  - F-3: the log-context rule's meaning. Fixed by the same fixer.
  - The gates on the head, met by T3.
- The checker's two items were records, now in D-65: the floor count, and the removed *The report* pointer listed under the floor.
- Under the floor: seven, one line each in D-65.

`tester: no`: the PLAN has no `## Invariants` row for this stage, and its only code is a test collector that TC-04 and TC-05 exercise (D-63).

## Trace

Refs: harden-checks-and-tests tasks 1.7, 1.12, 1.14, 1.16; D-3, D-42, D-43, D-47, D-52, D-61, D-63, D-64
