# Seed: retire the scenario sign-off (the owner, 2026-12-13)

Created at the owner's request ("yes seed it"). Not yet shaped: the shaping session writes
`proposal.md` from this seed with `epic-planning`. Appetite expected: SMALL.

**Starts after:** `flow-delivery` is archived (both edit `epic-planning` step 8 and planning's
closing round).

## The owner's words

- "also can you stop asking me to sign off scenarios?"
- Rule R-0033 (vault, approved 2026-12-13): when planning an EPIC, do not ask the developer to sign
  off the test scenarios; record the skip in `evidence/clarity-gate.md`. Until this EPIC lands, the
  rule overrides the skill text below.

## The case

The developer already states what an EPIC must prove in the test-scenario interview
(`epic-planning` step 2). After that the scenarios are checked by the traceability check (CHK-10),
the stage checker and the acceptance demo. A second read by the developer at the PLAN gate
(CHK-68, still provisional in `epic-delivery`'s `verification-validation.md`) adds a wait and finds
little.

## Where the sign-off lives today (on `develop`, 2026-12-13)

- `skills/bdd-gherkin/SKILL.md`: *Scenario sign-off and the traceability check* (the definition).
- `skills/test-strategy/references/inventory.md`: CHK-68; `references/shaping.md`: its VAL row;
  `SKILL.md` line 110.
- `skills/epic-delivery/SKILL.md` line 81 (the developer's decisions), `references/stage-loop.md`
  (the sign-off row), `references/verification-validation.md` (*Provisional steps*).
- `skills/epic-planning/SKILL.md` step 8 and its Quick Start; after `flow-delivery`, the closing
  round's item list (its D-3).
- `skills/project-setup/assets/templates/docs/modules/ROOT/pages/develop/agents.adoc` and
  `testing.adoc`.
- Living specs: `openspec/specs/epic-delivery/spec.md` line 73 and `openspec/specs/epic-shape/spec.md`
  line 98.

## For shaping

- What validates the scenarios once the sign-off goes: the interview and the acceptance demo, or a
  new VAL row in `test-strategy`. Recommendation: the interview, with CHK-68 retired.
- Whether a changed scenario in building is still shown to the developer (today: a changed scenario
  alone is signed off again).
- The `review-restructure` seed still lists "the owner's sign-off of the new and changed scenarios"
  as open from `delivery-economy`: close it under R-0033.
