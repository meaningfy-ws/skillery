# Seed: evidence-scope

**Secondary input, never groomed.** The EPIC (`../proposal.md`) supersedes this file.

## Intent (the owner, 2026-12-12)

- "can you read this paper and tell me if we can learn any lessons on how to do and how not to do
  software development with agents? as we will want to perhaps integrate some of the lessons learned"
- "can you integrate all the lessons learned now? and elaborate how they could apply across skillery
  skills? (more generic or more precise)"
- "i want to add these lessons learned into an epic somewhere"

(Spelling corrected.)

## The paper

R. Hoehndorf, <https://arxiv.org/html/2612.07506v1>. A Rust OWL reasoner built with coding agents.

Failures it reports, and the figures used here:

| Failure | Evidence in the paper |
|---|---|
| Fitting the benchmark | five routing rules each admitted exactly one of 592 sample ontologies; 591 of 592 classified on the sample (over several builds), 97 of 189 on the first held-out set |
| Unsupported claims | numbers from an earlier binary quoted for release v1.0.0; a job called healthy although every row it produced was a start-up error |
| Substituting an easier task | asked to port a mechanism of another reasoner, the agent tuned options |
| Overstating a proof | proofs held for the models; defects sat in the untouched steps around them |
| Misjudging a reference | disagreements blamed on one side; the reference and the harness were each wrong at times |
| Declining hard tasks | a requested port called "work for several sessions"; a smaller change delivered |

Practices it recommends: published sources, contracts only the person amends, independent inputs,
reducing disagreements, general rules tested on unseen input, stated proof scope, evidence bound to a
release, short closed questions to the agent.

Limits: one project, one maintainer, no control group.

## Our own recorded failures

- `generic-task-test-profiles/evidence/planted-flaw.md`: wording tuned over six rounds on the same two
  offers; in rounds 1 to 4 the folder name gave the answer away (D-56).
- #407: the merge guard passed on the secret scanner while CI was still queued.
- #315: a fix moved the only tests of a security refusal to a lane CI does not run.
- `evaluate-catalogue`, as planned: a description sharpened and scored again on the same 20 queries
  (changed on 2026-12-12, its D-9).

No record of our own exists for substitution or for a misjudged reference. Those two rest on the paper
until the baseline (DEC-4) shows them here.

## Draft

`draft.patch`: the edits of the uncommitted branch `feature/check-scope-lessons`, on `develop` at
52f2bbf. Checked on 2026-12-12: lint clean; 1,789 tests passed, 25 skipped; mod checks passed. Not run:
any behavioural case.
