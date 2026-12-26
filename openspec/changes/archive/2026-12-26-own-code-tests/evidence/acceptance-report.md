# Acceptance report: own-code-tests

Date 2026-12-26. Change: `openspec/changes/own-code-tests`. Written by the roadmap lead.

## 1. In short

The tests of this repository are now held to the same Ruff lint rules as the code we ship. Before,
132 test-file entries in `ruff.toml` excused test files from those rules, so a listed file could keep
gaining findings unseen. Now 18 entries remain, each with a rule and a reason in `evidence/close.md`.
Every other test file is clean, and `make validate` fails on a new finding in it. No test was lost
and no product file changed.

## 2. What was done

- Stage 1, composite assertions: `assert a and b` split so a failure names the half that failed.
  PR #1102. 836 of 848 split; the 12 in tests that no run here executes stay (see section 4).
- Stage 2, environment reads: tests read the environment through one helper,
  `tests/config_resolver.py`, with two tests of its own. PR #1106.
- Stage 3, the other rules and the close: Ruff's safe fixes, name clashes and lambdas, 12 further
  rules, and `evidence/close.md`. PR #1108.

## 3. How it was done

By rule family, one PR each, so a reviewer checks one kind of edit by counts. Each task counted test
functions and asserted clauses per file before and after; a file whose count fell was put back. A
test function was never removed, skipped or moved, and no `noqa` was added to reach the target.

## 4. Decisions to vet

- D-9, D-12: 12 composite assertions and 3 environment reads stay in tests that never run here
  (Windows-only, or `swipl`, `clingo`, `ls-lint` or Antora missing). An edit no run proves is a
  guess. Consequence: their keys stay. Recommendation: accept; revisit on a machine that runs them.
- D-15: `contextlib.suppress(Exception)` in `tests/test_quality_adversarial.py` is Ruff's own fix;
  the call raises nothing today. Recommendation: accept.
- D-16: 17 helpers in 14 test files clear `PLR0913` by taking optional arguments as `**kwargs` into
  a private dataclass; behaviour is equal by the counts, the signature is less clear.
  Recommendation: accept; issue #1103 holds the revert.
- D-17: stage 3 ran `ruff --fixable` in place of `--select` (`--select` would have deleted 14
  working `noqa` directives), and 12 rules went in one commit. Recommendation: accept.
- D-10: the generated `docs/development/roadmap.html` is in each stage diff, read as allowed.
  Recommendation: accept; reword the no-go if you prefer.

## 5. Demo and assessment

| Criterion | Seen | Result |
|---|---|---|
| Every `tests/` key in `ruff.toml` is named in `close.md` | 18 keys read with `tomllib`, none with a wildcard, all 18 in the table of `close.md` | pass |
| A composite assertion in a cleaned file is refused | `ruff check` on `tests/test_branch_tools.py` with `assert a and b` reports `PT018` at line 3 | pass |
| No product file changed | files of #1102, #1106, #1108 outside `tests/` and this change: `CHANGELOG.md`, `ruff.toml`, `docs/development/roadmap.html` only | pass |
| The owner reads the close (manual scenario) | `evidence/close.md` holds the counts and the keys | pass |

## 6. Measurements

| Measure | Target | Result | |
|---|---|---|---|
| Test files with a key on the list | 0, but those `close.md` names | 18 keys, all named (baseline 132) | pass |
| Test functions per file | equal | equal in every file; stage 3: 2444 / 2444 | pass |
| Asserted clauses per file | not lower | not lower; stage 3: 5122 / 5122 | pass |
| Collected and passed | not lower | stage 1: 6309 / 6241 (base the same); stage 2: 6316 / 6254 (base 6314 / 6252); stage 3 head: 6280 passed, develop merged in | pass |
| Skipped | not higher | 45, 39, 39 against bases 45, 39, 39 | pass |
| Files outside `tests/`, `ruff.toml`, `CHANGELOG.md` and the change | none | only the generated roadmap page (D-10) | pass |

## 7. Left open

Some of the 18 keys could go on a machine with Docker, Windows, `swipl`, `clingo`, `ls-lint` and
Antora. No issue is opened for them. The Minor review findings of stages 1 to 3 are in issue #1103.

## 8. Your answer

Every criterion reads pass, so the owner's standing instruction of 2026-12-20 ("accept all")
applies and the lead accepts: see `acceptance.md`. To object, reply
`reject own-code-tests: <what is wrong>`.
