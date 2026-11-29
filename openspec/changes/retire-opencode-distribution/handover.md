# Hand-over: retire-opencode-distribution, after stage 1

## Done
Stage 1 (tooling, tasks 0.1–1.7), PR #398, merged by the watch-and-merge command after this note.
Five single lenses found 0 Critical; the checker passed it; P1 was empty.

## Decided since the PLAN
None. The 13 findings under the floor are listed in PR #398's body.

## Open
- GitNexus reports the index as 102 commits behind even after `npx gitnexus analyze`, so at
  stage 1 the impact step fell back to reading the code. Re-try the index at stage 2's start.
- The developer granted commit, push and merge for this EPIC (merge on green CI only).

## Next
Stage 2, task 2.0, then 2.1–2.6 (the stage-1 carry-overs are in 2.1, 2.3 and 2.5). Read first:
tasks.md §2, design.md D-3, D-4b, D-5 and D-6 (stage-2 form of P1), specs/distribution/spec.md
*opencode is retired*. Mark the stage `risk=recorded` only if a RISK row names its files
(RISK-2 does: other changes' text).

## Prompt
Act as the team lead. Deliver stage 2 of openspec/changes/retire-opencode-distribution from
handover.md.
