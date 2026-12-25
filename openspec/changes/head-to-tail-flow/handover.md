# Hand-over: head-to-tail-flow, after stage 4

## Done
Stage 4, PR #1002 (draft, not merged: see Open). The second and the third walk both fail the pass rule (evidence/measure.md, *Compared*; all times are from a loaded machine).
Merged PRs of this EPIC: #983, #992, #998, #1001.

## Decided since the PLAN
D-10 to D-38 (evidence/decisions-log.md, Delivery decisions).

## Open
Question for the owner (design.md, *A break and what happens to it*, makes it a scope change): the last walk the pass rule allows ended `stopped` and asked two questions again (evidence/breaks.md, *After the third walk*: B-1, B-5, B-12). Does the change close as it is, reported as failed?
Option A, recommended: merge PR #1002 and close with a report that says the pass rule is not met; B-12 becomes `not done: outside skillery`, B-1 and B-5 stay as known limits. The fixes are text, held by tests, and revert with the merge commit.
Option B: allow one more rework and walk, with the tool's ten-minute limit on background work lifted. It changes the walk's fixed command and the pass rule.
Option C: do not merge stage 4; the rules stay as stage 3 left them.

## Next
After the answer: log it as a D-n, mark PR #1002 ready and merge it (option A). Then the close, in a fresh session: evidence/acceptance-report.md (task 4.2, D-37).
The report names: the three walks side by side; each break with what fixed it or why not; the DEC-3 candidates not done; the low-code fixes as proven by scenario only and the low-code trial not run (D-15); the update and delete paths of INV-3 as not exercised; the final text of task 4.3 as used by no walk (D-35).
The built application: `~/walks/kept/after/repo` (second walk, accepted) and the unmerged branch in `~/walks/head-to-tail/after-2/repo/.worktrees/parcel-list` (third walk; it passes the three checks but has one Critical review finding not fixed: with a read-only data file every mark fails). Keep `~/walks/` until the owner has seen them.
Before the archive: issue #999, S4-W1 (a sentence of the spec delta has no rule behind it).

## Prompt
On feature/head-to-tail-flow: Start on opus (guardrails §5). Act as the team lead. Read handover.md of openspec/changes/head-to-tail-flow. With the owner's answer to Open, merge PR #1002, then run the close: the acceptance report.
