# Hand-over: agent-runtime, after the EPIC and before the PLAN

## Done
The EPIC is shaped: [`proposal.md`](proposal.md), LARGE, stages 2 to 4, all shaping questions answered
([`inputs/qa.md`](inputs/qa.md)). The text of the old stage 1 is gone (re-shape log, 2026-12-12). No
`design.md`, no `tasks.md`, no spec deltas. `make validate-spine`, and the CI job of that name, fail
on this change until it has its deltas; it is the only open change that fails.

## Decided since the PLAN
none (there is no PLAN yet).

## Open
- **Order** (DEC-1). Stages 2 and 3 wait for nothing; stage 4 waits for `workflow-engine`. Stage 3 of
  `delivery-economy` waits for stages 2 to 4 here, and reads the inventory's path, its schema and how a
  hook tells a builder from the lead ([its D-10](../delivery-economy/design.md)).
- **Overlaps with `workflow-engine`, for the PLAN to settle.** Its T-1 already guards the archive and
  moves the existing spawn rule to the command hook (its DEC-13). Check what is left of the archive
  guard (CHK-137) in DEC-25 and *What Changes*, and extend that hook, never add a second one.
- **Spec deltas must not collide.** A MODIFIED requirement replaces the whole text at archive.
  `subagent-dispatch` and `epic-delivery` already have deltas in sibling changes, `drift-detection` in
  `workflow-engine`. Use ADDED where a sibling touches the same capability.
- **Four unknowns have a spike and a fallback:** the listing budget (DEC-7), `SubagentStart` injection
  (DEC-16), the type of `vault-planning` and `rule-learner` (*Open*), the superpowers licence (DEC-10).
- **From `evidence-scope`** (*Open* in the proposal): take or refuse its points on the wrapper and the
  audit.
- `evaluate-catalogue` scores some skills this EPIC edits; its tasks 2.5 to 4.2 are the window to avoid
  ([`evidence-scope` D-6](../evidence-scope/design.md#d-6)).

## Next
Derive the PLAN: [`epic-planning`](../../../skills/epic-planning/SKILL.md) steps 5 to 8. Read first:
`proposal.md`, `inputs/qa.md`, `inputs/seed.md`, `../workflow-engine/design.md` with its
`plan-tables.md` (T-1), `../delivery-economy/design.md` (D-10, D-12), the sibling `specs/`, and the
living specs this EPIC modifies (proposal, *Capabilities*). At LARGE: the attack by one fresh
subagent, then `clarity-gate` at 9 of 10 or above, at most two runs, logged in
`evidence/clarity-gate.md`.
Check: `make validate`, then
`npx --yes @fission-ai/openspec@1.4.1 validate agent-runtime --strict` (the pinned version; it wants
SHALL or MUST on the first body line of a requirement). `design.md` has a budget of 16384 bytes.

## Prompt
Act as the epic planner. Derive the PLAN for openspec/changes/agent-runtime from its handover.md: read
what it names, check each sibling's state first, write design.md, tasks.md and the spec deltas, and
stop when the clarity gate reaches 9 of 10 or the owner is needed. Commit nothing and push nothing
without my yes.
