# Clarity gate: dependency-lint

Appetite LARGE: the plan attack (`plan-attacker`) and gate run 1 (`gate-runner`) are dispatched by
the lead; run 2 is the planner's, inline, on run 1's gaps only (P-0006). `design.md` 15,951 bytes,
within the LARGE budget of 16,384 (`skills/clarity-gate/assets/design-budgets.json`).

- EPIC readiness check (lightweight), 2026-12-15, pass: problem stated with measured counts
  (`inputs/qa.md#measurements-at-head-2026-12-15-scratch-script-indicative`), no-gos present, every
  key decision a `DEC-` (DEC-1 the handbook's; DEC-2 to DEC-11 by recommendation, owner away), the
  bet sized LARGE, the reference migration cut out as a logged re-shape (DEC-5).
- Plan attack, 2026-12-15, by `plan-attacker` (dispatched by the lead): no sinks, 7 serious, 6
  minor, all folded (`inputs/qa.md#round-2-plan-attack-folded`); lead decision on finding 6 is
  DEC-14; the PLAN went from 13 tasks to 14 (1.6, docs naming the retired check).
- run 1, 2026-12-15, 8.5/10, fail (by `gate-runner`, dispatched by the lead). Gaps: (1) no
  @manual scenario for `claude plugin validate`; (2) none for the OQ-3 desktop check; (3) bare
  `#decisions` D-n citations; (4) tasks 1.2-1.4, 2.1, 2.2, 3.5 without section anchors; (5) INV-1
  bulk names no test in this change; (6) "in practice, policy, template" ambiguous; (7) "a core
  mention" ambiguous; (8) tasks restate due, owner and OQs.
- run 2, 2026-12-15, 9.0/10, pass (planner, inline, on run 1's gaps only; R-0005, not iterated):
  - (1), (2): two @manual scenarios in `specs/skill-dependencies/spec.md`, linked from task 3.1,
    D-5, the error matrix, OQ-3 and the Open list. Pass.
  - (3), (4): `tasks.md` cites the real slugs (`#d-1-…` to `#d-7-plan-deviations`); `design.md`
    l.17 cites workflow-contract's D-6 by section, as it has no anchor. Pass, residual: sibling
    designs whose D-n are bullets (`lint-contract`, `workflow-contract`) stay `#decisions` + D-n.
  - (5): `test_blocking_checks_pass_on_catalogue` in `tests/test_reference_graph.py` (task 1.5)
    is the INV-1 and INV-2 bulk test. Pass.
  - (6), (7): reworded as asked. Pass.
  - (8): stage-2 preamble and the Open list point to D-2 and `design.md#open-questions`. Pass.
  - `design.md` 15,951 bytes (LARGE budget 16,384).

Scenario sign-off by the owner: pending (owner away); the scenarios are the spec deltas'
`#### Scenario:` blocks.
