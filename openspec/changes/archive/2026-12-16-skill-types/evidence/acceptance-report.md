# Acceptance report: skill-types

Date: 2026-12-15. Change folder: `openspec/changes/skill-types`. Skillery is the repository of
shared skills (reusable instructions for AI agents) and agents.

## 1. In short

Before this work, no skill said what kind of skill it was, so nothing could load it in the
cheapest way for its kind. Now every one of the 59 skills carries exactly one type:
methodology (15), practice (35), policy (9) or template (0). A check in the repository's lint
step (`make lint`) refuses a skill with no type, an unknown type, or the two retired fields
`invocation` and `posture`. The length limit on a skill's description now depends on the type
(200 characters for policy and template, 320 for methodology and practice). A generated work
list names the 13 skills that mix types, as input for later splitting. Anyone adding a skill must
now give it a type.

## 2. What was done

- **Stage 1, tooling ready, no skill touched** ([#572](https://github.com/meaningfy-ws/skillery/pull/572)):
  the list of allowed types, a test that keeps it equal to the economy-rules catalogue, procedures
  identified by the `disable-model-invocation` flag alone, and the new type check, first as advisory
  (reports, never fails).
- **Stage 2, the migration** ([#586](https://github.com/meaningfy-ws/skillery/pull/586)): all
  skills typed bundle by bundle, `posture` removed from 18 agents, and the description-length check
  moved onto the new check contract with caps by type. No description text changed.
- **Stage 3, blocking and docs** ([#587](https://github.com/meaningfy-ws/skillery/pull/587)): the
  type check now fails the build; the skill template, development guide, agent template, class
  diagram and changelog (marked BREAKING) describe types instead of `posture`.

## 3. How it was done

Three stages, each one pull request, each with the full local gates green and a review before
merge; the last stage had the end-of-EPIC review set (no Critical finding). The classification
was edited file by file, never by script. The type check was advisory until the catalogue passed
it, so the build was never red between stages.

## 4. Decisions to vet

Already accepted by you on 2026-12-15: the classification, DEC-2 to DEC-13 and the reading of X-5
(delivery decision D-2). Not yet validated:

- **D-1, D-3, D-4 (re-taken snapshots):** reference outputs of the older lint checks were
  regenerated; consequence: none for users, undo is listed in `design.md`. Recommend accept.
- **D-5 (nine small review findings left unfixed, no follow-up issue opened):** e.g. the docs still
  say "six facets" in four places (now five plus type), and the 320/200 caps are repeated in docs.
  Consequence: minor doc drift. Recommend one follow-up issue; I have not opened it.
- **Governance skills typed as methodology without workflow files:** six skills are methodologies
  that own no workflow file yet; the "methodology must own one" check is deliberately not enforced
  (OQ-3). Recommend accept for now.

## 5. Demo and assessment

Demo run: the EPIC changes a use case (a maintainer adding or editing a skill), appetite LARGE,
so the demo is mandatory. The repository has no `@manual` scenarios for this EPIC (no
`tests/manual/`), so I ran the use case against the success measure ("each skill declares one
type and the lint checks it", proposal outline).
- Baseline: `make lint` on the merged head exits 0; the type counts are 15 / 35 / 9 / 0 as planned.
- I set `estimation` to `type: policy` with the retired `invocation: entry`. `make lint` exited 2
  with two findings, each with a fix hint: "retired key metadata.invocation" and "policy
  description is 297 characters (cap 200)". I reverted the edit; the tree is clean and lint is
  green again.

Verdict: the use case works as intended; the check is blocking and the message tells the
contributor what to do. Not shown: the missing-type case (covered by the check's own test fixtures).
**The validation is yours.**

## 6. Measurements

No measure defined beyond counts. Counts against plan: methodology 15 (plan 15), practice 35 (35),
policy 9 (9), template 0 (0); skills still holding `invocation` or `posture`: 0 (target 0);
description changes: none (target none, as stage 2's report states). Not re-measured by me: the
13 mixed skills and the 19,000-character listing sum, beyond the green lint.

## 7. Left open

- OQ-3: make "a methodology owns a workflow file" a check, once the six governance skills have
  workflows (needs your due date).
- OQ-4: do single-file templates make a skill "mixed"? Left to the later `template-split` EPIC.
- OQ-5: the `evaluate-catalogue` EPIC must replace its "revision by posture" with the type rule
  when it rebases.
- Risk: anything outside the repository that reads `metadata.invocation` or `metadata.posture`
  breaks (announced in the changelog).
- Still to do after your answer: docs, spec merge and archive of this change.

## 8. Your answer

Reply `accept skill-types` or `reject skill-types: <what is wrong>`.
