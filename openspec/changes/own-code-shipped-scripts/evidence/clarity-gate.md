# Clarity gate

run 1, 2026-12-25, 8.5/10, fail
run 1, 2026-12-25, gap check of 8.5/10: 10 of 10 gaps closed, pass

Run 1 by the named agent `gate-runner`, as LARGE asks; the gap check inline, by the planner. The
PLAN was attacked by the named agent `plan-attacker` before run 1.

## Run 1

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 7.5 |
| Specificity | 0.20 | 8.5 |
| Consistency | 0.15 | 9 |
| Structure | 0.15 | 9.5 |
| Disambiguation | 0.15 | 8 |
| Reference clarity | 0.10 | 9.5 |

Items 2, 3, 4, 6, 8, 9, 11, 12, 13 and 14 hold. Gaps:

1. Items 1 and 5: D-2 step 1 named no command, and the lists hide the findings it asks for; a task with two test files had no rule.
2. Item 10, invariants clause: INV-3's update path had a test only for scripts that build an argument parser; 21 scripts read `sys.argv` themselves.
3. Items 1 and 5: task 25.2 pointed `--scripts-dir` at a folder of the wrong layout, and named no command, repository or stop.
4. Items 1 and 7: a Clean task's "Done when" did not ask that the findings are gone.
5. Item 10: the first scenario named no test and was not `@manual`.
6. Item 10: the accepted scenario "`make validate` passes on a fresh scaffold" was dropped.
7. Item 1: RISK-4's check against a script's lowest Python was an instruction with no step.
8. Item 1: `prepare_model.py` and `config_resolver.py`, both copied, had no changelog task.
9. Item 1: task 1.1 was to give A-4's verdict, which task 1.2 measures; 1.2 had no stop rule.
10. Item 7: two passages read twice (the stub's exemption in D-6; "there" in task 16.3).

## Gap check

1. Closed: D-2 step 1 gives the Ruff and mypy commands that lift the lists, both tried on `decide_action.py` (3 findings, 4 errors, as in the baseline); step 2 says one run per test file; A-1's falsifier covers the commands.
2. Closed: D-2 step 3 gives every script a command-line test, for a parser and for `sys.argv`; INV-3's row names it.
3. Closed: task 25.2 gives the staged layout, the full command, and that the owner ends the run at the merge step. The scratch repository and the headless command are the owner's, asked in the closing round.
4. Closed: the Clean form's "Done when" asks that the two finding commands report nothing in the task's scope but held findings.
5. Closed: the scenario is `@manual`, run in task 2.2 and in the owner's demo.
6. Closed: a `@manual` scenario and task 17.5 validate a fresh scaffold.
7. Closed: D-3 step 5 starts the script at its lowest Python; tried on `check_stack.py` at 3.8.
8. Closed: task 6.4, and the "Done when" of 14.8 covers every copied file.
9. Closed: A-4's verdict is task 1.2's, with the stop.
10. Closed: both passages rewritten; 16.3 names the file and the command.

## The attack, before run 1

Twelve counterexamples, each folded into the PLAN:

| Counterexample | Became |
|---|---|
| The unattended demo runs the installed release, not the cleaned scripts | task 25.2 stages the closing commit and records the paths that ran |
| A changed scaffold check makes the setup manifest stale | the Delist form runs `make bundles`; an error-matrix row |
| A class marked as an expected failure fails on its passing tests, and passes on a forgotten fixture | D-6: one test, `raises=AssertionError` |
| `_Tool` cannot be built and `_NoScanner` never refuses | D-6: `_Tool` is out; a stub skips the test of a promise it cannot keep |
| `check_stack.py` promises Python 3.8 | D-3 steps 3 and 5; task 1.1 records each lowest version |
| "No survivor" contradicts the waiver, and the fallback pin had no second check | the Clean form and the error matrix's second row |
| DEC-3 says the pins are merged before the cleaning | D-7: a pins pull request, then a cleaning one |
| INV-3 dropped the command line | INV-3 and D-2 step 3 |
| The adapters have a check against real platforms | task 13.9 reuses `make platform-roundtrip` |
| No test runs the example steps; `changed.py` is tested elsewhere | tasks 16.3, 16.4 and 16.5 |
| The type list names modules, not lines | D-2 step 1 and D-4 |
| A held finding made a fourth file of some Clean tasks | the Delist task writes the held findings into `EV/pinning.md` |
