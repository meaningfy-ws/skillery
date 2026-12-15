# Hand-over: lint-contract, after stage 1

## Done
Stage 1 (tasks 1.1-1.9, the contract and its harness), PR merged by the merge command after this note. Full gates green at 1d0117c1 (make validate, make validate-spine 70/70; make lint 2.94 s). Review (correctness, design): no Critical finding. Checker: 9 of 9 tasks met; the two gaps it found (INV-5 registry-error test, finding text line) were fixed once, see D-12.
Merged PRs of this EPIC: none before this one.

## Decided since the PLAN
D-12 (design.md, Delivery decisions). Under the floor, not fixed: `due` accepts loose ISO forms; a stale `.gates/lint.json` survives a registry error; three spec requirement texts exceed 500 characters (`openspec validate --strict` warns).

## Open
None blocking.

## Next
Stage 2: probe coverage on the contract, docs (tasks 2.1-2.3). Read first: tasks.md stage 2, design.md D-6 and D-7.

## Prompt
Act as the stage coordinator of lint-contract stage 2. Branch feature/lint-contract, worktree lint-contract, brought up to date with origin/develop. Load epic-delivery and follow its stage loop. Stage 2 is the last build stage: the epic-end review applies. Check gh pr list before starting.
