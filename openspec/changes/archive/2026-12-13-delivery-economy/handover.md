# Closing note: delivery-economy (archived 2026-12-13)

## Done
- Stage 1, merge policy: PR #459. P-0009 restated (O-3): PR #468.
- Close (§4 of `tasks.md`): the deltas split, the stage 1 docs, this archive, in one PR.
- Closed by stage 1: #451, #407, #395, #412. Carried by `test-control`: #360 (stays open).

## Where the rest went
- Stage 2 and its deltas (`pr-review-modes`, the review parts of `epic-delivery`):
  `openspec/changes/review-restructure/`, which starts after `workflow-engine` is archived.
- Stage 3 and its deltas (`test-control`, `test-strategy`, `lean-project-templates`,
  `subagent-dispatch`): `openspec/changes/test-control/`, which starts after `role-rules` is archived.
- The moved MODIFIED requirements carry the final text of all stages, so they apply on top of the
  living specs this archive writes. Neither target change has a `proposal.md` yet, so `openspec
  validate` does not see their deltas until they are shaped.

## Open
- `tests/features/epic-delivery.feature:118` ("watch-and-merge command"): task 2.6 of
  `review-restructure`.
- The `apply` criterion of `epic-delivery.workflow.json` still names green CI; `review-restructure`
  task 2.3 rewords it for the merge policy (noted in `docs/environment/navigator.md`).
- Follow-up, not gated: read the DEC-8 measure on the next two delivered EPICs.

Retrospective counts: [`evidence/retro-2026-12-13.md`](evidence/retro-2026-12-13.md).
