# Clarity gate: workflow-contract

Appetite LARGE: the plan attack (`plan-attacker`) and gate run 1 (`gate-runner`) are dispatched by
the lead; run 2 is the planner's, inline, on run 1's gaps only (P-0006). `design.md` within the
LARGE budget of 16,384 bytes (`skills/clarity-gate/assets/design-budgets.json`).

- EPIC readiness check (lightweight), 2026-12-15, pass: problem stated with F-2's count (0 of 50
  phases), no-gos present, every key decision a `DEC-` (DEC-2 to DEC-14 by recommendation, owner
  away), the bet sized LARGE.
- Plan attack, 2026-12-15, by `plan-attacker` (dispatched by the lead): folded. Lead decisions A
  (`jsonschema` stands, DEC-15 amends lint-contract D-1) and B (phase-exit note cut, DEC-12);
  findings 5 to 12 folded by recommendation (`inputs/qa.md` round 3). The PLAN went from 27 tasks
  to 25, still 4 stages; no task now touches a CRITICAL symbol.
- run 1, 2026-12-15, 8.3/10, fail (by `gate-runner`, dispatched by the lead). Item 10 failed on the
  invariants (INV-2, INV-3 bulk "none" against the stage-3 migration; INV-5 "none" without reasons
  and one test for all paths; INV-3 internal "none" without a reason). Other gaps: item 5 one worked
  example of the three LARGE needs; items 1 and 5 judgement words in D-6; item 12 bare ids.
- run 2, 2026-12-15, 9.0/10, pass (planner, inline, on run 1's gaps only; R-0005, not iterated):
  - item 10: INV-2, INV-3 bulk = stage-3 migration (3.1–3.9, 4.1) with `make lint` per task;
    INV-3 internal "none" with its reason (`expandReviews` copies no references); INV-5 a reason per
    "none" and a test per non-none path. Pass.
  - item 5: three worked examples (propose migration, `same_as` override merge, a
    `workflow_refs_resolve` finding). Pass.
  - items 1 and 5: D-6 judgement words replaced: per-file opponent, `continue` and escalation lists
    with sources in `tasks.md` 3.1–3.9, handbook path and section, no reference files in `loads`,
    no model exception. Pass.
  - item 12: id legend with paths at the head of `design.md` and `tasks.md`; flagged citations given
    `<path>#<anchor>`. Pass, residual: some later DEC/INV ids rely on the legend.
  - Residual for the owner: `devops-opponents` (new DEC-16 id) is not yet on the roadmap; task 4.1
    waits for it (RISK-6).
  - `design.md` 16,031 bytes (LARGE budget 16,384).

- run 2 (owner answers), 2026-12-15, 9.0/10, pass (planner, inline, on the changed parts only;
  R-0005): X-11 applied (D-1 schema in YAML, read only by Python; D-4 pin through
  `workflow-schema-keys.json`, so navigator reads JSON only; tasks 1.1, 1.2, 1.3, 1.7, 1.8; spec
  delta), DEC-2, 11, 14, 15 now the owner's, OQ-3 and OQ-5 closed; X-12 checked: no task spends.
  No new gap; `design.md` 16,275 bytes (budget 16,384); pinned OpenSpec strict valid, `make lint`
  green.

Scenario sign-off by the owner: skipped (R-0033); the scenarios are the spec deltas'
`#### Scenario:` blocks.
Accepted gaps: the item-12 residual (ids resolved through the legend) and the `devops-opponents`
roadmap row, both by recommendation (owner away), to validate.

## Re-gate after the group C re-shape (2026-12-16)

Re-shape logged as `proposal.md` DEC-18 to DEC-22 (dependency-lint deferred, its reach rule and
the `requires` rendering moved here; round 5 in `inputs/qa.md#round-5-2026-12-16-group-c-merge`).
Stage 1 untouched; stage 2 gains tasks 2.6 to 2.9; stage 4 grows.

- Readiness check (lightweight, inline): appetite LARGE kept, no-gos extended, every new decision a
  `DEC-`. Pass. The `devops-opponents` residual above is closed (the id is in `openspec/roadmap.yaml`;
  RISK-6 closed).
- Plan attack (plan-attacker): 5 sinking assumptions, 6 counterexamples, all folded: D-17 full-file
  `anyOf` branch (S1); source-file crash rules (S2); owning skill, externals, bundle reach (S3);
  install proof as task 2.9 with plan B (S4); a transitive case in 2.6 (S5); archive exclusion,
  core dedupe, INV-3 scope, PR body cites issue 574, `workflow_schema` expect (M1-M6).
- run 1, 2026-12-16, 8.6/10, fail (gate-runner). Gaps: G1 no `@manual` install scenario; G2 INV-6
  without per-path labels; G3 unparseable source files and wrong-type nodes; G4 2.6 trees not
  enumerated; G5 D-15 order and Example 2 wording; G6 owning skill, `skills[]` kind, fixture keys;
  G7 2.9 commands; G8 stale texts (tasks.md re-derive note, D-10 count, proposal header, byte
  count); G9 anchors on 2.1-2.4 and 4.1, DL anchors in the legend.
- run 2, 2026-12-16, 9.0/10, pass (planner, inline, on G1-G9 only; R-0005). Each gap fixed in
  `design.md` (D-5, D-15, D-17, INV-6, error matrix, legend), `tasks.md` (2.1-2.9, 4.1, re-derive
  note) and the spec deltas (`catalogue-governance` `@manual` scenarios). No new gap; `design.md`
  16,211 bytes (budget 16,384).

Accepted gaps: none new. To validate by the owner: DEC-18 to DEC-22 (OQ-7), the install change and
the synced-copy check (OQ-8). Scenario sign-off: pending (owner), as R-0033 above.
