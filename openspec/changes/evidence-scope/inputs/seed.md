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

Limits: one project, one maintainer, no control group. The author is that maintainer. Agents extracted
the episodes from logs that no human has read completely; the author checked the quotations and
numbers used. The held-out half was run again across releases, so later fixes are exposed to it.

### Added on 2026-12-12, after a second, complete reading

**Missed in the first reading (Part I).** "Used in" says where each lesson went.

| Lesson | Evidence in the paper | Used in |
|---|---|---|
| A ban is obeyed in its words and defeated in its purpose | "never condition on identifiers" gave rules on axiom counts that matched one ontology; the agent: "That is not an ID check". The test against it searched only for identifiers. What worked: a list of admissible grounds, a minimum share of 0.5 % per rule, an audit of the result | D-8 |
| An open goal has no end of its own | a goal to continue until solved ended in summaries; recommended: a checkpoint after a fixed number of turns without progress | `delivery-economy` Q26 |
| Generated inputs find what the pool hides | 34 of 283 random inputs wrong on the default route | the draft |
| Work reported as checked was not | one worker had run 73 of 92 test targets; all 7,888 rows of a "healthy" job were start-up errors; 13 of 592 results missing from a "complete" benchmark | D-8, the draft |
| An estimate is not a measurement | one estimate repeated 84 times in two days, between 40 % and 80 % in no order | the draft (`guardrails`) |
| Hard work is declined | 282 messages called requested work too large for the session | the draft (`Substituted:`) |
| Own design before the published one | three weeks on the agent's own procedure, then replaced by a translation of the reference | the draft (`Source:`) |

**Part II (the technical half), read for its method:**

| Lesson | Evidence in the paper | Used in |
|---|---|---|
| Answer completely or defer (7.2) | nearly all defects were cases answered where the procedure should have deferred | D-8 |
| Defects sit at the seams (16.8) | caches, fast paths, shared nodes, input encoding; one defect only in a core rule | D-8 |
| A special path hides defects (3.3, 4.3, 4.5) | run the special and the general path as a pair on one build; force each route in turn | D-8 |
| A clean exit is not an answer (15.2, 15.6) | a reference exits 0 with an empty result on rules its parser rejects; the harness counted an answer | D-8, `workflow-engine` |
| The harness is a suspect too (15.6) | wrong reference records "first appeared as a wrong answer of KM that an agent was ready to repair" | the draft |
| Evidence can be about another object (14.4) | 231 of 1,781 certificates rejected, every one a fault of the certificate, not of the answer | the draft |
| A comment is not the behaviour (4.1, 11.7) | an exemption translated from a comment that misdescribed the code gave two wrong answers | D-8 |
| An obligation nobody can prove names the test (4.6, 11.8) | two later wrong answers lay in obligations already listed as open | D-8 |
| A repair can bring a new defect (5.1) | found only by the next sweep; each reduced case stays as a test | the draft |
| Test what the user runs (4.7) | every benchmark set five options the plain command did not | the draft |
| Cost (4.8, 5.3) | at least 73.8 M output tokens, USD 16,300 to 27,100 at list prices; about two weeks of the maintainer; most of 378 delegated tasks read-only; an expired login blocked delegation for twelve days while reported in every turn | `delivery-economy`, `agent-runtime` |

Left out on purpose: formal proofs, release contracts, certificates (the EPIC's no-gos), and the
reasoner's own algorithms.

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
