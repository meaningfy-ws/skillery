# Hand-over: stage-sessions, after stage 3 (last build stage)

## Done
Stage 3, PR #527 (merged by the merge command after this note): tasks 3.1 to 3.12. Agents
`plan-attacker`, `gate-runner` and `verifier` (renamed from `checker`) with the inventory, workflow
JSON, fixtures and bundles; `team-lead`, `epic-planner`, `implementer` and `code-reviewer` follow the
new rules; the navigator mode defaults to loose (D-39, owner request); changelog. Full gates
`PASS make validate @aae90c2`; deep review (correctness, design, security) found one Critical group,
fixed once as D-40; the verifier passed with no findings.

## Decided since the PLAN
D-32 to D-40 (design.md, Delivery decisions). D-39 is beyond the PLAN: undo by restoring the strict
default. The `epic-shape` living spec lines 93 to 105 still describe the old shaping order (D-36).

## Open
- Not done: task 2.14 (D-27); the archive (3.12 names it, it follows this merge).
- Under the floor, from the review (one line each in design.md): `hook.mjs` is loose on a
  schema-invalid file and a cached loose beats a strict file; no signal when a spine repo runs
  loose; the `team-lead` tool drop has no decision line; D-7 text is copied in three places.
- OQ-2 re-measure with `token_anatomy.py` (owner); OQ-3 branch protection must allow `--admin`.
- The installed plugin (4.0.0) has no `verifier` agent type yet; the stage check ran as `checker`.
- The navigator warned on every commit (no `test-driven-development` skill loaded); `deviations.md`.

## Next
Accept, docs and archive in this session: the acceptance demo and `evidence/acceptance.md`;
`evidence/docs-owed.md` (about 20 docs still name the agent `checker`; the Quick Start example);
the review-cost record; `openspec validate stage-sessions --strict` and the archive.

## Prompt
Start on sonnet (guardrails §5). Act as the team lead. Run accept, docs and archive for
openspec/changes/stage-sessions from handover.md; first line `mark: change=stage-sessions phase=accept`.
