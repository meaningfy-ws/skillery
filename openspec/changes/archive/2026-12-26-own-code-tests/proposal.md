# EPIC: Take the existing test files off the Ruff list

**Parents:** seed `inputs/seeds/owner-split-decision.md`; the review `inputs/seeds/own-code-epics-review.md` (sections 3 and 6); `own-code-repository-tools` DEC-2 at commit 076e2187; `own-code-gate` DEC-3, DEC-4; answers `inputs/qa.md`
**Starts after:** `own-code-gate` archived
**Extends:** the list of `own-code-gate` (`[lint.per-file-ignores]` of the root `ruff.toml`); Ruff's own fix for `PT018`; the scaffold's exemption of `**/config_resolver.py`

## Why

The tests are what every later refactoring is proved against, and most of them fail the rules the
scaffold sets for other projects. Once `own-code-gate` is delivered, each failing test file sits on
its list, and a listed file can keep gaining findings of the rules it is listed for. Measured on
2026-12-25 (`inputs/qa.md`): 131 of the 164 test files in scope have 1,146 Ruff findings. 848 of them
are one rule, the composite assertion (`assert a and b`), which hides which half failed; 80 are
environment reads; 218 are spread over 26 rules.

It was stages 7 and 8 of `own-code-repository-tools`. The owner split it off on 2026-12-25 because it
shares no product file with the cleaning of `tools/`, so the two can run side by side. It comes
before `own-code-shipped-scripts`, which refactors against these tests.

## Appetite

**MEDIUM**: one concern, the test files meet the Ruff rules, applied mechanically to 131 files in 9
tasks, with one small helper module. No product file changes. A test deleted, a product file edited
or a rule relaxed would outgrow it and is a no-go.

## Kind

development

## Solution outline

1. Every listed test file is fixed and its key leaves the list in the same change (DEC-1).
2. The work goes by rule family, in three pull requests: the composite assertions, the environment
   reads, the other rules (DEC-2).
3. The tests read the environment through one helper module of their own (DEC-3).
4. Each change proves that no test was lost or weakened, by counts per file (DEC-4).

## Success measure

Measured with the gate's pinned Ruff on the commit that closes the EPIC. The baseline is the list
when `own-code-gate` is archived; the figures are findings of 2026-12-25 (`inputs/qa.md`) and the
first task replaces them by the list's keys.

| Measure | Baseline | At the close |
|---|---|---|
| Test files with a key on the Ruff list | 131 have findings | 0, but the files `evidence/close.md` names with rule and reason |
| Test functions per file | recorded before each task | equal |
| Asserted clauses per file | recorded before each task | not lower |
| Full suite: collected, passed, skipped | recorded on each stage's base | collected and passed not lower, skipped not higher |
| Files changed outside `tests/`, `ruff.toml`, `CHANGELOG.md` and this change's folder | none | none |

Must not be used to reach it: a `noqa`; a rule switched off; a wildcard or folder key; a test
deleted, skipped, marked as an expected failure or moved to another lane; an assertion dropped; a
product file edited; a new dependency.

## Demo

The owner searches `ruff.toml` for `tests/` and finds only the keys that `evidence/close.md` names.
They add `assert a and b` to a cleaned test file and see `make validate` name the file, the line and
`PT018`. They read the counts table of `evidence/close.md`.

## Key decisions

- **DEC-1** Without a finish line the cleaning has no end, and some findings have no fix that keeps a
  test as it is. Every test file with a key on the list is fixed and its key removed in the same
  change; a file whose finding cannot be removed inside the no-gos stays listed for that rule and is
  named with its reason. Because: the owner chose all test files, with nothing deleted, and accepted
  "0 but the named files" (`inputs/qa.md`). So: assertions are split, a test function is never
  removed or skipped, and the close lists each key that stays.
- **DEC-2** 131 files do not fit one reviewable change, and the old order (the tests of `tools/`
  first, then the others) repeats every edit in two halves. The work is cut by rule family, three
  pull requests: composite assertions, environment reads, the other rules. Because: one rule is one
  kind of edit, so a reviewer checks it by counts; the old reason for the halves, cleaning the tests
  of `tools/` beside `tools/`, left with the split; and it is 9 tasks where two halves need 13. So:
  a file with several rules is touched by more than one pull request and leaves the list in the
  last. Not: the two halves of `own-code-repository-tools` DEC-2; the owner chose the three
  pull requests (`inputs/closing-round.md`, Q2).
- **DEC-3** Ruff forbids `os.environ` outside a file named `config_resolver.py`, and 30 test files
  read it, mostly to build the environment of a child process. The module the owner accepted for
  this, `tools/config_resolver.py`, now belongs to `own-code-repository-tools`, which runs beside
  this EPIC. The tests get their own `tests/config_resolver.py` with one function, `environment()`.
  Because: it needs nothing from another EPIC; the gate's settings already exempt the file name; and
  tests of shipped scripts then do not import `tools`. So: every read becomes a call of
  `environment()`. Not: waiting for `own-code-repository-tools` to be archived, which puts this EPIC
  behind 38 tasks it shares no file with; the owner chose the tests' own module (Q1).
- **DEC-4** A split that drops a clause, or a rename that hides a test, weakens the suite and still
  passes. Each task compares, per file, the number of test functions (equal) and of asserted clauses
  (not lower) before and after, and each stage the suite's counts. Because: the counts are exact;
  the trial of the automatic split changed none; and no script has to be kept. So: a file whose
  count falls is reverted and split by hand.

## No-gos

- No file outside `tests/` changes, except `ruff.toml` (keys removed), `CHANGELOG.md` and this
  change's folder: no product file, no script under `skills/` or `tools/`.
- No test deleted, skipped, merged, weakened or moved to another lane; none of the audit's test cuts.
- No `noqa`, no rule switched off, no key added to the list, no other change to the gate.
- No data file under `tests/fixtures/` or `tests/scenarios/` is edited.
- Nothing about types: no annotation, no type check, no type list.
- No feature file edited and no executable scenario (`own-code-scenario-count`).
- No test file that another change adds after the gate is archived; it is that change's.

---

## What Changes

- `tests/`: the listed test files, by rule family; new `tests/config_resolver.py` with its test.
- `ruff.toml`: the keys of the cleaned test files removed.
- `CHANGELOG.md`: one line per pull request.
- `evidence/`: the baseline, the counts per stage and the close.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement of a living spec changes. That a file off the list stays clean is the
requirement `own-code-gate` adds to `quality-checks`. The change sets `skip_specs: true`.

## Impact

- An open pull request that edits a test file rebases after a stage merges; the automatic split is
  run again on the conflict (RISK-4).
- `own-code-repository-tools` runs beside this EPIC and removes its own keys from `ruff.toml`:
  different lines; the second to land rebases.
- For the PLAN's Risks: RISK-1 to RISK-3 of `inputs/qa.md`.
