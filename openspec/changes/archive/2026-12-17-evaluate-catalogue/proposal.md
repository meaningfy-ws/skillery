# EPIC: Evaluate the catalogue — measured revision on Haiku

**Dropped:** 2026-12-17 by owner decision (skillery development halted). Stages 0 and 1 done, stages 2 to 4 not built; no spec delta merged.

**Parked:** 2026-12-16. Merged into [`scenario-runner`](../archive/2026-12-17-scenario-runner/proposal.md) by the owner (`scenario-runner` DEC-21 to DEC-29), which takes the spend rules and the ledger only; stages 0 and 1 are done, stages 2 to 4 stay here. Resumes when `scenario-runner` is archived: re-derive the PLAN from stage 2 and re-gate (`evidence/decisions-log.md`). The gated PLAN is at `1ab93eaf`; open todos under Open.

**Parents:** the archived `restructure-and-evaluate-catalogue` (split out on 2026-10-26), its baseline audit (`skill-crafting-method`, archived) and the use-case catalogue [`use-cases/`](../../../use-cases/)
**Starts after:** `scenario-runner` archived

## Why

No skill or agent in the catalogue has behavioural evidence. The audit found long descriptions and
a measured trigger gap; fixing them by edit alone is judging by opinion, which the method forbids.
`lean-skills` rewrote the bodies by reasoning and ran no evals (its DEC-1). Measuring before D and R2
land would waste the spend: both change the descriptions and the trigger route this change measures.

## Appetite

**MEDIUM, in gated batches.** Each batch is one PR with its evidence file and its own spend
approval, on Haiku only (no Opus) until the owner says otherwise.

The starting PLAN is the parent's design, `restructure-and-evaluate-catalogue` D-1 to D-13
(evidence files, trigger sets, outcome suites, Haiku as the record model, approval per batch, the
spend cap, trigger sets run through `claude plugin eval`), and its spend log `inputs/approvals.md`;
cite them, do not restate. The EPIC `scenario-runner` owns the spend rules and the ledger
(the parent's decisions that concern running and approving model runs); this change keeps its
description batch and outcome suites, single-prompt cases on `claude plugin eval`, which
`scenario-runner` keeps as its second run kind (`scenario-runner` DEC-23). The PLAN is re-derived when
`scenario-runner` is archived. History: `evidence/decisions-log.md`.

## Open

- [ ] T-1 Resume only after `scenario-runner` is archived; re-derive the PLAN from stage 2 and re-gate it.
- [ ] T-2 Cite `skill-scenarios`' spend and record requirements; drop this change's own spend rules
  (`scenario-runner` OQ-5).
- [ ] T-3 Convert `inputs/approvals.md` to the seven-column ledger (Date, Id, Scope, Models, Runs,
  Cap USD, Ceiling USD); the old rows stay as history.
- [ ] T-4 Re-check DD-5: `review-restructure` is archived (2026-12-14); rerun the `test-strategy`
  trigger *before* on its current description.
- [ ] T-5 Issue #445: the owner may close it with a pointer to the archived `agent-runtime` (`agent-runtime` DEC-6).
- [ ] T-6 A grader's `max: 0` is still unconfirmed (no near-miss fired in 60 runs).

## Solution outline

1. **Re-derive the PLAN** from the parent's decisions against the bundles and agents as they stand:
   batch A's sub-batches, the suites' key skills, and the agent cases (one return and one refusal
   per agent, from its Gherkin).
2. **The route proof** is the owed `test-strategy` trigger run (DEC-2), after a calibration.
3. **The outcome suites "before"**, then **batch A**, then the suites "after".

The requirements are in `specs/catalogue-evaluation/spec.md`.

## Key decisions (owner, 2026-12-05)

- **DEC-1.** Unparked; starts after `scenario-runner` is archived (D and R2, its first gate, are
  delivered).
- **DEC-2.** The owed `test-strategy` trigger run (old task 6b.1) proves the `claude plugin eval`
  route. Batch C (`executive-communication`) stays dropped.
- **DEC-3.** No carry-over of the 2026-10-27 approval. Stage 1 gets a fresh approval after
  calibration; every amount stays OPEN until the owner gives it.
- **DEC-4.** Batch B (the oversized skills) is dropped: the size advisory is empty since `lean-skills`.
- **DEC-5.** Suites cover the bundles the PLAN named (its design at `1ab93eaf`); devops and legal are deferred.
- **DEC-6.** The "full skill / rules only / no skill" comparison (a `lean-skills` finding) is a
  separate, later EPIC: a follow-up, not this scope.
- **DEC-7.** The appetite names a size, not a duration.

## Cost

Amounts are OPEN (DEC-3). The Haiku unit costs of 2026-10-27 ($0.0038 per trigger query, measured;
about $0.006 per short outcome run, estimated) are re-measured in stage 1 before any estimate.

## No-gos

- No model run without a dated approval of that batch's estimate.
- No Opus. No eval in CI on push, pull request or release.
- No description rewrite without a before and an after on the same set.
- No suites for devops or legal; no skill-against-rules comparison here (DEC-5, DEC-6).
