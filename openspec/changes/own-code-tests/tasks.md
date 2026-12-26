> Derives from: the EPIC `own-code-tests` in `proposal.md`; the design is `design.md`

One pull request per stage, stages in order; delivery starts once `own-code-gate` is archived. `EV`
is `openspec/changes/own-code-tests/evidence`. `QA` is D-2: delete the task's rule codes from its
files' keys in `ruff.toml`, fix, `make format`, commit both. "Its files" are the test files whose
key holds one of the task's codes in `EV/baseline.md`, less the four of D-6; `ruff.toml` comes beside
them (D-3). Every cleaning task takes the counts of D-4 before and after, runs `python -m pytest
<its files> -q -rs`, and writes each code it keeps to `EV/compare-<stage>.md` with file and reason
(D-6). Before each stage's pull request the lead writes the suite row of D-4 there. Impact: none
run at planning (RISK-7); only test code changes. The riskiest task is 2.2.

## 1. Stage 1: the gate confirmed, the composite assertions split

- [x] 1.1 Confirm the assumptions and write the baseline · D-1 · DEC-1
  Files: `EV/baseline.md`
  Steps: 1. Write for A-1 to A-6 "holds" or "fails" with the command and its output; for A-3 delete
  one code from one key in the working tree, run `make check-own-code`, then put the code back. 2. Write
  one row per test file with a key: the file and its codes; then the number of files per code.
  3. On a failed assumption: stop, log it in `EV/decisions-log.md`, return the PLAN to the planner.
  Reuses: the root `ruff.toml` and `make check-own-code` of `own-code-gate`; no script.
  Keep: no other file changes. Done when: each assumption has a verdict and each key a row.
- [x] 1.2 Split the composite assertions with Ruff's fix · D-2 · D-4 · D-5 · DEC-1 · DEC-4
  Files: the test files with `PT018` (106 at planning), `ruff.toml`
  Steps: 1. Take the counts. 2. Delete `PT018` from the files' keys. 3. Run the command of D-5's
  row `PT018` until it fixes nothing. 4. Restore `PT018` in the key of each file that still has one (1.3
  takes them). 5. Take the counts again and apply the error matrix to a file that differs.
  Reuses: Ruff's own fix for `PT018`; the trial of `inputs/qa.md`.
  Keep: INV-1; no edit by hand; no other rule fixed. Done when: no file's clause count fell, the
  test counts are equal, the files' tests pass and `make check-own-code` is green.
- [x] 1.3 Split by hand the composite assertions Ruff left · D-2 · D-4 · D-5 · DEC-1 · DEC-4
  Files: the test files that still list `PT018` (32 at planning), `ruff.toml`, `CHANGELOG.md`
  Steps: 1. `QA` for `PT018`, by hand as D-5's row `PT018` says. 2. Add one changelog line for the stage.
  Reuses: none.
  Keep: INV-1; each message on the clause it describes. Done when: no key of a file of this task
  holds `PT018` but those `EV/compare-1.md` names, the counts hold and `make validate` is green.

## 2. Stage 2: the environment reads

- [x] 2.1 Add `tests/config_resolver.py` · D-7 · DEC-3 · small 3
  Files: `tests/config_resolver.py`, `tests/test_tests_config_resolver.py`
  Steps: 1. Write the two tests of INV-2's create path. 2. Write `environment()`.
  Reuses: new, because the gate's settings exempt only a file of this name from `TID251` (A-4) and
  `tests/` has no module that reads the environment for others.
  Keep: one function; no caching, class or default. Done when: both tests pass and `ruff check` on
  the two files, which enter no list, reports nothing.
- [x] 2.2 Route the tests' environment reads · D-2 · D-5 · D-6 · DEC-3
  Files: the test files with `TID251` (26 at planning, without the four of D-6), `ruff.toml`, `CHANGELOG.md`
  Steps: 1. `QA` for `TID251`, by D-5's row `TID251`. 2. Add one changelog line for the stage.
  Reuses: `tests/config_resolver.py`.
  Keep: INV-2: the environment each child process receives; no assertion changes. Done when: no key
  of a file of this task holds `TID251` but those `EV/compare-2.md` names, the files' tests pass
  with none newly skipped, and `make validate` is green.

## 3. Stage 3: the other rules, and the close

- [x] 3.1 Apply Ruff's safe fixes · D-2 · D-5 · DEC-1
  Files: the test files with one of D-5's safe codes (43 at planning), `ruff.toml`
  Steps: `QA` for those codes, by D-5's row "The safe codes".
  Reuses: Ruff's own fixes.
  Keep: INV-1; a fixture import stays (3.2). Done when: no key of a file of this task holds one of
  those codes but those `EV/compare-3.md` names, the files' tests pass and `make check-own-code`
  is green.
- [x] 3.2 Remove the naming and redefinition findings · D-2 · D-5 · DEC-1
  Files: the test files with `F811`, `N812`, `N802`, `E741` or `E731` (18 at planning), `ruff.toml`
  Steps: 1. For each renamed fixture, find its importers with a text search of `tests/` for
  `import .*<old>`. 2. `QA` for those codes, by the rows of D-5 that name them.
  Reuses: `pytest.fixture(name=...)`.
  Keep: INV-1; no test function renamed. Done when: as 3.1, for these codes.
- [x] 3.3 Remove the remaining rules, one rule per commit · D-2 · D-5 · D-6 · DEC-1
  Files: the test files with any other code (47 at planning, 78 findings in 14 rules), `ruff.toml`
  Steps: per rule, `QA` by the row of D-5 that names it; a code no row names takes the row
  "Another code".
  Reuses: none.
  Keep: INV-1; RISK-6: no edit beyond the finding. Done when: as 3.1, for these codes.
- [ ] 3.4 Confirm the list and write the close · D-6 · DEC-1 · DEC-4 · small 0
  Files: `ruff.toml`, `CHANGELOG.md`, `EV/close.md`
  Steps: 1. List the keys of `ruff.toml` that name a file under `tests/`; delete a key a task left
  with no code. 2. Write `EV/close.md`: each row of the success measure of `proposal.md` with its
  figure and command, and each key that stays with rule and reason, from the three `EV/compare-*.md`.
  3. Add one changelog line for the stage.
  Reuses: `EV/baseline.md`, the comparison files.
  Keep: no key or code added. Done when: every key under `tests/` is named in `EV/close.md` and
  `make validate` is green; the acceptance demo follows `epic-delivery`.

## Verification

`make validate` green on each stage's head, D-4's rows equal per stage, each scenario of
`features/own-code-tests.feature` shown by the check it names, and the demo of the EPIC accepted.
