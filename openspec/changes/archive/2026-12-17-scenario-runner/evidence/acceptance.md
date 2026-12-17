# Acceptance: the `@manual` scenario of `tests/features/skill-scenarios.feature` (task 5.4, D-8)

Run on the stage 5 records in `evidence/scenario-runs.jsonl`, by the agent; the owner validates.
Verdict: **partly met**. One of the two scenarios is accepted; the other is cut (D-40).

| Step | `shape-lint-size` | `small-plan-one-task` |
|---|---|---|
| Owner's dated row | `A-2` (2026-12-15) | `A-2` |
| Run the policy number of times (3) | 3 runs, all `ok`, score 1.0, $0.13 to $0.16 | not run 3 times: cut by D-40 |
| `compare` gives `NO-BASELINE`, `accept` writes the baseline | yes; `baseline.json` written | no baseline |
| Second `compare` gives `PASS` | `PASS score 1.00→1.00 cost $0.15→$0.15 (+0 %)` | not applicable |
| `baseline.json` holds covers hash, models, CLI | yes (`9e91514a…`, `claude-sonnet-5-5`, CLI 2.1.349) | none |
| `affected` | lists nothing for it | `AFFECTED small-plan-one-task (no baseline)` |
| Spend within the ceiling | see below | see below |
| Upload only after the owner has seen the records | not uploaded (D-42) | not uploaded |

Spend under `A-2`: 6 final records (one probe of stage 2, one diagnosis, one confirmation, three
baseline runs), $1.103 of the $30 ceiling; 6 of 12 runs.

Not met: the delivery scenario has no baseline (its confirming run scored 0.0, D-40). The scenario
stays in `tests/scenarios/` and `affected` keeps listing it.
