# Hand-over: own-code-shipped-scripts, after stage 3

## Done
Stage 3 (tasks 3.1 to 3.4), the stage PR (merged by the merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2). Gate: make validate PASS on 6457f32. `TID251` stays in the key of `adapters/git.py` and `BLE001` in that of `adapters/roadmap.py` (D-5). `Unavailable` stays importable as an alias of `UnavailableError`.

## Decided since the PLAN
D-18, D-19 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 4, task 4.1 (`platform_state`). Read first: tasks.md preamble and §4; in design.md the decisions headed "One contract suite per port", "A task removes its codes from the list first, then fixes", "A changed line with no test gets one first" (with D-11), "The comparison report" and "What cleaning a file means"; evidence/compare-3.md.

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 4 of openspec/changes/own-code-shipped-scripts from handover.md.
