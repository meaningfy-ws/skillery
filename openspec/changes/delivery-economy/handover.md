# Hand-over: delivery-economy, after the EPIC and before the PLAN

## Done
The EPIC is shaped: [`proposal.md`](proposal.md), LARGE, three stages, DEC-1 to DEC-13, all
shaping questions answered ([`inputs/qa.md`](inputs/qa.md)); twelve issues: #451, #407, #395, #412
(stage 1); #391, #392, #424, #385 (stage 2); #360, #363, #366, #367 (stage 3). No PLAN, no spec
deltas, no `design.md` or `tasks.md` yet. The branch `docs/shape-agent-runtime-and-delivery-economy`
is local and unpushed.

## Decided since the PLAN
none (there is no PLAN yet; the decisions are the EPIC's DEC-1 to DEC-13).

## Open
- **Siblings and order** (proposal DEC-3, DEC-11, DEC-12). Stage 1 waits for nothing. Stage 2 waits
  for `workflow-engine`'s migration of the workflow files (it edits the `reviews` block of
  `epic-delivery.workflow.json`; the engine's DEC-9 promises to log a changed shape). Stage 3 is
  last, after `agent-runtime`'s role inventory and subagent hook enforcement.
  - `workflow-engine` and `evidence-scope` are planned (clarity gate 9.1 each); `agent-runtime` is
    shaped, with no PLAN, so the PLAN here can cite only its proposal.
  - In `agent-runtime`, stage 3 gives the role inventory and stage 4 the enforcement, which also
    builds on `workflow-engine` (its DEC-25). Its DEC-1 says this EPIC "runs alongside stages 2 to
    4" on a draft schema; DEC-3 here, re-checked after the split, holds only our stage 3 until its
    stages 2 to 4 have merged. Follow DEC-3: stages 1 and 2 here may run alongside.
  - `evidence-scope` is being delivered in the worktree `../as-check-scope` and edits
    `epic-delivery`, `guardrails`, `test-strategy`, `stage-check` and others. Neither EPIC waits;
    whoever lands second rebases (its DEC-7). Do not touch that worktree.
- **Spec deltas must not collide.** `evidence-scope` (D-2) and `generic-task-test-profiles` already
  carry deltas on `test-strategy`, `subagent-dispatch` and, for `evidence-scope`, `epic-delivery`.
  A MODIFIED requirement replaces the whole text at archive, so two changes that modify one lose an
  edit. Use ADDED where a sibling touches the same capability. `subagent-dispatch` is not in this
  EPIC's capability list; the PLAN decides whether the `guardrails` brief and wait text needs a
  delta there, and if so makes it ADDED (the base-report requirement is already MODIFIED by
  `generic-task-test-profiles`). Whether `epic-delivery` and `test-strategy` deltas here can be
  ADDED without restating a sibling's text is for the PLAN to check against the sibling deltas.
- **Contract with `evidence-scope`** ([`design.md` D-1](../evidence-scope/design.md#d-1), D-3): a
  local gate result pasted in the PR body (stage 1, `local-gates`) names its commit; the guards
  line of stage 3 lands in `builder-brief.md` beside the new `Source:` line, which that EPIC adds
  (it is not in the file on this branch yet).
- **`evaluate-catalogue`** ([D-6](../evidence-scope/design.md#d-6)): it scores `guardrails`,
  `epic-planning`, `linkml-engineering` and `implementer`; a merge of this EPIC between its tasks
  2.5 and 4.2 spoils its comparison. Not decided here for this EPIC: the PLAN records the merge
  window as a risk or a decision, and asks the owner if it affects the stage order.
- **Proof, risks, numbers.** DEC-13 lists eight scenarios that become `.feature` files. The
  proposal names R1 to R7 (qa.md, Q23) to become `RISK-` entries. Any cost or approval for the
  baseline run (scenario 8) is open; invent no figure.
- **Success measure** (DEC-8): read on the next two delivered EPICs, a follow-up, not a gate.

## Next
Derive the PLAN: [`epic-planning`](../../../skills/epic-planning/SKILL.md) steps 5 to 8. Read
first: `proposal.md` (all), `inputs/qa.md` (the "Round 1 answered" block, Q22, Q23, Q25 and round 2),
`inputs/seed.md` (the facts and the issue evidence), `../workflow-engine/proposal.md` (DEC-9,
DEC-11), `../agent-runtime/proposal.md` (re-shape log, DEC-1, DEC-25), `../evidence-scope/design.md`
(D-1, D-2, D-3, D-6) and its `specs/`, `../generic-task-test-profiles/specs/`, and the living specs
this EPIC modifies: `openspec/specs/{epic-delivery,pr-review-modes,test-strategy,lean-project-templates}`
(new capabilities: `merge-policy`, `test-control`). Method:
`epic-planning` step 5 (lightweight readiness check), then the PLAN (`design.md`, `tasks.md`, spec
deltas, one `.feature` per DEC-13 scenario), the attack by one subagent (LARGE), then
`clarity-gate` at 9 of 10 or above, at most two runs, logged in `evidence/clarity-gate.md`.
First step: `git fetch` and `git log` to see which sibling has merged, then read the sibling deltas
before writing any of this EPIC's.
Check commands: `make lint`, `make skill-inventory`, `make bundles`, then
`npx --yes @fission-ai/openspec@1.4.1 validate delivery-economy --strict`. Use that version:
`npx --no-install openspec` runs a laxer one. It fails today only for want of spec deltas. Version
1.4.1 rejects a requirement whose first body line has no SHALL or MUST.
Rules for the session: nothing is pushed, posted or merged without the owner's yes; commits carry
no AI attribution and no brackets in the subject; edit files with the edit tool, not a shell.

## Prompt
Act as the epic planner. Derive the PLAN for openspec/changes/delivery-economy from its handover.md:
read what it names, check each sibling's state first, write design.md, tasks.md, the spec deltas and
the eight DEC-13 scenarios, and stop when the clarity gate reaches 9 of 10 or the owner is needed.
Commit nothing and push nothing without my yes.
