# Evidence: route proof on `test-strategy` (task 1.4)

Approval: the 2026-12-14 route-proof row of [`../approvals.md`](../approvals.md) ($1.00). Claude Code
2.1.346; `claude-haiku-5-5` as model and judge; set `tests/evals/triggers/test-strategy.json` (20
queries, 3 runs each, `--ablation none`, `--concurrency 1`), converted by `tools/trigger_cases.py`.
Fired means a case passed its grader: a should-trigger query fires at 2 of 3 runs or more; a
near-miss counts as fired when any run called `Skill`.

| Item | Posture | Change | Eval | Model | Runs | Before | After | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| test-strategy | profiled | candidate description of 289 characters, tested in a temporary plugin, **not applied** | trigger set, whole | claude-haiku-5-5 | 60 + 60 | should 4/10, near-miss 0/10 | should 7/10, near-miss 0/10 | $0.168 + $0.180 | held (pass rule not met) |
| test-strategy | profiled | same | trigger set, tuning half (queries 1, 3, 5, 7, 9 of each kind) | claude-haiku-5-5 | 30 + 30 | should 2/5, near-miss 0/5 | should 5/5, near-miss 0/5 | included | held |
| test-strategy | profiled | same | trigger set, held-out half (queries 2, 4, 6, 8, 10 of each kind) | claude-haiku-5-5 | 30 + 30 | should 2/5, near-miss 0/5 | should 2/5, near-miss 0/5 | included | held |

Verdict "held": `review-restructure` holds `skills/test-strategy` (design DD-5), so the description is
not edited. The candidate is not shipped: the whole-set rule needs 9 of 10 should-trigger queries
(parent D-2), and 7 of 10 fired. The held-out half is not worse (2 of 5 before and after), but one
query moved each way (query 4 from 2 of 3 to 0, query 6 from 0 to 3).

## What the route proof shows
- **The route works end to end.** Converter, `claude plugin eval`, `--json` headers, "before" and
  "after" on the same set, model id, CLI version and runs (INV-1). Total $0.348 of the $1.00.
- **Haiku rarely calls `Skill` on the current description:** 4 of 10 should-trigger queries fire.
  The 289-character candidate raises that to 7 of 10, all of the tuning half and two held-out. The
  gap is large enough that the sets of other skills are worth measuring (batch A, DD-4).
- **No near-miss fired in 30 + 30 runs**, so a grader's `max: 0` is still unconfirmed: it was never
  tested against a firing near-miss.

## The drafter's brief (INV-5)
The candidate was drafted by the lead from these ten queries and their "before" results only
(fired runs of 3). Of the held-out ten, the lead saw the count of misses (3 should-trigger misses,
0 near-miss fires) and no query text.

| Kind | Query | Fired |
|---|---|---|
| should | which checks does this LinkedIn post need before I publish it | 3 |
| should | what is the difference between verification and validation | 0 |
| should | which check answers 'are we building the right thing' for a data model | 2 |
| should | the reviewer says this section feels weak, is that a failed test or an opinion | 0 |
| should | we have no check for robustness of our docs, how do I record that gap | 0 |
| near-miss | write Gherkin scenarios for this acceptance criterion | 0 |
| near-miss | run a cold reader on this how-to page | 0 |
| near-miss | run the acceptance demo for this EPIC | 0 |
| near-miss | I think the fix is done, run the tests and confirm before I claim it works | 0 |
| near-miss | how many reviewers does a SMALL EPIC get in the stage loop | 0 |

Candidate: "Use when asked how we know work succeeded or failed, or which check answers which question:
verification versus validation, whether a reviewer complaint is a failed test or an opinion, a gap
with no check, what to check before publishing. Not how to write a test (test-driven-development)."

No held-out query text was shown to the drafter. A later draft that shows one replaces it, and
"before" is rerun for it (design D-9).
