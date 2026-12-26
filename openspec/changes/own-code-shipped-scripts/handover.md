# Hand-over: own-code-shipped-scripts, after stage 4

## Done
Stage 4 (tasks 4.1 to 4.6), PR #1125 (merged by the merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4). Gate: make validate and make validate-spine PASS on 21e0966, the second merge of `develop` (D-26). Six codes stay in the keys of `platform_state`: `TID251` in the three adapters and `secrets.py`, `BLE001` in `cli.py`, `PLR0913` in `services.py`. `Refused` stays importable as an alias of `RefusedError`. Builders in one shared worktree stop when the lead's commit moves the head: the brief should allow the lead's commits outside the builder's files (D-22).

## Decided since the PLAN
D-20, D-21, D-22, D-23, D-24, D-25, D-26 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 5, task 5.1 (the scaffold's records checks). Read first: tasks.md preamble and §5; in design.md the decisions headed "A task removes its codes from the list first, then fixes", "A changed line with no test gets one first" (with D-11), "The comparison report" and "What cleaning a file means", and assumption A-5 (`make bundles` renews `quality/setup-manifest.json`; the changelog line names each changed file that a scaffold copies); evidence/compare-4.md.

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 5 of openspec/changes/own-code-shipped-scripts from handover.md.
