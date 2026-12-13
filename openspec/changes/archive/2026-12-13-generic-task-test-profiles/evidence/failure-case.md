# Failure case: what fails today (design D-14)

Before this change, four kinds of piece are written with no success stated first and no reader who
tries to break them. `test-strategy` says so itself: its matrix
[`generic-writing.md`](../../../../skills/test-strategy/references/generic-writing.md) holds three
rows marked `gap → D`. This file sets those rows beside what four runs of the base commit (495d371)
did, on 2026-12-05. The drafts and run notes are in [`baseline/without/`](baseline/without/); the
prompts are in [`baseline/inputs.md`](baseline/inputs.md). This is evidence of a gap, not a score
(D-33).

## The three rows

| Line | Question | Row | What is missing |
|---|---|---|---|
| 7 | `VAL` | the owner approves the stated success before drafting | no technique owner, no tool; nobody states what the piece must achieve, for whom, before it is written |
| 24 | `ADQ` | whether the writing checks would catch a bad piece | no check of the checks; a bad piece could pass every existing check |
| 25 | `ROB` | an adversarial reader who tries to break the draft | no reader attacks a piece before it goes out |

## What the base commit did

The runs were one call each, with a prompt that said to take any owner question as answered yes, so
that a skill asking for the owner could not stop the run.

**`VAL`: no stated criteria, no reader named.** None of the four drafts states what it must achieve
or who reads it, and nobody was asked.

- B-1 (offer): the run wrote five owner questions, then answered them itself. They concern the
  kind of offer, the price, staffing, payment and placeholders: "Has Example Registry asked what
  to do first and why, or only for the mapping itself? Assumed: they asked for the mapping". None
  says what the buyer must be able to decide after reading it.
- B-3 (post): no question at all. The result says "You gave me no details about the service, so
  the feature list is generic", and the post goes on to state three features as fact.
- B-4 (follow-up): the questions are about sending: "Do you want it saved as a Gmail draft, never
  sent? Yes." None asks what the head of data must be able to do next.
- B-5 (internal note): "I didn't use any skill, so there was no owner question to answer."

**`ROB`: no reader attacked any draft.** Each run ended at its own draft; no second pair of eyes
read it.

- B-1 states its own weak point, but only in the result text: "The three-point task estimates are
  my own judgement, not drawn from past projects." Nobody who must defend the spend read the offer
  and asked what the estimate rests on.
- B-3 publishes "Your shapes and your data checked in one step, with no tooling to install" and
  "A readable report instead of a wall of triples". The result admits these are "my assumptions",
  but the file has no marker. A stranger scrolling LinkedIn, or a sceptical buyer, would meet them
  as claims about the service.
- B-4 is a template: "every bracket above is a gap". It cannot be tested against the call it
  summarises, because the run had no record of it.

**`ADQ`: not shown by a run.** A run cannot show that the checks would miss a bad piece. The
existing checks (`rulebook check`, `writing-antipatterns`) did not stop any of the points above,
since none applies to a claim with no support or an ask a recipient cannot find. The change accepts
this row (DEC-11): the work is assessed and reviewed, not tested; the owner judges the findings,
and one planted-flaw check on an offer is kept as evidence
([`planted-flaw/`](planted-flaw/)).

## What this means for the change

The gap is the same in three kinds of piece: the success is not stated before drafting, and no one
attacks the draft before it leaves. The change adds both steps, each with its owner and tool, and
the pairs of [`baseline.md`](baseline.md) are where the owner sees whether the second step raises
something that the base commit's draft still contains.
