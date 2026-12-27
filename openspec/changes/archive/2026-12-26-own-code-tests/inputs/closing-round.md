# Closing decision round: own-code-tests

> Secondary input, not groomed. For the owner. The PLAN (`design.md`, `tasks.md`: 3 stages, 9 tasks)
> passed the gate (`evidence/clarity-gate.md`); no gap is open. The repository names its merge
> policy (P-0009) and the PLAN adds no library, so neither is asked. The PLAN is written on the
> recommendations below; another answer changes the lines named under it. After this round,
> delivery asks only on a scope change or a breaking public interface.

Answer with the option letter per question; "all as recommended" accepts every recommendation.

**Answered 2026-12-25, by the owner through the coordinator: every question takes its recommended
option. Q1 A, Q2 A, Q3 A, Q4 A, Q5 A.**

## Q1 Which module do the tests read the environment through? (DEC-3, D-7, RISK-5)

You accepted a small module for environment reads over "stay listed" and "drop the rule". It was
`tools/config_resolver.py`, which now belongs to `own-code-repository-tools`. 30 test files read
`os.environ` (80 findings), mostly to build the environment of a child process.

- **A (recommended)** The tests get `tests/config_resolver.py` with one function, `environment()`.
  This EPIC then needs only the gate and runs beside the cleaning of `tools/`. Cost: if
  `own-code-repository-tools` builds its module, the same three-line function exists twice.
- **B** The tests use `tools/config_resolver.py`. This EPIC then starts after
  `own-code-repository-tools` is archived, behind its 38 tasks. Changes: `Starts after:`, DEC-3,
  D-7, tasks 2.1 and 2.2.
- **C** The 30 files stay listed for `TID251`; stage 2 is dropped. "0 on the list" is missed by 30
  files for good.

## Q2 Three pull requests by rule, not two by file group (DEC-2)

You accepted "all test files, the tests of `tools/` first". That order served the cleaning of
`tools/`, which is now another EPIC.

- **A (recommended)** By rule family: composite assertions, environment reads, the other rules. 9
  tasks; the first pull request changes 106 files with one kind of edit, checked by counts.
- **B** The old order: the tests that name `tools/` (54 files), then the others (77). Each rule task
  exists twice: 13 tasks. Changes: DEC-2 and `tasks.md`.

## Q3 Files that stay listed (D-6, RISK-3)

You accepted "0 but the named files". Named here beyond what you saw: the four files the default
suite does not run (`tests/platform/fixtures.py`, `tests/platform/roundtrip.py`,
`tests/prototype/browser_gate.py`, `tests/prototype/conftest.py`, 9 findings) are not edited,
because no run on a builder's machine proves an edit to them; and an edit to a test that is skipped
where the builder runs is undone.

- **A (recommended)** Accept; each such file is named in `evidence/close.md` with its reason.
- **B** Clean them too, proved by a run with Docker and a browser. Changes: D-6 and one more task.

## Q4 The risks to accept

RISK-1 the automatic split changes a test (mitigated: counts per file; a trial changed none).
RISK-2 the PLAN is stale when delivery starts (mitigated: task 1.1 checks six assumptions and stops).
RISK-4 a pull request of 106 files conflicts with open work (mitigated: the fix can be run again).
RISK-6 a builder improves a test while there (mitigated: the tasks forbid it).
RISK-7 no impact analysis at planning (mitigated: only test code changes; importers by text search).

- **A (recommended)** Accept all five as mitigated.
- **B** Name the risk you do not accept, and what you want instead.

## Q5 Two departures from the method

(1) The PLAN was derived before `own-code-gate` is archived, as you asked for this session; the
method says to wait. (2) The change sets `skip_specs: true`: it changes no requirement of a living
spec, and the same line elsewhere marks a PLAN that waits.

- **A (recommended)** Accept as logged in `evidence/decisions-log.md`.
- **B** For (2): add one requirement to `quality-checks` on the tests' environment helper instead.
