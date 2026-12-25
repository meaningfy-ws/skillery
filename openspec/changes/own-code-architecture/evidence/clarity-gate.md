# Clarity gate

run 1, 2026-12-25, 8.9/10, fail
run 1, 2026-12-25, gap check of 8.9/10: 4 of 4 gaps closed, pass
run 1, 2026-12-25, change check of 8.9/10: 2 of 2 parts sound, pass

Both inline, by the planner, as SMALL asks. The PLAN was attacked inline before run 1.

## Run 1

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 9 |
| Specificity | 0.20 | 8 |
| Consistency | 0.15 | 9 |
| Structure | 0.15 | 10 |
| Disambiguation | 0.15 | 9 |
| Reference clarity | 0.10 | 9 |

Items 1 to 9, 11 and 13 hold. Gaps:

1. Item 12: A-2 and task 1.1 pointed to "the commands of `inputs/round1.md`", which lists figures and no command.
2. Item 1: D-7 and task 2.2 said "one command" for each rule and named none.
3. Item 10: the *Home* cell of INV-1 and INV-2 named a table, and did not say why it is neither a model nor a service.
4. Item 14: row A-7 of the assumptions table was a duty of task 1.2, not an assumption.

## Gap check

1. Closed: A-2 names its three measurements, and task 1.1 reuses the table's "Checked by" cells.
2. Closed: D-7 names how XC-1 and XC-2 are measured.
3. Closed: both *Home* cells say that the table is held by the test and that the change has no model or service.
4. Closed: row A-7 is removed; the duty stays in task 1.2's *Keep*.

## Change check

After the lead's cross-check (check 4, row 1): D-4 and task 1.2 now say how the test passes mypy at
Python 3.10. Both parts read against the checklist: the choice, its reason and its trap are in D-4,
and task 1.2's *Keep* and *Done when* name the check.

## The attack, before run 1

Six counterexamples, each folded into the PLAN:

| Counterexample | Became |
|---|---|
| A row naming a folder and a file inside it counts the file twice | D-1: two paths of one row are no fault |
| A temporary tree has no `pyproject.toml` | D-4: such a tree has no shipped tool |
| A bundle row has no path, so "shipped" cannot be judged | D-1: a row with an empty `package` is judged only by fault 5 |
| The repository-wide test is red from task 1.2 to 1.5 | it is written in task 1.5 |
| A scratch file that git ignores fails the test on one machine | error matrix: remove it or give it a row |
| The context diagram would need GitHub and Claude Code, which are no rows | D-6: stakeholders and nodes only |
