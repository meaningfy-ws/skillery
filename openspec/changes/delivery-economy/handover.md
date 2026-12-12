# Hand-over: delivery-economy, after the PLAN and before stage 1

## Done
EPIC and PLAN: [`proposal.md`](proposal.md), [`design.md`](design.md), [`plan-tables.md`](plan-tables.md),
[`tasks.md`](tasks.md), spec deltas for seven capabilities, eight `.feature` files signed off by the
owner. Clarity gate 9.2, run 2 ([`evidence/clarity-gate.md`](evidence/clarity-gate.md)). No task started.

## Decided since the PLAN
- O-1 is written into `workflow-engine` (its D-3, task 2.4 and one scenario): the gate key leaves out
  the hand-over note.

## Open
- O-2, before task 3.8: the cost and approval of the baseline.
- O-4, before task 3.4: a stopping rule for a builder's task (`inputs/qa.md`, Q26).
- O-3 is answered; the rule pull request that restates P-0009 is not written.
- Order: stage 1 waits for nothing; stage 2 for `workflow-engine` task 4.1; stage 3 for
  `agent-runtime` stages 2 to 4, which has no PLAN yet.

## Next
Stage 1 (tasks 1.1 to 1.7), on a feature branch off `develop` once the planning branch has merged.

## Prompt
Act as the team lead. Deliver stage 1 of openspec/changes/delivery-economy from its handover.md.
Commit nothing and push nothing without my yes.
