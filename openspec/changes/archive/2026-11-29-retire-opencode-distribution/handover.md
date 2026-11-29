# Hand-over: retire-opencode-distribution, after stage 2

## Done
Stage 1 (tooling), PR #398, merged. Stage 2 (spine, docs, skills, rule, P3 lint, tasks 2.0–2.6),
PR #399, merged by the watch-and-merge command after this note. Five single lenses found 0
Critical; the lead raised one (a non-opencode paragraph deleted from `activity-tools.md`) and
restored it. The checker passed 5/5. P1 (stage-2 form) holds and P3 reports 0 hits.

## Decided since the PLAN
D2-1 to D2-6 in PR #399's body: the `activity-tools` requirement REMOVED and re-ADDED; P3
strips the note's filename before matching; the `parity-check` hook removed; P-0008 supersedes
P-0007; two more Purposes go to the archive notes; L4-W1 raised to Critical.

## Open
- RISK-2: `orchestrate-external-skills`, `generic-task-test-profiles` and
  `harden-checks-and-tests` still plan opencode work and cite the moved `dual-cli/` pages. Their
  owners re-baseline them before they are applied (P3 fails on any opencode text they add
  outside `openspec/`).
- Follow-up under the floor: `lint.opencode_retired` passes silently when `git ls-files` fails.
- GitNexus analyze fails with a buffer-pool memory error, so impact was read from the code.
- The developer's grant (commit, push, merge on green CI) holds until the EPIC ends.

## Next
After the merge: offer the acceptance demo (a skill author's path with no opencode in it) and
record it in `evidence/acceptance.md`; write `evidence/docs-owed.md`; archive with
`spec-stewardship`, applying the *Archive notes* of `tasks.md`.

## Prompt
Act as the team lead. Close openspec/changes/retire-opencode-distribution from handover.md:
acceptance demo, docs-owed, archive.
