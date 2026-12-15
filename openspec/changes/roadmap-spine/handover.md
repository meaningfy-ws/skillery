# Hand-over: roadmap-spine, after stage 2

## Done
Stage 2, PR 551: tasks 2.1 to 2.5 (`render`, `drift_errors` and `main` with `make roadmap`, the real
`openspec/roadmap.yaml` and the generated `docs/development/roadmap.md`, the `spec-stewardship` and
`epic-planning` method text, the README register row and the CHANGELOG line). Local gate
`PASS make validate @42508d6`; CI green. Epic-end review correctness and design: critical=0; the
verifier passed the stage (verdict=pass).

## Decided since the PLAN
- D-12 stage 2 review: critical=0, no fixer; warnings and nits go under the floor to issue #547,
  among them the cycle arrow (`a -> b -> a` against the spec's `A → B → A`) and the unrendered
  `Position.note` (`gate log unread`). In `design.md` under Delivery decisions.

## Open
None of these blocks the archive.
- OT-1: the owner validates DEC-1 to DEC-10 and the four group names.
- OT-2: the owner checks that the views render on GitHub, on PR 551.
- OT-4: dates, later.
- Follow-ups under the floor: #547.
- RISK-4: run `make roadmap` when develop ticks a change before the merge.

## Next
The acceptance verdict and the archive of roadmap-spine (`spec-stewardship`, `archive`); no build
stage remains. The later EPICs `roadmap-dates` and `roadmap-projection` start after the archive.

## Prompt
Act as the team lead. Close roadmap-spine: run its acceptance, docs check and archive from handover.md (spec-stewardship), on feature/roadmap-spine.
