# Clarity gate: generated-views

- run 1, 2026-12-20, 8.6/10, fail (`gate-runner`, independent reader; item 10 failed on INV-3)
- run 2, 2026-12-20, 9.1/10, pass (inline, reading only run 1's gaps)
- after run 2, 2026-12-20: cross-check F3 and F5 changed `proposal.md` (Starts after, Appetite, DEC-6, DEC-10, RISK-5; DEC-11 cut), `design.md` (Records touched, D-3, D-5, D-9, error matrix) and `tasks.md` (1.5, 2.8); no new gate run was made, so these sections are ungated
- after run 2, 2026-12-20: the PLAN was revised on the round 2 decisions (R-A, R-B, R-E, R-F; `evidence/decisions-log.md`); an independent gate run follows, no score claimed here
- run 3, 2026-12-20, 8.9/10, fail (`gate-runner`, independent reader, final text after the second cross-check; 6 gaps, `/tmp/claude-1000/single-source-gate-3.md`)
- run 4, 2026-12-20, 9.1/10, pass (inline after revision, reading only run 3's gaps; the planner scores its own fix, so an independent re-read stays advisable)

## Run 3 gaps and their fixes

| Gap | Fix applied |
|---|---|
| 1 | Key decisions cite `evidence/decisions-log.md` for round 2, not the conversation |
| 2 | R-0033 has no file under `docs/rules/` (P-ids only); DEC-8 cites `docs/development/README.md` §9 instead and drops the id |
| 3 | RISK-6 deleted, folded into RISK-2; task 2.1 cites RISK-2; design Risks line reworded; numbering now 1 to 4 |
| 4 | Task 2.9 names the two passages cut and the two kept, quoted |
| 5 | Reason line under the anti-pattern table |
| 6 | Empty Modified Capabilities heading deleted; strict validation passes |

Left: none. Cuts to offset: "task 1.2" in the success measure's inputs, two wordings in task 2.9 and RISK-2; no decision lost.

## Run 4 rubric (inline)

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 9.0 |
| Specificity | 0.20 | 9.0 |
| Consistency | 0.15 | 9.5 |
| Structure | 0.15 | 9.0 |
| Disambiguation | 0.15 | 9.0 |
| Reference clarity | 0.10 | 9.0 |

Weighted: 9.075, reported 9.1.

## Run 1 gaps and their fixes

| Gap | Item | Fix applied |
|---|---|---|
| G1 | 10 | INV-3 update path is `none` with no aside |
| G2 | 2, 14 | `evidence/decisions-log.md` written; it holds PA-1 to PA-12 |
| G3 | 12 | `proposal.md#success-measure`, `#no-gos`, `#risks`; probes tied to `evidence/spike.md`; `architecture-records/tasks.md` 3.1; task 2.7 names both template files |
| G4 | 11, 14 | matrix row covers a draft id in `depends_on` |
| G5 | 1 | matrix row: `id` not `C-<n>` or repeated is an input error; task 1.2 tests it |
| G6 | 14, 1 | spec THEN lines name the contract; task 1.4 asserts the layers contract name; anti-pattern cites D-2 |

## Run 2 rubric

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 9.0 |
| Specificity | 0.20 | 9.0 |
| Consistency | 0.15 | 9.0 |
| Structure | 0.15 | 9.5 |
| Disambiguation | 0.15 | 9.0 |
| Reference clarity | 0.10 | 9.0 |

Weighted: 9.075, reported 9.1. Open: the text-search line numbers in `tasks.md` drift; they are as of `develop` on 2026-12-20 (no GitNexus run, index stale).

Accepted DECs below the gate: none.

Scenario sign-off: not asked (R-0033), recorded as a skip.
