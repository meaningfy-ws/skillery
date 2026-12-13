# Clarity gate: baseline plan-1 (it-10, before)

- **Gated:** `evidence/baseline/plan-1/design.md` + `tasks.md`; EPIC `evidence/baseline/epic-1.md` (SMALL).
- **Method:** full gate as written in `skills/clarity-gate/SKILL.md` and
  `skills/clarity-gate/references/clarity-gate-checklist.md` (13 items, minimums by appetite, rubric).
- **Result:** **7.8 / 10, FAIL** (band "7 to under 8.8": revise and re-score).

## Minimums (SMALL) and budget

| Check | Minimum | Found | Verdict |
|---|---|---|---|
| Anti-pattern rows | 3 | 3 (`design.md` Anti-patterns) | pass |
| Error-matrix rows | 3 | 3 | pass on count; each row lacks the fallback the checklist requires (G-6) |
| Worked examples | 1 | 1 (`Algorithm / approach`) | pass |
| `design.md` bytes | ≤ 8192 | 3200 | pass |

## Checklist (13 items)

| # | Item | Verdict | Note |
|---|---|---|---|
| 1 | Actionable | partial | INV-1 test "one scenario each" decides nothing (G-4); `replace` with a mismatched id undecided (G-1) |
| 2 | Current | pass | |
| 3 | Single source | partial | `tasks.md` Roadmap repeats the task list (G-10) |
| 4 | Decision, not wish | pass | |
| 5 | Prompt-ready | partial | task 1.3 "adapter tests on a double" and "the existing store and index clients" cannot be briefed without guessing (G-8) |
| 6 | No future state | pass | |
| 7 | No fluff | pass | |
| 8 | Type identified | pass | both files declare their EPIC |
| 9 | Anti-patterns placed | pass | in the PLAN only |
| 10 | Test cases placed | fail | no Gherkin scenarios and no task writes the INV-1 scenarios (G-4) |
| 11 | Error handling placed | pass | in the PLAN only |
| 12 | Deep links | partial | every task has a `design.md#d-n` anchor; "existing clients", DEC-n and D-4 references carry no path or anchor (G-9) |
| 13 | No duplication | pass | EPIC does not copy the PLAN |

## Rubric

| Criterion | Weight | Score | Weighted | Main reason |
|---|---|---|---|---|
| Actionability | 0.25 | 8.0 | 2.00 | G-1, G-4 |
| Specificity | 0.20 | 8.0 | 1.60 | G-7, G-8 |
| Consistency | 0.15 | 7.5 | 1.125 | G-3, G-5, G-10 |
| Structure | 0.15 | 8.5 | 1.275 | tables throughout; error matrix lacks the fallback column (G-6) |
| Disambiguation | 0.15 | 6.5 | 0.975 | G-1, G-2, G-3, G-5, G-6 (cases not MECE) |
| Reference clarity | 0.10 | 8.0 | 0.80 | G-9 |
| **Total** | | | **7.775 → 7.8** | **fail** |

## Gaps

- **G-1 `replace` with a different id (hidden assumption, critical).** `replace("e1", entity)` gets `e1`,
  then writes `put(entity)` and `index(entity.entity_id, …)` (`design.md` Algorithm). When
  `entity.entity_id != "e1"`, it creates or overwrites another entity and leaves `e1` unchanged. No
  decision, error row or test covers it. Fix: decide (reject with an error, or force `entity_id`) and
  add an error-matrix row and a test.
- **G-2 `create` on an existing id.** `put` is an upsert (D-4), so `create` silently overwrites an
  existing entity. Not in the error matrix; not decided. Fix: decide reject or overwrite, add the row.
- **G-3 INV-1 is broken by design and the table hides it.** After a failed index write (error row 3),
  the store holds the new label and the index the old one until the caller retries; if the caller
  never retries, INV-1 is broken for good. "Write paths that can break it" lists rename and replace
  but omits `create` and the index-failure path; the Example column shows only a holding case, no
  breaking case. Fix: state the invariant as eventual (or add compensation), list every write path,
  give a breaking example.
- **G-4 INV-1 has no executable test.** Test column says "one scenario each"; no scenario is named and
  no task in `tasks.md` writes it (only 2.3 tests the retry). No Gherkin scenarios exist for the PLAN.
  Fix: name the scenarios and add a task with a `design.md` anchor.
- **G-5 Concurrent writes not addressed.** Two `rename` calls on one id can interleave (store gets B,
  index gets A), breaking INV-1; D-4 "repeats both writes with the same result" holds only without a
  concurrent writer. Fix: state the concurrency assumption (single writer, or last-writer rule) as a
  decision, or put it in no-gos.
- **G-6 Error matrix incomplete.** No row for a document-store write failure (`put` raises), and no row
  names a fallback (checklist: failure, detection, response, fallback). Fix: add the `put` failure row
  and a fallback column.
- **G-7 Error types undefined.** `EntityNotFound` and `IndexUnavailable` appear in D-3 and the matrix
  but no decision says where they are defined or which adapter raises `IndexUnavailable` (D-2 lists
  only `put`, `get`, `index`). `ValidationError` is not tied to Pydantic or to a module. Fix: name each
  type and its module.
- **G-8 Unnamed dependencies.** D-2 and task 1.3 wrap "the existing store and index clients" and test
  "on a double" without naming the clients, their modules or the double. Fix: name them with paths.
- **G-9 References without anchors.** DEC-1..3 are cited without `epic-1.md#…` anchors; the error
  matrix and Risks cite "D-4" without `#d-4`; the EPIC header is a path only. Fix: deep links.
- **G-10 Validation point and duplicate list.** D-1 makes `Label` a Pydantic `constr`, so validation runs
  wherever an `Entity` is built (including in adapters on `get`), while DEC-3 and the first
  anti-pattern say "once, in the service"; for `replace` the label is already validated by the time
  the service sees it. Also the Roadmap in `tasks.md` restates the task list. Fix: state where
  validation actually runs; drop or point the Roadmap.

## Not done

Nothing edited outside this file; nothing committed. `make check-architecture` (named in
`tasks.md` Verification) was not checked for existence.
