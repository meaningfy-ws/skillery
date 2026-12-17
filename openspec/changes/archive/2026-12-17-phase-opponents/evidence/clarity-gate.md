# Clarity gate: phase-opponents PLAN

PLAN = `design.md` + `tasks.md`, appetite MEDIUM. The lead asked for subagents (P-0006): run 1 by
the `gate-runner` agent, run 2 inline by the planner on run 1's gaps only. Plan attack inline before
run 1 (optional at MEDIUM): it produced A-2's "keep a sourced opponent", the error rows on a missing
input and on a short run, and RISK-5.

- run 1, 2026-12-16, 8.7/10, fail
- run 2, 2026-12-16, 9.2/10, pass

Accepted gaps: none (no `DEC-` needed).

## Run 1 gaps and their fixes (run 2 read only these)

| # | Item | Gap | Fix |
|---|---|---|---|
| 1 | 2, 3, 12 | `design.md` D-9 and the error matrix cited "task 2.8"; the acceptance task is 2.7 | both now cite 2.7 |
| 2 | 12 | tasks cite D-n with no anchor form | `tasks.md` header: D-n is the bullet headed **D-n** under `design.md#decisions` |
| 3 | 1 | INV-2 and INV-3 silent on `{human}` opponents (16 of 23) | D-7: they apply to `{role}` only, `{human}` passes; task 1.7 adds the passing case |
| 4 | 4 | the scope cut had no trigger or decider | RISK-1: the lead cuts at stage 2 over 150 lines or a D-n adding a file; logged, owner told |
| 5 | 5 | the skill line's place was open ("row or under it") | D-3 names one place per skill; task 2.2 follows it |

Run 1's hidden assumptions: stage 1 needs `workflow-contract`'s opponent fields → added to A-2;
probes on `guardrails` stand by DEC-17; inputs saved by the author are not tested (the acceptance
run's briefs show them, task 2.7); fixture sensitivity is bounded by RISK-5's one revision.

## Run 2 rubric

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 9 |
| Specificity | 0.20 | 9.5 |
| Consistency | 0.15 | 9 |
| Structure | 0.15 | 9.5 |
| Disambiguation | 0.15 | 9 |
| Reference clarity | 0.10 | 9 |
| **Total** | | **9.2** |

After run 2, `make lint`'s `design_budget` (MEDIUM, 12288 bytes) failed at 19541 bytes. The phase
map moved, unchanged, from `design.md` D-1 into `tasks.md` 2.1 to 2.5 (the `workflow-contract`
3.x form), and prose was cut; no decision, row or acceptance line changed, so no re-gate.

Scenario sign-off: open with the owner (`tasks.md` OQ-1).
