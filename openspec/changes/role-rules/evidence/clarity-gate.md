# Clarity gate: role-rules PLAN

Appetite LARGE; P-0006: run 1 by one subagent (attack and gate), run 2 inline over run 1's gaps only.

- run 1, 2026-12-14, 8.1/10, fail
- run 2, 2026-12-14, 9.1/10, pass

## Run 1 gaps and where each is closed

| Gap | Closed in |
|---|---|
| G-1 the inventory note is lost on a deny (`answer()` keeps only deny texts) | `design.md` D-5 (notes in the deny text), Example 2; task 1.4 |
| G-2 rule notes are never output | `design.md` D-1; task 1.10 |
| G-3 INV-1 false for the wait hook under `timeout` | INV-1 restated; task 2.2 |
| G-4 `FORBIDDEN` lacks `role-rules` | `design.md` D-1; task 1.11 |
| G-5 the subagent-dispatch delta forbids any stop rule, against DEC-7 | delta amended |
| G-6 `fork-reason` has no task or home | `design.md` D-10; task 1.13; the proposal's no-go narrowed |
| G-7 the audit counts every marker | `design.md` D-14; task 1.14 |
| G-8 a nested kill past `shell.ts`'s depth passes | `design.md` D-5; T-1; task 1.4 |
| G-9 tasks over `task_max_files` | 1.8 to 1.11 and 2.8, 2.9 split; T-3 |
| G-10 tasks without a design anchor | anchors added |
| G-11 perf fixture without an inventory | task 1.10 accept |
| G-12 followed root, feature path, loose mode for builder denials | D-2; task 1.18; T-1; RISK-8 for the loose-mode repository write |

Run 2 residual (not blocking): the incomplete-reading match in D-5 can over-deny a nested command
whose words merely contain an entry's words; accepted as safe-side while it only touches subagents.

Scenario sign-off: skipped by R-0033 (no new scenario is written; the deltas' scenarios are the
source PLANs').
