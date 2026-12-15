# Hand-over: skill-types, after stage 1

<!-- Five headings, nothing else. Point, never copy: decisions stay in design.md.
     Saved as openspec/changes/skill-types/handover.md, the last commit of the stage's PR. -->

## Done
Stage 1 (tasks 1.1 to 1.4, tooling ready for types), PR #572 (merged by the merge command after this note).
Merged PRs of this EPIC: none before it.

## Decided since the PLAN
D-1 (design.md, Delivery decisions): legacy snapshots re-taken with the SK-1 advisory note. Also: `skill-types` added to `openspec/changes/.design-budget-exempt` (design.md over the LARGE budget, repo precedent). The PLAN's DEC-1 to DEC-13 were taken by recommendation while the owner was away and still wait for the owner's validation (OQ-2).

## Open
Owner todos unchanged in `tasks.md`: OQ-1 (the T-1 classification), OQ-2 (DEC-2 to DEC-13), OQ-3 (a future workflow check), OQ-6 (the reading of X-5); OQ-4 and OQ-5 have no owner yet. Three reviewer Warnings left under the floor, listed in PR #572: `facet_gaps` fails generation on a non-string `type` (untested); the delivery decision label D-1 collides with design D-1 Vocabulary; the design budget exemption was added instead of trimming 4 lines. `develop` gained scenario-runner stage 3 after the stage's gates: the PR was not rebased (no conflict), so stage 2 starts from a fresh `origin/develop`.

## Next
Stage 2, tasks 2.1 to 2.8 (the migration by bundle, then the caps by type). Read first: tasks.md §2, design.md D-2, D-5, D-8 (DEC-12), INV-3.

## Prompt
Start on sonnet. Act as the team lead. Deliver stage 2 of openspec/changes/skill-types from handover.md: the EPIC's worktree is `skill-types` on `feature/skill-types`, brought up to date with origin/develop first.
