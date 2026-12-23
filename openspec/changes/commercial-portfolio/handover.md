# Hand-over: commercial-portfolio, after the owner verdict

## Done

Stage 5, PR #901 (merged). Owner verdict 5.5 (D-27): an unsourced recommendation sentence is not a
commercial fact; the demo is accepted. Tasks 4.1, 4.4, 5.3 and 5.5 are ticked; every build box is ticked.
The verdict is recorded by PR #902 (merged by the merge command after this note).
Merged PRs of this EPIC: #593, #605, #780, #861, #889, #901, #902.

## Decided since the PLAN

D-22 to D-27 (`evidence/decisions-log.md`, *Delivery decisions*).

## Open

none

## Next

Close: `evidence/acceptance-report.md` is in the close PR, which waits for the owner's `accept
commercial-portfolio` or `reject commercial-portfolio: <text>` and is not merged before. On accept:
add the verdict to `evidence/acceptance.md`, merge it after the local gates, then the docs stage,
the archive and the close-out. Held on the owner: OT-1 to OT-11 before the
archive (RISK-10); D-23 and the citing unit of protocol step 7 (issue #862) stay as recorded.
Before the archive, `openspec validate commercial-portfolio --strict` warns that one requirement text in
the `sales-method-ownership` delta is over 500 characters.

## Prompt

On `feature/commercial-portfolio`: act as the team lead for `openspec/changes/commercial-portfolio`.
Start on sonnet. Read this note and the decisions log; take the close step named under *Next*.
