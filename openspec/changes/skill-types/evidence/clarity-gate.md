# Clarity gate: skill-types

Appetite LARGE: the plan attack (`plan-attacker`) and gate run 1 (`gate-runner`) are dispatched by the
lead (P-0006); gate run 2 is the planner's, inline, on the listed gaps only. `design.md` 16,246 bytes
(budget 16,384).

- EPIC readiness check (lightweight), 2026-12-15, pass: problem stated with the finding that
  `agent-runtime` typed the skills as `metadata.invocation`; no-gos present; every key decision a
  `DEC-` (DEC-2 to DEC-10 by recommendation, owner away); appetite LARGE.
- Plan attack (`plan-attacker`), 2026-12-15: 3 SERIOUS, 6 MINOR, no sink; all folded in (S1 D-6,
  S2 INV-6, S3 advisory SK-1 in 1.4 and per-bundle T-1 in 2.1–2.5, M4–M9 in `tasks.md`, D-4, D-5;
  record in `inputs/qa.md`).
- run 1, 2026-12-15, 8.8/10, fail (`gate-runner`). Gaps: item 12 (tasks 2.1–2.6 lacked
  `design.md` anchors; A-1, X-n and `lint-contract` DEC-n lacked file paths); items 3/4 (DEC-13 against
  the advisory-date no-go; T-1 names in three homes); item 10 (bare `none` cells in INV-2..INV-6; INV-3
  toggle path untested; "Ratchet test" undefined).
- run 2, 2026-12-15, planner inline, on those gaps only (R-0005): 9/10, pass.
  - Item 12: each of 2.1–2.6 cites `design.md#d-2-classification-t-1-dec-5-dec-6`; A-1 defined in
    `design.md#context`; a references line in `design.md` Context and the `tasks.md` header gives
    the paths for X-n and `lint-contract` DEC-n; 1.2 and 2.7 cite theirs inline. Closed.
  - Items 3/4: the proposal no-go now carries the lead's exception (an advisory window that turns
    blocking inside the EPIC has a stage-set due date), DEC-13 cites it; T-1 names live only in
    tasks 2.1–2.5, D-2 and the proposal hold counts and pointers. Closed.
  - Item 10: every `none` cell carries its reason; INV-3 toggle has a fail `expect` (flag removed
    from a 900-character skill) in D-5's fixture and task 2.8, with INV-6 pinning the set; the error
    matrix names the legacy ratchet with its test file and source. Closed.
  - Residual (not a gap): the X-n legend is one line, not a path at every citation, to keep
    `design.md` within budget.

Scenario sign-off by the owner: skipped (R-0033); the scenarios are the spec deltas' `#### Scenario:`
blocks.
Accepted gaps: none.
