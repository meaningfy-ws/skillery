# Hand-over: head-to-tail-flow, at the close

## Done
The acceptance report, evidence/acceptance-report.md (task 4.2), on the close PR "docs: head-to-tail-flow acceptance report". It says that the pass rule is not met (D-7, D-43).
Merged PRs of this EPIC: #983, #992, #998, #1001, #1002.

## Decided since the PLAN
D-10 to D-43 (evidence/decisions-log.md, Delivery decisions).

## Open
The owner's answer on the close PR: `accept head-to-tail-flow` or `reject head-to-tail-flow: <what is wrong>`. Until then nobody merges that PR or writes evidence/acceptance.md.

## Next
On accept: evidence/acceptance.md, the local gates, merge the close PR; then the docs stage, the archive and the close-out. Before the archive: issue #999, S4-W1 (a sentence of the spec delta has no rule behind it).
On reject: log it in evidence/decisions-log.md and plan a fix stage.
Not part of the close: the new change for the architecture rows (D-43), shaped in its own session, which the coordinator raises; the note for its seed is in the report, section 7.
Keep `~/walks/` until the owner has seen the built applications (report, section 5).

## Prompt
On feature/head-to-tail-flow: Start on opus (guardrails §5). Act as the team lead. Read handover.md of openspec/changes/head-to-tail-flow and the owner's answer on the close PR. On accept, run the rest of the close (epic-delivery, references/stage-loop.md, *The close*); on reject, plan the fix stage.
