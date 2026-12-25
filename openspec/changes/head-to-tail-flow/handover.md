# Hand-over: head-to-tail-flow, after stage 4

## Done
Stage 4, PR #1002 (draft, not merged: see Open). The second, third and fourth walks all fail the pass rule (evidence/measure.md, *Compared*; all times are from a loaded machine). Full gates are green on 8ae65a9.
Merged PRs of this EPIC: #983, #992, #998, #1001.

## Decided since the PLAN
D-10 to D-42 (evidence/decisions-log.md, Delivery decisions).

## Open
Question for the owner: the fourth and last walk (D-39) also fails the pass rule. It ended `complete`, lost nothing and used fewer operations and less time than the baseline. But it asked three questions again (all border cases; a fourth, near miss is not counted) and left seven rows out of the architecture records; the baseline had three and three (evidence/breaks.md, *After the fourth walk*). `complete` probably rests on words the operator added about the order of the list, and part of the saving on one screen built instead of two. The seven rows are missing because the rule for them stands in the `architecture` skill, which the agent never loaded. Does the change close, reported as failed?
Option A, recommended: merge PR #1002 and close with a report that says the pass rule is not met; the breaks still open become known limits. The fixes are text, held by tests, and revert with the merge commit.
Option B: as A, and shape a new change that puts the rule for the rows where planning reads it. That may not be enough: the second walk read an earlier form of the rule and still missed one row, and no walk has tested the present form.
Option C: do not merge stage 4; the rules stay as stage 3 left them.

## Next
After the answer: log it as a D-n, write it in the Outcome column of evidence/breaks.md, clear Open, mark PR #1002 ready and merge it (options A and B). Then the close, in a fresh session: evidence/acceptance-report.md (task 4.2, D-37).
The report names: the four walks side by side; each break with what fixed it or why not; the DEC-3 candidates not done; the low-code fixes as proven by scenario only and the low-code trial not run (D-15); the update and delete paths of INV-3 as not exercised; the rules of `architecture` that the fourth walk did not test.
The built application: `~/walks/head-to-tail/after-3/repo` (fourth walk, accepted, start with `make run`); also `~/walks/kept/after/repo` (second walk, accepted) and the unmerged branch in `~/walks/kept/after-2/repo/.worktrees/parcel-list` (third walk; it has one Critical review finding not fixed: with a read-only data file every mark fails). Keep `~/walks/` until the owner has seen them.
Before the archive: issue #999, S4-W1 (a sentence of the spec delta has no rule behind it).

## Prompt
On feature/head-to-tail-flow: Start on opus (guardrails §5). Act as the team lead. Read handover.md of openspec/changes/head-to-tail-flow. With the owner's answer to Open, merge PR #1002, then run the close: the acceptance report.
