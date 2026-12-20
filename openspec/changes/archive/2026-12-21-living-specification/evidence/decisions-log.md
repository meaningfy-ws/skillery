# Decisions log: living-specification

- 2026-12-20, PLAN revision after the cross-check of the five single-source EPICs. Each resolution is a main session default, shown to the owner; none is the owner's answer.
  - F7: INV-1 (`design.md`, Invariants) and task 1.5's grep (`tasks.md`) now cover only `SKILL.md` and `references/` files, because `source-changes` adds `check_fit.py` holding the literal `ride-along`.
  - F11c: the stage 2 roadmap line drops the rebase on `architecture-records` or `use-case-requirements`; both start after this EPIC is archived.
- 2026-12-20, PLAN revision after independent gate run 3 (8.85): six gaps and one minor fixed, re-scored inline 9.0 (`evidence/clarity-gate.md`). RISK-4 and RISK-5 stay open for the owner's closing round, each with its recommendation.
- 2026-12-20, owner's answer on RISK-4 and RISK-5 ("yes, accept your recommendations"): RISK-4, the archive waits for the trial run in a real shaping session; RISK-5, accepted.

## Delivery decisions

- 2026-12-20 · D-1 · served_by edit in UC-W19 (needed by use_case_coverage, no task listed it); undo: revert that edit
- 2026-12-21 · D-2 · the owner's own merge of close PR #775 is taken as accept; docs stage: none owed (`evidence/docs-owed.md`); the archive stays a stop for the owner until the trial run; undo: not applicable
- 2026-12-21 · D-3 · after trial run 1 failed on a stale plugin copy: one fix cycle and one rerun, then stop; undo: not applicable
- 2026-12-21 · D-4 · the owner said (item 146) to solve the trial automatically; the archive goes on scenario 1 passing (run 2, issue #765); scenario 2 (read-back) is not exercised, its precondition needs the owner reading a derived artefact, and stays an owner todo for the first architect session; undo: reopen the todo in tasks.md Open todos
