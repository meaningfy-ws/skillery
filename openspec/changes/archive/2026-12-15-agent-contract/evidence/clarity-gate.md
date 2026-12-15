# Clarity gate: agent-contract

Appetite LARGE (DEC-14): the plan attack and gate run 1 are independent readers' (`plan-attacker`,
then `gate-runner`), dispatched by the lead (P-0006); gate run 2, on the gaps run 1 lists, is the
planner's. `design.md` within the LARGE budget of `skills/clarity-gate/assets/design-budgets.json`
(16,384 bytes).

- EPIC readiness check (lightweight), 2026-12-15, pass: problem stated with the re-audit evidence,
  no-gos present, every key decision a `DEC-` (DEC-2 to DEC-14 by recommendation, owner away).
- Plan attack: run by `plan-attacker` (dispatched by the lead), 2026-12-15; findings 1-13 folded
  in (record: `../inputs/qa.md`, "Plan-attack fold-in"), with the lead's decision on `jsonschema`
  (DEC-5).
- Gate run 1: run 1, 2026-12-15, 8.8/10, fail, by `gate-runner` (dispatched by the lead). Item 10
  failed (INV-2, INV-4, INV-5 "none" without reason); gaps also in specificity (4.1 pass bar, the
  colours), a manual check without `@manual` Gherkin, task/design consistency (feature rows of
  2.3, 2.5-2.7; ranges and merges in two homes), stale status lines, OQ-3 wording, references
  (`agent-template.md` path, X-n source, D-n anchors).
- Gate run 2: run 2, 2026-12-15, 9.3/10, pass, by the planner inline, reading only run 1's gaps
  (R-0005: not iterated further). Each gap closed: every INV path carries a reason or a named test;
  4.1 is a `@manual` scenario in `tests/features/agent-contract.feature`; the 4.1 and OQ-3 bars are
  "first-call input tokens lower with than without, same prompt and agent, both recorded" (plus the
  rules-first block for 4.1), no figure invented; colours listed with their source; D-4 holds the
  ranges and D-9 the merges, tasks point; DEC-15 in `proposal.md`; references repaired, D-n are
  headings. Residual: item 10's bulk path of INV-3 rests on the real-repository run after rebase,
  not a fixture (accepted). `design.md` 16,357 bytes.
- Gate run 2 on the owner answers: 2026-12-15, 9.3/10, pass, by the planner inline, reading only
  the changed parts (R-0005): D-1, D-8, the error matrix and anti-patterns; tasks 1.1, 1.2, 4.1, 4.2,
  OQ-6, OQ-7; DEC-2, DEC-5, DEC-10; the spec delta. The schema path is `agent.schema.yaml` in every
  artifact; the dependency is owner-approved; 4.1 is marked blocked with its unblocking condition
  (the owner accepts a lead's spend proposal) and 4.3, 4.4 stay gated on it. No new gap.
  `design.md` 16,381 bytes.

Scenario sign-off by the owner: skipped (R-0033); the scenarios are the spec deltas' `#### Scenario:`
blocks.
Accepted gaps: none yet.
