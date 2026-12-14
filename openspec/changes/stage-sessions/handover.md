# Hand-over: stage-sessions, after stage 1

## Done
Stage 1, PR #525 (merged by the merge command after this note): tasks 1.1 to 1.17. Quiet gate
wrapper, `merge-ready.sh local-gates` with advisory CI, `fresh_offer_at`, texts for one session per
stage, nightly validate run. Full gates `PASS make validate @f932376`; review set: three single
runs (correctness, design, security), checker once.

## Decided since the PLAN
D-16 to D-26 (design.md, Delivery decisions). D-25 lists the five fixes made as Critical; D-26 the rest under the floor.

## Open
- OQ-2 re-measure with `token_anatomy.py` one week after this merge; OQ-3 branch protection must allow `--admin` (owner).
- Under the floor, for a follow-up: a `.gates/last-pass` check so a `FAIL` sha cannot be merged (security 2, correctness 7); workflow-level `permissions: contents: read` in `validate.yml` (security 3); `workflows.md` example names `make check-all` where the repository target is `validate-quiet` (checker); the design review's nine notes (duplicated numbers in `guardrails` §5 and `workflows.md`, test names in `hygiene.test.ts`).
- The `nightly` label must exist before the first red night.
- Stage 2 runs under the new rules (one stage per session, `local-gates` default, no lead chores).

## Next
Stage 2, task 2.1. Read first: tasks.md §2, design.md D-6 to D-11, specs/epic-delivery and specs/epic-shape.

## Prompt
Start on sonnet (guardrails §5). Act as the team lead. Deliver stage 2 of
openspec/changes/stage-sessions from handover.md; first line `mark: change=stage-sessions phase=deliver stage=2`.
