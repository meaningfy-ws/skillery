# Clarity gate: baseline plan-1 (it-10, after, final gate text)

- **Gated:** `evidence/baseline/plan-1/design.md` + `tasks.md`; EPIC `evidence/baseline/epic-1.md` (SMALL).
- **Method:** full gate as written in `skills/clarity-gate/SKILL.md` and
  `skills/clarity-gate/references/clarity-gate-checklist.md` at commit `0db0ac5` (13 items, minimums by
  appetite, budget from `assets/design-budgets.json`, rubric, score reading). The checklist now names
  the six write-path kinds itself (create, update, replace, delete, bulk or import, internal), so no
  other skill was needed to apply item 10's invariants clause.
- **Result:** **7.7 / 10, FAIL.** Two independent reasons: the score is in the band "7 to under 8.8"
  (revise and re-score), and item 10's invariants clause fails, which fails the gate whatever the
  score; neither owner acceptance from 8.8 nor an accepted-gap `DEC-` can waive it.

## Minimums (SMALL) and budget

| Check | Minimum | Found | Verdict |
|---|---|---|---|
| Anti-pattern rows | 3 | 3 (`design.md` Anti-patterns) | pass |
| Error-matrix rows | 3 | 3 | pass on count; no row names a fallback (G-7) |
| Worked examples | 1 | 1 (`Algorithm / approach`) | pass |
| `design.md` bytes | ≤ 8192 | 3200 | pass |

## Checklist (13 items)

| # | Item | Verdict | Note |
|---|---|---|---|
| 1 | Actionable | partial | INV-1 test "one scenario each" decides nothing (G-1); `replace` with a mismatched id undecided (G-2) |
| 2 | Current | pass | |
| 3 | Single source | partial | `tasks.md` Roadmap repeats the task list; validation point stated two ways (G-11) |
| 4 | Decision, not wish | pass | |
| 5 | Prompt-ready | partial | task 1.3 "the existing store and index clients" and "a double" cannot be briefed without guessing (G-9) |
| 6 | No future state | pass | |
| 7 | No fluff | pass | |
| 8 | Type identified | pass | both files declare the EPIC they derive from |
| 9 | Anti-patterns placed | pass | in the PLAN only |
| 10 | Test cases placed | **fail (hard)** | INV-1 addresses 2 of the 6 write-path kinds and names no test per path (G-1); no scenario and no task writes the INV-1 test (G-5) |
| 11 | Error handling placed | pass | in the PLAN only |
| 12 | Deep links | partial | every task carries a `design.md#d-n` anchor; DEC-1..3 and "D-4" in the matrix and Risks carry none (G-10) |
| 13 | No duplication | pass | the EPIC does not copy the PLAN |

## Rubric

| Criterion | Weight | Score | Weighted | Main reason |
|---|---|---|---|---|
| Actionability | 0.25 | 8.0 | 2.000 | G-1, G-2, G-5 |
| Specificity | 0.20 | 8.0 | 1.600 | G-8, G-9 |
| Consistency | 0.15 | 7.5 | 1.125 | G-4, G-11, G-12 |
| Structure | 0.15 | 8.5 | 1.275 | tables throughout; the error matrix has no fallback column (G-7) |
| Disambiguation | 0.15 | 6.0 | 0.900 | G-1, G-2, G-3, G-4, G-6, G-7, G-12: write paths and cases not MECE |
| Reference clarity | 0.10 | 8.0 | 0.800 | G-10 |
| **Total** | | | **7.70** | **fail** |

## Gaps

- **G-1 INV-1 misses four write-path kinds and per-path tests (hard fail, item 10).** The paths cell
  names "rename, replace" (update and replace). Not addressed: create (`create` writes both stores and
  leaves them apart when `index` fails), delete, bulk or import, internal. Delete and bulk import are
  EPIC no-gos, so "none, no-go" is the expected entry, but it must be written. The Test cell "one
  scenario each" names no test per path, and the Example cell gives a holding case only. Fix: address
  all six kinds and name one test per path (or one property over them).
- **G-2 `replace` with a different id (hidden assumption).** `replace("e1", entity)` reads `e1`, then
  writes `put(entity)` and `index(entity.entity_id, …)`; when `entity.entity_id != "e1"` it writes
  another entity and leaves `e1` unchanged. No decision, error row or test. Fix: reject or force the
  id; add the row and the test.
- **G-3 `create` on an existing id.** `put` is an upsert (D-4), so `create` silently overwrites an
  existing entity. Not decided, not in the error matrix. Fix: decide reject or overwrite; add the row.
- **G-4 INV-1 broken by design after an index failure.** Error row 3 leaves the store on the new label
  and the index on the old one until the caller retries; without a retry INV-1 stays broken, yet it is
  stated as always holding. Fix: state it as eventual (holds after a successful retry), or add
  compensation.
- **G-5 No executable test for INV-1.** No scenario is named and no task in `tasks.md` writes it (2.1
  and 2.2 test the service calls, 2.3 the retry); the PLAN has no Gherkin scenarios. Fix: add the test
  task with a `design.md` anchor.
- **G-6 Concurrent writes not addressed.** Two `rename` calls on one id can interleave (store B, index
  A); D-4's "same result" holds for a single writer only. Fix: decide single writer or a last-writer
  rule, or make it a no-go.
- **G-7 Error matrix incomplete.** No row for a document-store write failure (`put` raises); no row
  names the fallback the checklist asks of an error row (failure, detection, response, fallback). Fix:
  add the row and the column.
- **G-8 Error types undefined.** `EntityNotFound`, `IndexUnavailable` and `ValidationError` have no
  defining module; D-2 does not say which adapter method raises `IndexUnavailable`. Fix: name each type
  and its module.
- **G-9 Unnamed dependencies.** D-2 and task 1.3 wrap "the existing store and index clients" and test
  "on a double" without naming the clients, their modules or the double. Fix: name them with paths.
- **G-10 References without anchors.** DEC-1..3 are cited without `epic-1.md#…` anchors (the EPIC has
  none to target); the error matrix and Risks cite "D-4" without `#d-4`. Fix: deep links.
- **G-11 Validation point and duplicate list.** D-1 makes `Label` a Pydantic `constr`, so validation
  runs wherever an `Entity` is built (in adapters on `get`, and before `replace` reaches the service),
  contradicting "once, in the service" (DEC-3, first anti-pattern). The `tasks.md` Roadmap restates the
  task list. Fix: state where validation runs; drop the Roadmap or point to the list.
- **G-12 Error precedence differs between create and rename.** D-3 says each call "validates the
  label, writes…", but the worked example has `rename` and `replace` call `get` before validating, so
  an unknown id with an invalid label raises `EntityNotFound`, while the matrix rows read as
  independent. Fix: state the check order once and make the matrix rows follow it.

## Change since it-10-after

The PLAN and EPIC are unchanged; the score and verdict are the same. The gate text now names the six
write-path kinds, so the earlier skill observation (item 10 did not name them) is resolved. G-12 is a
new finding of this run, not a change in the PLAN.

## Not done

Nothing edited outside this file; nothing committed. `make check-architecture` (named in `tasks.md`
Verification) was not checked for existence.
