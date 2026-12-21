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

## After: reworked description (D-8, lead decision, same set)

Before and after share the set, model id (`claude-haiku-5-5`, judge the same), CLI version (2.1.352) and runs (3), `--ablation with-without`. The set was not changed. The description was drafted from the five visible should-trigger queries (01, 05, 09, 13, 17) and their results, plus only the count of misses among the held-out ten (0 in the first run). Visible misses were 09 and 17; the new text adds the "fake returns the wrong object" and "adapter adds a precondition" forms (SK-3 cap of 320 characters met; `make lint`, `make bundles` and `test_design_by_contract_caps` green).

Before: "Use when a task names an INV- row or a port and a Python contract (precondition, postcondition, class invariant) must be placed in code: 'add a postcondition for INV-3', 'where does this invariant live'. Not for layers (cosmic-python) or legal contracts (contract-practice)."

After: "Use when a task names an INV- row, a port or its fake and a Python contract (pre-, postcondition, invariant) must be placed or kept: 'postcondition for INV-3', 'a fake returns the wrong object, which contract catches it', 'an adapter adds a precondition'. Not layers (cosmic-python) or legal ones (contract-practice)."

| Item | Posture | Change | Eval | Model | Runs | Before | After | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| contracts-in-code 4.1 (D-8) | with-without | description rework | trigger set, 10 + 10 | claude-haiku-5-5 | 3 | should 8/10, near-miss 0/10 | should 8/10, near-miss 0/10 | 0.326 USD | fail: 80% < 90% |

Fires out of 3, `with` arm, after (before in brackets where it changed): 01 3, 03 2 (3), 05 3, 07 **0** (3), 09 3 (0), 11 3, 13 **1** (2), 15 3 (2), 17 3 (0), 19 3. All ten near-misses 0/3. Mean score delta with minus without: 0.40 (before 0.367).

The count did not move: the two visible misses (09, 17) now fire 3/3, but 07 (held-out, 3 to 0) and 13 (visible, 2 to 1, below 0.5) now miss. Held-out misses: 1 of 5 (07), up from 0. Run-to-run noise at 3 runs is large (07 and 13 changed with no change in their wording), so the result does not show the rework is better or worse. Per the lead's rule, nothing more was changed after this run.

Spend: 0.3316 (before) + 0.3263 (after) = **0.658 USD of the 0.75 cap**; a third batch would exceed it.

The reworded description above is a recorded attempt only; commit `c7e49624` was reverted and the original description is back.

## Rerun: original description, 5 runs per query (owner, item 148)

Approval: `inputs/approvals.md`, second 4.1 row, cap raised by 0.5 USD to 1.25 USD in total. Same set, model (`claude-haiku-5-5`, judge the same), CLI 2.1.352, `--ablation with-without`; only the runs change, 3 to 5. Estimate: 20 x 5 = 100 case-runs x 0.0059 = 0.59 USD, against 0.592 left; ceiling passed `--max-cost-usd 0.59`. The run finished (not partial) at 0.5545 USD.

| Item | Posture | Change | Eval | Model | Runs | Before | After | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| contracts-in-code 4.1 (item 148) | with-without | none (original description) | trigger set, 10 + 10 | claude-haiku-5-5 | 5 | should 8/10 at 3 runs, near-miss 0/10 | should 8/10 at 5 runs, near-miss 0/10 | 0.5545 USD | fail: 80% < 90% |

Fires out of 5, `with` arm: 01 5, 03 5, 05 5, 07 3, 09 **0**, 11 5, 13 3, 15 5, 17 **0**, 19 5. All ten near-misses 0/5. Mean score delta 0.36. With more runs the noisy queries settle (07 and 13 at 3/5, at or above 0.5); the two misses of the first run, 09 (fake returns another invoice) and 17 (stricter precondition in an implementation), stay at 0/5, so the miss is stable, not noise. The pass line (9 of 10) is not met: 8 of 10.

Total spend: 0.658 + 0.5545 = **1.2125 USD of the 1.25 USD cap**; 0.04 left. Tasks 4.1 not ticked.

## Rerun: description reworked for the two stable misses, 5 runs (owner, item 148)

Approval: `inputs/approvals.md`, third 4.1 row, cap raised by 0.7 USD to 1.95 USD in total (1.2125 spent, 0.7375 left). Estimate 100 case-runs x 0.0055 = 0.55 USD; ceiling passed `--max-cost-usd 0.7`. Same set, model (`claude-haiku-5-5`, judge the same), CLI 2.1.352, 5 runs, `--ablation with-without`. The description was drafted from the ten visible queries and their results (the misses 09 and 17, the stable hits) and only the held-out miss count (0 at 5 runs). Commit `4be1394b`; 317 characters (cap 320); `make bundles`, `make lint` and `test_design_by_contract_caps` green.

Before: "Use when a task names an INV- row or a port and a Python contract (precondition, postcondition, class invariant) must be placed in code: 'add a postcondition for INV-3', 'where does this invariant live'. Not for layers (cosmic-python) or legal contracts (contract-practice)."

After: "Use when a task names an INV- row or a port, or its fake, and a Python contract must be placed or kept: 'add a postcondition for INV-3', 'where does this invariant live', 'a fake returns the wrong object, which contract catches it', 'an adapter adds a precondition'. Not for layers (cosmic-python) or legal contracts."

| Item | Posture | Change | Eval | Model | Runs | Before | After | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| contracts-in-code 4.1 (item 148) | with-without | description rework | trigger set, 10 + 10 | claude-haiku-5-5 | 5 | should 8/10, near-miss 0/10 | should 10/10, near-miss 0/10 | 0.5497 USD | pass |

Fires out of 5, `with` arm: every should-trigger query 5/5 (09 and 17 from 0/5 to 5/5); every near-miss 0/5. Held-out ten: 0 misses, 0 fires among the near-misses. Mean score delta 0.50, all 20 cases pass. The pass line holds: 10/10 (at least 9) at rate 0.5 or more, 0/10 near-misses (at most 1), not worse than before.

Total spend: 1.2125 + 0.5497 = **1.7622 USD of the 1.95 USD cap**. Caveat: the rework was written with sight of the two misses, which are visible queries by the owner's decision; the held-out half did not regress.
