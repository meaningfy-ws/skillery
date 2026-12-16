# EPIC: Evaluate the catalogue — measured revision on Haiku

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
cite them, do not restate. The EPIC `scenario-runner` builds the runner and owns the spend rules
(the parent's decisions that concern running and approving model runs); this change keeps its
description batch and outcome suites and runs them on that runner. The PLAN is re-derived when
`scenario-runner` is archived. History: `evidence/decisions-log.md`.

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
- **DEC-5.** Suites cover the bundles named in design D-8; devops and legal are deferred.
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
