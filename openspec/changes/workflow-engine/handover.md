# Hand-over: workflow-engine, after stage 1

## Done

Tasks 1.1 to 1.5: the spikes (`evidence/spikes.md`), the engine comparison
(`inputs/research-engines.md`) and the transcript fixtures. No product code.

## Decided since the PLAN

DD-1 to DD-9 in `design.md`, *Delivery decisions*.

## Open

- **Task 1.6, the harden-or-replace decision, is the owner's.** Stage 2 does not start before it.
  The options and the lead's recommendation are in DD-1.
- The owner may overrule DD-7: prompts in Orca count as a person's, although an agent can send one.
- Nobody looked at the Orca window to confirm that `systemMessage` is not shown (DD-5).

## Next

When the owner chooses to harden as planned: record it in `design.md` (D-15), tick 1.6, then stage 2,
task 2.1 first. Module only, or replace: back to shaping before any code.

## Prompt

Deliver stage 2 of `openspec/changes/workflow-engine` as the team lead. Read `handover.md`, then the
*Delivery decisions* of `design.md`. Stop if task 1.6 is not ticked.
