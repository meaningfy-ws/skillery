# Hand-over: generic-task-test-profiles, after stage 1

## Done
Stage 1 (the reader), tasks 1.0 to 1.8, PR #439, merged by the coordinator session
(`agent-skills-e0`, P-0009) after this note.

## Decided since the PLAN
D-52, D-53, D-54, D-55, D-56, D-57 (design.md, after D-51). The owner's task 1.0 answers: D-19
(bar kept), D-21, D-25.

## Open
- Task 2.11 (D-57): the brief gains one line, then the planted-flaw check runs once more, blind.
- Before the archive: rebase on `develop` and reconcile the `test-strategy` delta with
  `openspec/specs/test-strategy` as archived by `activity-test-profiles` (PR #437).
- After the archive: tell `orchestrate-external-skills` (its stage 2 waits on this EPIC, DEC-21).
- Floor findings of stage 1 left as they are: PR #439, *Delivery decisions*.

## Next
Stage 2, task 2.0 then 2.9 (the `meaningfy-voice` trigger run needs the owner's approval of the
estimate first). Read first: tasks.md § 2, design.md D-2, D-3, D-5, D-11, D-12, D-31, D-38, D-57,
the spec deltas `sales-method-ownership`, `legal-contract-practice`, `company-voice`,
`executive-communication`. The planted-flaw runner pattern: `evidence/planted-flaw.md`, *Setup*
(neutral directory names, D-56).

## Prompt
Act as the team lead (epic-delivery). Pull develop, then deliver stage 2 of
openspec/changes/generic-task-test-profiles from handover.md, in a new worktree off develop on a
new branch, the main checkout's .venv and node_modules linked in. Do not merge: when the PR is
ready, write "make validate green on <head sha>" in its body and send the PR number to the
coordinator session.
