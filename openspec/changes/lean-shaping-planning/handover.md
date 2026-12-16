# Hand-over: lean-shaping-planning, stage 4 delivered, EPIC close next

## Done
Stage 4. Task 4.1, one PR per migrated id: `stage-sessions` (#617), `roadmap-status-label` (#618;
delivered in 8179cb04, acceptance and archive open), `context-economy` (#619), `orca-binding`
(#620), `workflow-contract` (#621), `evidence-scope` (#622), `evaluate-catalogue` (#623),
`dependency-lint` (#624), `scenario-runner` (#625), `commercial-portfolio` (#626),
`roadmap-dates` (#628). `branch-discipline` needed no migration: develop parked it into
`roadmap-lead` and deleted its PLAN (PR #629 closed unmerged, D-25).
Tasks 4.2 and 4.3 (this PR): `design_budget`, `design-budgets.json`, `.design-budget-exempt` and
`.lean-migration-pending` with the code that read it are gone; `test_no_exempt_lists` guards INV-1;
the legacy check names are 48. Issue #613 item 5 closes with it.

## Decided since the PLAN
D-20 to D-28 (`evidence/decisions-log.md`, Delivery decisions).

## Decisions to vet at the EPIC close
- D-24: `commercial-portfolio` migrated active although its DEC-15 says deferred (its log holds
  the conflict).
- D-25: the owner's VERY LARGE raise for `branch-discipline` never reached develop (parked, #629
  closed); confirm no trace is wanted.
- D-28: the epic-end review was read inline by the lead, not by review agents.

## Open
None. The flaky `mods/navigator/lib/gate-check.test.ts:116` belongs to the mod owner.

## Next
The EPIC close, in this order: accept (`evidence/acceptance.md`; vet the decisions above), docs
(`technical-writing`: the CHANGELOG line and any page naming the lists), archive
(`spec-stewardship`). Regenerate the roadmap pages with `make roadmap` before the merge check.

## Prompt
On `feature/lean-shaping-planning` (up to date with `develop`), start on opus (guardrails §5). Act as the team lead. Run the EPIC close of openspec/changes/lean-shaping-planning from handover.md: accept, docs, archive.
