# Hand-over: head-to-tail-flow, after stage 4

## Done
Stage 4, PR #1002, the last build stage. The change closes as failed (D-43): the second, third and fourth walks do not meet the pass rule (evidence/measure.md, *Compared*; all times are from a loaded machine). Full gates are green on 1b5468c.
Merged PRs of this EPIC before it: #983, #992, #998, #1001.

## Decided since the PLAN
D-10 to D-43 (evidence/decisions-log.md, Delivery decisions).

## Open
None.

## Next
The close, in a fresh session: evidence/acceptance-report.md (task 4.2, D-37).
The report says that the pass rule is not met, and names: the four walks side by side; each break with what fixed it or why not, the open ones as known limits (evidence/breaks.md, *After the fourth walk*); the DEC-3 candidates not done; the low-code fixes as proven by scenario only and the low-code trial not run (D-15); the update and delete paths of INV-3 as not exercised; the rules of `architecture` that the fourth walk did not test.
A new change puts the rule for the architecture rows where planning reads it (D-43). It is shaped in its own session, which the coordinator raises; the close does not shape it. For its seed: moving the rule may not be enough, as the second walk read an earlier form of it and still missed one row, and no walk has tested the present form.
The built application: `~/walks/head-to-tail/after-3/repo` (fourth walk, accepted, start with `make run`); also `~/walks/kept/after/repo` (second walk, accepted) and the unmerged branch in `~/walks/kept/after-2/repo/.worktrees/parcel-list` (third walk; it has one Critical review finding not fixed: with a read-only data file every mark fails). Keep `~/walks/` until the owner has seen them.
Before the archive: issue #999, S4-W1 (a sentence of the spec delta has no rule behind it).

## Prompt
On feature/head-to-tail-flow: Start on opus (guardrails §5). Act as the team lead. Read handover.md of openspec/changes/head-to-tail-flow. Run the close: write the acceptance report, which says that the pass rule is not met.
