# Hand-over: role-rules, after stage 1

## Done
Stage 1, PR #511 (merged by the merge command after this note): the spawn, bypass and kill role
rules run in the navigator hook, spawn and bypass in mode `warn`. Review: five single lenses
(`risk=recorded`), two Critical accepted and fixed (D-24, D-25), one checker; its two evidence gaps
closed by the lead (D-26).

## Decided since the PLAN
D-15 to D-26 in `plan-tables.md` T-4, with who and the undo. D-16: merged under P-0009
(`merge-ready.sh local-gates`, admin merge pinned to the head), overriding "merge only on green CI"
(#415). Rebased onto `review-restructure` stage 2, which landed first (one CHANGELOG conflict).

## Open
Findings under the floor (T-4). Three todos under 1.18 in `tasks.md`: the rules-first lead block
against the role-inventory scenario (a skillery issue), the model run of the `spawn-model` warn after
the next release, the two `implementer.feature` scenarios not run. `evidence/drafts.md` (the switch
issue and the closing notes for #327, #441, #446) waits for the owner's yes; nothing is posted.

## Next
Stage 2, test control (tasks 2.1 to 2.12, old DE 3.1 to 3.8), on a new branch off `develop`. Read
first: `tasks.md` §2, `design.md` D-8 to D-13; builder denials are entries in `role-inventory.json`
matched by stage 1's `deniedCommands` (D-8).

## Prompt
Act as the team lead. Deliver stage 2 of openspec/changes/role-rules from handover.md, then close
3.1 (archive by spec-stewardship).
