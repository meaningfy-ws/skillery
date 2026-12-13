# Clarity gate: agent-runtime

EPIC readiness (lightweight, 2026-12-13): pass. Appetite, problem, no-gos and decisions are stated; the
open items of the proposal are settled in the PLAN or marked for the owner.

Attack (one fresh subagent, 2026-12-13): 13 findings, all folded into the PLAN. The heaviest: the audit
excused every Opus run of `general-purpose`; the engine runs no rule without an active workflow (E-2).

- run 1, 2026-12-13, 8.75/10, fail (fresh subagent, 13 items and rubric)
- run 2, 2026-12-13, 9.2/10, pass (the planner, reading only the gaps of run 1)

| Criterion | Weight | Run 1 | Run 2 |
|---|---|---|---|
| Actionability | 0.25 | 8.75 | 9.25 |
| Specificity | 0.20 | 8.5 | 9.0 |
| Consistency | 0.15 | 8.75 | 9.25 |
| Structure | 0.15 | 9.25 | 9.25 |
| Disambiguation | 0.15 | 8.25 | 9.0 |
| Reference clarity | 0.10 | 9.25 | 9.25 |

Gaps of run 1 and where each was closed:

| Gap | Closed in |
|---|---|
| G1 which calls are a subagent's; the bypass of an unlisted agent | T-1 *Who a rule applies to*; `role-inventory` scenario *An agent runs as the main session* |
| G2 INV-2 was false for `no-poll-loops` | T-1 *How a command matches*; task 4.2; T-7 |
| G3 no task wrote the feature files | tasks 2.1, 3.1, 4.1; T-7 |
| G4 the scheduled report broke the vault's note format | D-4: an agent's run note in `04 Daily/rule-steward/` |
| G5 no source for "our bundles" | T-1 key `bundles`; `tests/fixtures/role-lookup.json` |
| G6 no plan for an owner's "no" | T-8 |
| G7 to G15 (nits) | D-11, error matrix, INV-3, T-1, T-3, T-5, T-7, tasks 3.6, 4.1, 4.7 |

Changed after run 2, not scored again (2026-12-13, from the answer of the `workflow-engine` session): E-4
asks for the kill patterns in the engine's built-in list; T-6 has two new rows (a rule that throws or is
late; warnings missing from Orca transcripts); T-5 and task 4.1 follow.

The owner confirmed the readings D-3, D-9 and D-10 on 2026-12-13. The owner signed off the
scenarios on the same day. E-2 was granted after run 2 (`workflow-engine` DD-11). No gap was accepted below 9.
