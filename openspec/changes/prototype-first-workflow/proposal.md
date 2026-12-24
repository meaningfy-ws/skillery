# EPIC: From a narrative to draft requirements and a model

**Parents:** seed `inputs/seeds/owner-words.md`; `development-styles` DEC-2, DEC-4; failure case `evidence/baseline.md` (task 1.1)
**Starts after:** `one-session-discovery` archived

## Why

A business user tells the agent what they need. The owner asked that the narrative become draft
architecture requirements and a LinkML model behind the scenes, before the prototype. Discovery has
the pieces and no such step: a use case is written only when a screen needs one, no architecture
driver is recorded, and a missing model is built with the user term by term. A business user cannot
judge a schema, and an agent that models alone invents classes and fields.

## Appetite

MEDIUM: one new step in discovery with one small check and its tests; three neighbours touched
lightly.

## Kind

general: a change to the method and its assets.

## Solution outline

After the story, the agent drafts in one pass, without term-by-term questions:

- use cases and architecture drivers, as draft rows of the records the project already keeps;
- a LinkML model with example instances, every element carrying the user's words that ask for it.

A check refuses an element with no such words. The agent then shows the person the draft in plain
words (what the tool keeps track of, two or three example records, the needs it heard) and takes the
gaps into the session's one question round. Screens follow, one by one. The model stays a draft
until a promotion, when the technical owner reviews it.

## Success measure

Measured on one invented narrative with fixed answers: the number of replies the person gives before
the first screen, the model elements with no source in the person's words, and the needs stated in
the narrative that are recorded. Inputs: the narrative and answers, committed before the baseline.
Baseline: the same case on the catalogue as it stands when delivery starts, with
`one-session-discovery` in it. Not used to reach it: a narrative that names classes or fields, or a
case changed after the baseline run.

## Demo

The owner tells a short story and sees, in plain words, what the tool will keep track of with example
records and the needs heard, before the first screen, without being asked to define terms one by one.

## Key decisions

DEC-1 to DEC-6 are the planner's choices; the owner has not confirmed them (`inputs/qa.md`).

- **DEC-1** Draft requirements are use cases plus architecture drivers, in the existing records. Because: both forms exist and a promotion already hands records over. So: no new document and no new record class. Not: a requirements document; a second home for the same facts.
- **DEC-2** The person confirms plain words and example records, never LinkML, and is not asked to define terms one by one. Because: a business user can judge what they see. So: what the story does not settle goes into the session's one question round.
- **DEC-3** No element of the drafted model lacks the user's own words: each carries a `source` quote, checked by a script. Because: invented fields are the recorded failure of prototyping without a method, and nobody now confirms terms one by one. So: an element with no quote is removed or asked.
- **DEC-4** The drafted model stays a draft until a promotion, when the technical owner reviews its definitions. Because: `conceptual-modelling` needs a developer's confirmation, which a business user's session does not give. So: the seed says whether the model was reviewed and by whom.
- **DEC-5** No new skill or agent: `product-discovery` runs the step, `conceptual-modelling` states the allowance to draft, `architecture` keeps the driver questions. Because: one owner per fact. So: each neighbour is cited, not restated.
- **DEC-6** The baseline runs first; if it shows no gap, the EPIC is closed with no change. Because: no skill changes without a recorded failure.

## Rabbit-holes

- **The check proves a quote exists, not that it supports the element.** The person's plain-words confirmation and the technical owner's review do that.
- **What `one-session-discovery` leaves.** Its round and order are read at the start of delivery, not assumed here.

## No-gos

- No change to the React template, its adapters or its model step.
- No static pages (`static-page-medium`) and no platform or workflow work (`low-code-realisation`).
- No change to the one-round rule, the screen loop or the fate decision's outcomes.
- No status-guidance method of its own.
- No new skill, agent, record class or requirements document.
- No change to engineered realisation's modelling or validation.

---

## What Changes

- `product-discovery`: the drafting step, a check script, the seed form's requirements and model review.
- `conceptual-modelling`: a model may be drafted from a narrative and stays a draft until reviewed.

## Capabilities

### New Capabilities

### Modified Capabilities
- `product-discovery`: the draft from the narrative, its sources and its review.

## Impact

- Files: see `tasks.md`. Shares `product-discovery` with `one-session-discovery` (starts after it) and with `low-code-realisation` and `static-page-medium`: the second to land rebases.
- The step is part of discovery, so `prototype-first` and `low-code` both get it.
