# Clarity gate

run 1, 2026-12-25, 8.5/10, fail
run 1, 2026-12-25, gap check of 8.5/10: 10 of 10 gaps closed, pass
run 1, 2026-12-26, 8.2/10, fail
run 1, 2026-12-26, gap check of 8.2/10: 8 of 8 gaps closed, pass

The two lines of 2026-12-25 score the held PLAN, which commit 3155e8be keeps; its tables are in
this file's history. The lines of 2026-12-26 score the PLAN derived again after the re-shape, at
MEDIUM. Run 1 by the named agent `gate-runner` and the attack by the named agent `plan-attacker`,
each an independent subagent, as the coordinator's task asks at any appetite; the gap check
inline, by the planner, on the listed gaps only. Neither subagent ran a command. The scenarios
got no sign-off (rule R-0033).

## Run 1, 2026-12-26

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 8.0 |
| Specificity | 0.20 | 8.0 |
| Consistency | 0.15 | 7.0 |
| Structure | 0.15 | 9.5 |
| Disambiguation | 0.15 | 7.5 |
| Reference clarity | 0.10 | 9.5 |

Items 2, 6, 8, 11, 12, 13 and 14 hold. Gaps:

1. A-2's falsifier was "the guard prints a finding for `ruff.toml`"; a passing guard prints one too (`lifted by D-n`).
2. D-6, the Context, INV-4 and the baseline said 19 implementations; D-6's table has 18 cells.
3. INV-4's create path named no test and was written as "not guarded".
4. The present-test file was named by script; `models.py` exists in both packages.
5. D-5 said a code stays only by a "stays" cell; tasks 2.3 and 8.3, RISK-7 and an error-matrix row let a structure code stay with no rule for when.
6. No row of D-4 checked "no key added" or "no `noqa`, `type: ignore` or `Any` added".
7. The scenario of INV-2 is read by the lead and was not `@manual`.
8. One sentence of D-2 read twice.

## Gap check, 2026-12-26

1. Closed: A-2 is falsified when the guard exits other than 0 or its `ruff.toml` line does not end in `lifted by D-2`.
2. Closed: 18 pairs of port and implementation in D-6, the Context, INV-4, the feature file and the baseline; a class of two ports has one test class per port.
3. Closed: INV-4 covers the 18 named pairs; its create path is `none`, a new implementation being outside the EPIC (D-6, "Not").
4. Closed: D-3 names the file, `tests/test_<package>_<module>_present.py` in a package, one per cleaned file; `PIN` and the scenario point to D-3.
5. Closed: D-5 gives three routes and no other (a "stays" cell; a line no test or mutant reaches; RISK-7's cut, decided by the lead between stages); tasks 2.3 and 8.3, RISK-7 and the error-matrix row cite them.
6. Closed: D-4's row "List and silencers", with both commands.
7. Closed: the scenario is `@manual`, shown by the lead's reading.
8. Closed: the sentence is rewritten.

## The attack, 2026-12-26, before run 1

Eleven counterexamples, each folded into the PLAN:

| Counterexample | Became |
|---|---|
| The gate's probe test needs a listed file with `PLR2004`; the EPIC removes them all | DEC-7, D-10, task 13.2 |
| D-4's "no skip added" contradicts the skips of D-6's stubs | the Tests row counts the contract files apart |
| The success measure said 0 keys while codes stay | the measure names the files of `evidence/close.md`; D-5's closing rule |
| A subcommand's help text can change unseen | D-4's Help text row covers each subcommand |
| A-2's trial did not run the guard itself | A-2 names the guard's own command |
| The comparison with the installed release came once, at the end | D-9 runs at the end of stages 10, 12 and 13, from a non-red base; RISK-1 narrowed |
| `I001` in the scripts comes from the `tomllib` fallback | D-5's row, task 1.4 |
| The Imports command dropped the file headers | D-4's command keeps them |
| Several tasks named no test file for their script | tasks 7.1, 10.1, 11.1, 12.1 and 13.1 name it |
| Coverage sees no line of a script that tests start as a process | tried on `stop-gate.py` (0 of 161 lines); D-3: the mutation run takes its place |
| The base moves when `develop` is merged in | `<base>` is `git merge-base origin/develop HEAD` |

Found sound by the attacker: the guard accepts D-2's line where it stands; the setup manifest is
generated; D-6's classes exist and can be imported; D-9's options exist.
