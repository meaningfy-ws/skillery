<!-- STATUS 2026-12-16: DEFERRED by owner decision: merged into scenario-runner (its DEC-21,
     DEC-22), which absorbs none of this change's remaining tasks. Stages 0 and 1 are done (route
     proof); stages 2 to 4 wait. Starts after: scenario-runner archived. The logged note below says
     what moved, what stays and what resumes it. -->

# EPIC: Evaluate the catalogue — measured revision on Haiku

> **DEFERRED 2026-12-16 by owner decision: merged into
> [`scenario-runner`](../scenario-runner/proposal.md)** (its DEC-21 to DEC-29, by recommendation,
> to validate). The owner asked for one main EPIC for the measurement group.
>
> - **Moved there (earlier and now).** The spend rules (its DEC-10, the requirement *Model runs are
>   approved and started locally*), the ledger format (seven columns, one ledger per running change,
>   its DEC-25) and the record rule (the change's files; Langfuse a copy, its DEC-24).
> - **Stays here.** Everything this change still has to do: stage 2 (20 skill cases, 6 agent cases,
>   the `test-strategy` baseline, the suites' *before*), stage 3 (batch A, the long descriptions),
>   stage 4 (the suites' *after*); `specs/catalogue-evaluation/`; the history in `inputs/`. Not
>   absorbed because three more stages would take the main EPIC past LARGE (R-0022).
> - **Corrected while merging.** The 2026-12-15 note says this change "runs them on that runner":
>   it does not. Its trigger sets and outcome suites are single-prompt cases on `claude plugin eval`
>   (design D-2, D-4), which the main EPIC keeps as the second run kind (its DEC-23); only the spend
>   rules and the ledger come from there. The STATUS line of 2026-12-05 says "not yet gated": the
>   PLAN passed (run 2, 9.25) and stages 0 and 1 were delivered on 2026-12-13 and 14.
> - **What resumes it.** `scenario-runner` archived. Then: re-derive the PLAN from stage 2 (the
>   suites' *before* is taken after the check-scope text is settled, which removes `evidence-scope`
>   D-6's merge-order rule); convert `inputs/approvals.md` to the seven-column form; re-check DD-5
>   (`review-restructure` was archived on 2026-12-14, so `test-strategy` is no longer held); re-gate.

> **Golden thread.** Split out of `restructure-and-evaluate-catalogue` on 2026-10-26 (owner: "we will
> do evaluation later"). Its parents are that change's: the baseline audit of 2026-10-26
> (`skill-crafting-method`, archived) and the use-case catalogue [`use-cases/`](../../../use-cases/).
> The starting PLAN is that change's design, decisions D-1 to D-13 (evidence files, trigger sets,
> outcome suites, Haiku as the record model, approval per batch, the spend cap, trigger sets run
> through `claude plugin eval`), and its spend log `inputs/approvals.md`; cite them, do not restate.
> **STATUS 2026-12-05: ready, starts after D (`generic-task-test-profiles`) and R2
> (`orchestrate-external-skills`) are delivered** (DEC-1). It was parked until `rebundle-by-activity`,
> now archived. Re-shaped the same day as a logged event: DEC-1 to DEC-7, from the owner's answers in
> [`inputs/2026-12-05-readiness-qa.md`](inputs/2026-12-05-readiness-qa.md). PLAN derived
> ([`design.md`](design.md), [`tasks.md`](tasks.md)), not yet gated.

> **Logged note, 2026-12-11 (owner decision).** Issue #445 (descriptions overflow the skill-listing
> budget) moved to the change `agent-runtime` (its DEC-6): that change measures the budget, types the
> skills and sizes the descriptions. Batch A here therefore starts from what `make lint` still lists
> as over its cap after `agent-runtime` stage 2, and measures the result. The scope above is
> otherwise unchanged; the batch A sub-batches are re-cut when this change's PLAN is re-derived.

> **Logged re-shape, 2026-12-15 (owner decision, slicing Q-4 in
> [`../economy-rules/inputs/slicing-qa.md`](../archive/2026-12-15-economy-rules/inputs/slicing-qa.md)).** The EPIC
> `scenario-runner` builds the runner and takes over this change's spend rules (D-1 to D-13 where they
> concern running and approving model runs). This change keeps its description batch and outcome
> suites and runs them on that runner. **Starts after:** `scenario-runner` archived. The PLAN is
> re-derived then; until that, DEC-1's schedule is replaced by this line.

## Appetite

**MEDIUM, in gated batches.** Each batch is one PR with its evidence file and its own spend
approval, on Haiku only (no Opus) until the owner says otherwise.

## Why

No skill or agent in the catalogue has behavioural evidence. The audit found long descriptions and
a measured trigger gap; fixing them by edit alone is judging by opinion, which the method forbids.
`lean-skills` rewrote the bodies by reasoning and ran no evals (its DEC-1). Measuring before D and R2
land would waste the spend: both change the descriptions and the trigger route this change measures.

## Solution outline

1. **Re-derive the PLAN** from D-1 to D-13 against the bundles and agents as they stand: batch A's
   sub-batches, the suites' key skills, and the agent cases (one return and one refusal per agent,
   from its Gherkin).
2. **The route proof** is the owed `test-strategy` trigger run (DEC-2), after a calibration.
3. **The outcome suites "before"**, then **batch A** (the long descriptions), then the suites "after".

The tasks are in [`tasks.md`](tasks.md); the requirements in
[`specs/catalogue-evaluation/spec.md`](specs/catalogue-evaluation/spec.md).

## Key decisions (owner, 2026-12-05)

- **DEC-1.** Unparked; scheduled after D and R2 are delivered.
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
