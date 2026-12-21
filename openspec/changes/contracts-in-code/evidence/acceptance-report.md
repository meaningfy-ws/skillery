# Acceptance report: contracts-in-code

Change folder: `openspec/changes/contracts-in-code`. Written 2026-12-21.

## 1. In short

An invariant (a rule the code must always keep) used to live only in a plan table and in tests, so
a broken one showed up as a wrong result far from its cause. A new skill, `design-by-contract`, now
teaches a builder to put such a rule in the code as a contract (a condition checked when a function
runs, failing with the broken condition and its values). Scaffolded projects carry the contract
library, each invariant row in a plan now names its kind and home, and the code review lenses
check where a contract sits.

## 2. What was done

- Stage 1, the skill: [#783](https://github.com/meaningfy-ws/skillery/pull/783), after a spike that ran the library on ports and async code.
- Stage 2, the catalogue and scaffold: [#785](https://github.com/meaningfy-ws/skillery/pull/785): the library pinned, the catalogue cross-check reads the skill, the integrity guard proven on a contract removed from a port.
- Stage 3, the neighbours: [#787](https://github.com/meaningfy-ws/skillery/pull/787): `cosmic-python` points to the skill, the invariant table gains *Kind* and *Home*, the review lenses and the builder brief name contracts.
- Stage 4, the paid runs: [#788](https://github.com/meaningfy-ws/skillery/pull/788): the trigger set and the lens scenario.

## 3. How it was done

Spike first: the library worked on ports and async code, so the plan went ahead. The skill is
small (prose cap 8,192 bytes), with the per-layer table and examples as assets. Everything else
is a light touch on existing files. Two paid runs prove the behaviour: whether the skill fires on
the right questions, and whether a review lens finds a misplaced contract.

## 4. Decisions to vet

- **Held-out caveat (D-7).** The description was reworked after the trigger set failed twice at 8 of 10, with the two missed queries in view (as the owner chose, item 148). The drafter also saw per-query held-out results from an early table, so the held-out half is not independent. Consequence: 10 of 10 is tuned-set evidence, not a clean measure. Recommendation: accept, and re-run on fresh queries if the skill misfires in use.
- **Two query kinds made stable by the rework (D-6).** Questions about a fake returning the wrong object, and about an implementation adding a stricter precondition, now fire the skill (0 of 5 before, 5 of 5 after). Consequence: the description now covers fakes and adapters explicitly. Recommendation: accept.
- **Floor findings (D-1, D-2, D-4, D-9).** Stages 1 to 4 each had 0 Critical findings; the warnings and nits were rejected under the floor and sit in issue [#784](https://github.com/meaningfy-ws/skillery/issues/784). Consequence: a few known gaps remain (the *Kind* column name, score-script false positives, the weak near-miss set). Recommendation: accept, and pick up #784 when convenient.
- **Spend (D-5, D-7, D-8).** Trigger run 1.7622 of 1.95 USD, lens run 0.1928 of 3.00 USD, both approved by the owner. Recommendation: none further.

## 5. Demo and assessment

| Measure | What was run, what was seen | Result |
|---|---|---|
| Spike answers its four questions with code that runs on the pinned versions | `evidence/spike-report.md`: icontract 2.7.3, snippets run, 11 of 11 tests, strict mypy | pass |
| Removing a contract fails the integrity guard without a decision id | `test_removed_ensure_on_a_port_is_found_and_lifted_by_a_decision` (S5), run again for this report with `tests/test_check_test_integrity.py` and `tests/test_design_by_contract.py`: 125 passed. Exit 1 without a decision line, 0 with one | pass |
| Skill fires on its positive probe, not on its near misses; paid trigger run passes | 10 of 10 should-trigger fire at 5 of 5 runs, near-misses 0 of 10, held-out ten no misses (`evidence/trigger-run.md`); caveat above | pass |
| A `design` lens run reports a misplaced contract in a paid run | scenario `misplaced-contract`: score 1.0, the bare input scores 0 (`evidence/scenario-runs.jsonl`, run 80be61faea24) | pass |
| Byte budgets hold | see section 6 | pass |

Scaffold probe (S6): a fresh scaffold installs `icontract==2.7.3` and passes `make check-all`
(`evidence/scaffold-probe.md`).

## 6. Measurements

| Target | Measured | Result |
|---|---|---|
| Skill body plus references at most 8,192 bytes | 4,429 + 0 | pass |
| `cosmic-python` prose at most 24,550 | 24,483 | pass |
| `epic-planning` prose at most 24,502 | 24,205 | pass |
| `meaningfy-code-review/SKILL.md` grows at most 400 | 10,435 to 10,742, +307 | pass |

## 7. Left open

- Issue #784 holds the floor findings of all four stages.
- `invariant-trace` (the trace check, DEC-11) is the follow-up EPIC, to start after this one is archived.
- `openspec validate contracts-in-code --strict` reports 0 errors and long-requirement warnings only; the strict flag exits 1 on them. They date from the plan.
- The production on/off setting for contracts is left to each project's own `DEC-`, as the plan says.

## 8. Your answer

Reply `accept contracts-in-code` or `reject contracts-in-code: <what is wrong>`.
