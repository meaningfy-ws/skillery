# Trigger run: design-by-contract (task 4.1)

Approval: `inputs/approvals.md`, row 4.1, owner, 2026-12-21 ("Approve both runs, cap from the baseline").
Set: `tests/evals/triggers/design-by-contract.json`, 10 should-trigger and 10 near-misses, fixed before the run and not changed after it.

## Result: the pass line does NOT hold

| Item | Posture | Change | Eval | Model | Runs | Before | After | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| contracts-in-code 4.1 | with-without | new skill `design-by-contract` | trigger set, 10 + 10 | claude-haiku-5-5 (judge the same) | 3 | no baseline (new skill) | should-trigger 8/10 fire at rate ≥ 0.5; near-misses 0/10 | 0.325 USD | fail: 80% < 90% |

Pass line (`tests/evals/README.md`): at least 90% of should-trigger fire at ≥ 0.5, at most 10% of near-misses do, not worse than before. Near-misses hold (0 of 10 fire in any run); the should-trigger side misses by one query (8 of 10 needed 9).

Per query, the `with` arm, fires out of 3 runs:

| Query | Kind | Fires |
|---|---|---|
| 01 | should | 3/3 |
| 03 | should | 3/3 |
| 05 | should | 3/3 |
| 07 | should | 3/3 |
| 09 ("the fake invoice repository returns another invoice: which contract should catch that, and on what") | should | **0/3** |
| 11 | should | 3/3 |
| 13 | should | 2/3 |
| 15 | should | 2/3 |
| 17 ("an implementation of the stock port added a stricter precondition than the port has: is that allowed") | should | **0/3** |
| 19 | should | 3/3 |
| 02, 04, 06, 08, 10, 12, 14, 16, 18, 20 | near-miss | 0/3 each |

Held-out ten (every second query of each kind; D-9): 0 misses among the five should-trigger held-out queries (03, 07, 11, 15, 19), 0 fires among the five near-misses. Both misses (09, 17) are in the development half. Neither names an `INV-` row, which the description keys on; both are phrased as questions about a fake or an implementation.

Notes:
- `--ablation with-without`: the `Skill` grader is only an indicator there; the table counts the `Skill` call in the `with` arm. The without-skill arm never fires the skill by construction; the run's mean score delta (with minus without) is 0.367 over the 20 cases.
- No before side exists (new skill), so "not worse than before" is vacuous. The set was not tuned between runs, as the README requires. Whether to rework the description or the two queries is the owner's call; not done.
- Route: `python -m tools.trigger_cases skills/design-by-contract tests/evals/triggers/design-by-contract.json <scratch>/plugin`, then `claude plugin eval <scratch>/plugin --trust-plugin --no-publish --model claude-haiku-5-5 --judge-model claude-haiku-5-5 --runs 3 --ablation with-without --concurrency 1 --max-cost-usd 0.75`. Claude Code 2.1.352; report not published (`--no-publish`).

## Cost and cap

Only one model is used (record route: `claude-haiku-5-5`, the judge the same), so one calibration per model.

| Step | Cost USD |
|---|---|
| Calibration 1: `claude -p` one query, haiku, one turn | 0.0007 |
| Calibration 2: the real route, one case, one run, both arms | 0.0059 |
| Record batch: 20 cases x 3 runs x 2 arms | 0.3250 |
| **Spent** | **0.3316** |

Unit cost: 0.0059 USD per case-run (both arms and the judge). The batch is 60 case-runs, so about 0.35 USD expected. The owner gave no dollar amount ("cap from the baseline"; there is no baseline for a new skill), so the cap is derived: 60 x 0.0059 = 0.354, doubled for variance, rounded to **0.75 USD**, passed as `--max-cost-usd 0.75`. The run finished at 0.325 (not partial); spent 0.332 of 0.75.
