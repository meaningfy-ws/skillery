# Hand-over: context-economy, after stage 3

## Done
Stage 3, PR to develop (merged by the merge command after this note): 44 skill and 18 agent descriptions cut to 250 characters or fewer (tasks 3.1 to 3.22); INV-1 to INV-3 pass against `5d3bd8a1` (evidence/start-up-probe-2026-12-17.md); `make validate` green at afae5632 (CI's roadmap-drift failure fixed by `make roadmap`).
Merged PRs of this EPIC: #676 (stage 1), #677 (stage 2).

## Decided since the PLAN
Delivery decision 7 in evidence/decisions-log.md: the design's probe decision assumed 43 of 44 edited skills have a near-miss probe; 30 of 44 do; only `vault-planning`'s was added, the other 13 are the owner's call. Review warnings under the floor are listed there too. `rule-learner` keeps "in any session" because tests/test_rulebook.py requires it.

## Open
Owner: add the 13 missing near-miss probes (delivery decision 7) and restore any cut trigger the floor list names? Neither blocks stage 4.

## Next
Stage 4, task 4.1 then task 4.2. Read first: tasks.md §4, design.md (the probe decision and the error matrix), evidence/start-up-probe-2026-12-17.md (the INV-1 to INV-3 output stays; add the four probes). S-after's worktree is at the stage 4 branch head, so merge origin/develop first.

## Prompt
On feature/context-economy: Start on sonnet (guardrails §5). Act as the team lead. Deliver stage 4 of openspec/changes/context-economy from handover.md. Stage branch: `git fetch origin && git merge --ff-only origin/develop` first.
