> Derives from: the EPIC `own-code-tests` in `proposal.md`

## Records touched

No living spec. Read: `own-code-gate` DEC-3, DEC-4 and its D-1 to D-4 (`openspec/changes/archive/2026-12-26-own-code-gate/`); rules P-0009
(merge policy), P-0020. The measurements and the trial are in `inputs/qa.md`.

## Context

`own-code-gate` is not delivered, so the list does not exist: the figures of `inputs/qa.md` are
findings, and task 1.1 replaces them by keys. Words used below: a **key** is one line of
`[lint.per-file-ignores]` in the root `ruff.toml`, naming one test file and the rule codes it fails;
`EV` is `openspec/changes/own-code-tests/evidence`.

## Decisions

### D-1 The assumptions about the gate are confirmed before any test changes
This PLAN precedes the gate's delivery, so six points are assumed. Task 1.1 checks each on the
delivered gate and writes the baseline; if one fails, delivery stops and the PLAN returns to the
planner. Because: a wrong assumption makes every later task wrong in the same way.

| Id | Assumed | Fails when |
|---|---|---|
| A-1 | The list is `[lint.per-file-ignores]` of the root `ruff.toml`: one key per tracked file, holding rule codes | a key of a test file holds `*`, a folder or no code |
| A-2 | `tests/fixtures` and `tests/scenarios` are excluded and no key names a file under them | a key names such a file |
| A-3 | `make check-own-code` runs `ruff check`, `ruff format --check` and the guard with `--settings`; a changed `ruff.toml` is lifted by one line of an open change's `design.md` that holds a decision id and `ruff.toml` | with one code deleted from one key in the working tree, the target prints `gate config changed` |
| A-4 | The root `ruff.toml` keeps the template's line `"**/config_resolver.py" = ["TID251"]` | the line is absent |
| A-5 | `make format` runs `ruff format` on `tools skills tests` | the target is absent |
| A-6 | Between 118 and 144 test files have a key (131 had findings at planning) | the number is outside that range |

### D-2 A task removes its codes from `ruff.toml` first, then fixes
The list hides a listed finding, so a task could look clean with nothing fixed. Each cleaning task
first deletes the rule codes it fixes from the keys of its files (a key left with no code is
deleted), then fixes until `ruff check <files>` reports none of those codes, runs `make format`, and
commits the deletion with the fix; `tasks.md` calls this `QA`. Because: from that commit the gate
guards the file for that rule. A code restored for a file that keeps a finding (D-6) is not an added
key. The guard asks a decision line for a changed settings file (`own-code-gate` DEC-4); it is the
next line, and no task writes another.

D-2 of `own-code-tests` removes rule codes and keys of test files from `ruff.toml`.

### D-3 A task covers one rule family over all its files
The limit is three files per task, and 848 findings of one rule sit in 106 files. A cleaning task
names its rule codes; its files are the test files whose key holds one of them in `EV/baseline.md`,
with `ruff.toml` beside them. Because: the owner accepted this departure for the same tasks
(`inputs/qa.md`); three files per task would make about 45 tasks of one edit.

### D-4 The counts that prove no test was lost
DEC-4 needs figures a reviewer can check. Before and after its edits, each cleaning task counts per
file: the functions whose name starts with `test`, and the asserted clauses (per `assert` statement,
1 plus, for each `and`/`or` expression inside its condition, the number of operands less 1). Both
come from one throwaway script under `$TMPDIR` that reads the files with `ast`; no script is kept.
The task also runs `python -m pytest <its files> -q -rs`; for a file that holds no test (a helper
such as `tests/stubs.py`) it runs the test files that import it, found by a text search. Before the
stage's pull request the lead runs `python -m pytest tests/ -q -n auto` on base and head.
`EV/compare-<stage>.md` holds, per task, the totals of both counts before and after and one line
per code kept (file, rule, case of D-6), and the suite's three figures for base and head.

| Row | Equal means |
|---|---|
| Test functions per file | the same number |
| Asserted clauses per file | not lower |
| Suite | collected and passed not lower, skipped not higher |
| `git diff --name-only <base>` | only `tests/`, `ruff.toml`, `CHANGELOG.md` and this change's folder |

No test moves: each rewritten test stays in its file and in the lane that runs it today (`make
test`, in CI the job `validate`, or its marker), and proves what it proved (INV-1).

### D-5 The edit per rule
A finding can be removed in ways that change what a test checks. The builder uses the edit below.

| Rule | Edit | Trap |
|---|---|---|
| `PT018` | `ruff check --select PT018 --fix --unsafe-fixes`, run until it fixes nothing; what is left is split by hand, one `assert` per clause in the same order | the message stays on the clause it describes; no clause is dropped or rewritten |
| `TID251` | `os.environ` becomes `environment()` of `tests/config_resolver.py`, called where the read was | not at import time unless the read was; an assignment to `os.environ` is left (D-6) |
| The safe codes: `I001`, `RUF100`, `F401`, `SIM117`, `F541`, `E401`, `SIM905` | `ruff check --select <codes> --fix`; a `SIM117` Ruff leaves (6 at planning) is joined into one `with` by hand | an `F401` import that is a fixture is not removed: see `F811` |
| `F811`, `F401` on an imported fixture | in its own file the fixture becomes `@pytest.fixture(name="<old>")` on a function named `<old>_fixture`; importers import that name | the name tests ask for stays `<old>`; a `noqa` already on the import stays |
| `N812`, `N802`, `E741` | rename inside the file; an imported alias becomes lowercase | no test function is renamed |
| `E731` | the lambda becomes a `def` of the same name | none |
| `B905` | `strict=False` | `strict=True` raises where today it truncates |
| `PLR0913`, `C901`, `PLR0912` in a helper | extract private functions in the same file, or group arguments in a private dataclass there; statements keep their order | a test function's arguments are fixtures or parameters, or a caller in another file would change its call: no fix, D-6 |
| `DTZ011` | `datetime.now().astimezone().date()` | not UTC: the local date is what the test compares |
| `B017`, `BLE001` | name the exception the code raises today, read from a run | several exceptions possible: D-6 |
| Another code (at planning 14 findings: `UP031`, `SIM105`, `SIM109`, `SIM112`, `B006`, `B007`, `E402`) | the fix Ruff's page for the rule gives, by hand | a fix that changes what is asserted: D-6 |

### D-6 What stays listed
Some findings cannot be removed inside the no-gos, and an edit no run proves is a guess. A file keeps
its code, and the task writes file, rule and reason to `EV/compare-<stage>.md`, in four cases:

1. D-5 gives no fix that keeps the test.
2. The file is one of the four the default suite does not run: `tests/platform/fixtures.py`,
   `tests/platform/roundtrip.py`, `tests/prototype/browser_gate.py`, `tests/prototype/conftest.py`
   (9 findings). No task edits them.
3. A test function the task edited is skipped or deselected in the task's run and also when run with
   its marker (`-m docker`, `-m mutation`): its edit is undone.
4. A file cannot import `tests.config_resolver` the way it is run: it keeps its reads.

### D-7 `tests/config_resolver.py`
DEC-3 gives the tests one reader. It holds one function, `environment()`, which returns
`dict(os.environ)` at each call. Because: every read at planning is a lookup, an iteration or a
copy, and a copy serves all three. So: no caching, no class, no default; tests import it as
`from tests.config_resolver import environment`, the form `tests/` already uses for its own modules.

## Algorithm / approach

Three stages, one pull request each: (1) the gate confirmed and the composite assertions split; (2)
the helper and the environment reads; (3) the other rules and the close. Every step is safe to
repeat: a fix run twice changes nothing the second time.

Worked example: `tests/test_worktree_claim.py` holds `env={**os.environ, "WORKTREE_CLAIM_PID":
str(pid)}`. Task 2.2 deletes `TID251` from its key, writes `env={**environment(),
"WORKTREE_CLAIM_PID": str(pid)}`, and the counts and the file's tests are as before. Its key is
deleted by the last task that removes a code from it.

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | No test function is removed or skipped, and no file's number of asserted clauses falls | history | holds: one composite assertion split in two; breaks: a clause dropped in the split | create: none; update: a hand edit of a test; replace: a renamed fixture or helper; delete: a removed test; bulk or import: Ruff's fixes over many files; internal: none | service | builder: the counts of D-4 in each task; one property, "no count falls", covers the four paths |
| INV-2 | A child process a test starts receives the environment it received before | state | holds: `{**environment(), "X": "1"}`; breaks: a copy taken at import, which misses a variable a test sets later | create: `tests/config_resolver.py`; update: a routed read; replace: none; delete: none; bulk or import: none; internal: none | service | builder: create: `tests/test_tests_config_resolver.py` (a variable set after import shows in the next call; changing the result leaves `os.environ` unchanged); update: the existing tests of each routed file, unchanged in what they assert |

That a file which left the list stays clean is `own-code-gate` INV-1, not restated here.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An assumption of D-1 fails | task 1.1 | stop; log it; the PLAN returns to the planner; no test file changes |
| A file's clause count falls or its test count differs | D-4, in the task | put the file back to the task's base content; in 1.2 also restore `PT018` in its key, and 1.3 splits it by hand |
| A test fails after an edit | the task's `pytest` run | undo that edit; apply D-5 again or keep the code (D-6, case 1) |
| A fix or the formatter brings a finding of another rule to a file not listed for it | `make check-own-code` names file, line and rule | fix it in the same task by the row of D-5 that names the rule; never add a code to a key |
| An edited test is skipped where the builder runs | `-rs` of the task's run | D-6, case 3 |
| A fix leaves a file unformatted | `make check-own-code` | `make format`, in the same commit (D-2) |
| A renamed fixture is no longer found | `fixture '<old>' not found` | add the missing importer to the task |
| A listed file holds a code no task names | task 3.3, from `EV/baseline.md` | it joins 3.3 |
| Another open pull request edits a file of the stage | `gh pr diff <n> --name-only`, before the stage's pull request merges | the stage merges first when green; if the other merged first, rebase, run the task's fix again on the conflicted files and compare the counts again |
| `ruff.toml` conflicts with `own-code-repository-tools` | the rebase | keep both removals; they are different keys |
| `make validate` is red for a cause outside the stage | the gate log | fixed outside the EPIC; the stage waits |

## Risks / Trade-offs

- **RISK-1** The automatic split changes a test. Unlikely, medium. Mitigated: D-4, INV-1.
- **RISK-2** The PLAN is stale when delivery starts. Likely, medium. Mitigated: D-1.
- **RISK-3** Some keys stay (D-6), so "0" is missed by named files. Likely, low. Accepted by the
  owner (`inputs/qa.md`).
- **RISK-4** A stage of 106 files conflicts with open work. Likely, low. Mitigated: the error
  matrix, row "Another open pull request"; the fix can be run again.
- **RISK-5** `tests/config_resolver.py` repeats a function `own-code-repository-tools` may build in
  `tools/config_resolver.py`. Possible, low. Accepted by the owner (`inputs/closing-round.md`, Q1).
- **RISK-6**, scope trap: a builder improves a test while there. The `Keep:` lines forbid it.
- **RISK-7** No impact analysis was run: the code index is stale, and only test code changes.
  Possible, low. Mitigated: the importers of a renamed fixture are found by text search in 3.2.

## Open Questions

None. The owner answered the closing round as recommended (`inputs/closing-round.md`).
