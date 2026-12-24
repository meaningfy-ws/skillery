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

From the story, the agent drafts in one pass, without term-by-term questions:

- use cases and architecture drivers, in the forms of the records the project already keeps;
- a LinkML model with example instances, every element carrying the user's words that ask for it.

A check refuses an element with no such words, and gaps go into the session's one question round.
The session's read-back then shows the draft: the terms in plain words, two or three example records,
the needs heard and a diagram of the model. The person corrects it in their own words; the model
changes and the diagram is generated again. Nothing is written to the repository before the go.
The model stays a draft until a promotion, when the technical owner reviews it.

## Success measure

Measured on one invented narrative with fixed answers and one model correction: the number of replies
the person gives before the first screen; the model elements with no source in the person's words;
the needs stated in the narrative that are recorded; whether a diagram generated from the model was
shown and took the correction. Inputs: the narrative, answers and correction, committed before the
baseline. Baseline: the same case on the released 5.2.0. Not used to reach it: a narrative that names
classes or fields, or a case changed after the baseline run.

## Demo

The owner tells a short story and sees, before the first screen, what the tool will keep track of in
plain words with example records, the needs heard and a diagram of the model; then says what is wrong
in the diagram and sees it change.

## Key decisions

DEC-1, DEC-2 and DEC-6 are the owner's answers of 2026-12-24; DEC-3 to DEC-5 are the planner's and
not yet confirmed (`inputs/qa.md`).

- **DEC-1** Draft requirements are use cases plus architecture drivers, in the existing records. Because: both forms exist and a promotion already hands records over. So: no new document and no new record class. Not: a requirements document; a second home for the same facts.
- **DEC-2** The person sees plain-words terms, example records and a diagram of the model, and corrects the diagram in the session; they are not asked to define terms one by one, and see no LinkML. Because: the owner wants the model itself checked by the person, "Also a diagram of the model, to correct in the session". So: the diagram is generated from the model, and a correction changes the model, never the diagram.
- **DEC-3** No element of the drafted model lacks the user's own words: each carries a `source` quote of what they typed, checked by a script. Because: invented fields are the recorded failure of prototyping without a method, and nobody now confirms terms one by one. So: an element with no quote is removed or asked.
- **DEC-4** The drafted model stays a draft until a promotion, when the technical owner reviews its definitions. Because: `conceptual-modelling` needs a developer's confirmation, which a business user's correction of a diagram does not give. So: the seed says whether the model was reviewed and by whom.
- **DEC-5** No new skill or agent: `product-discovery` runs the step, `conceptual-modelling` states the allowance to draft, `architecture` keeps the driver questions. Because: one owner per fact. So: each neighbour is cited, not restated.
- **DEC-6** The baseline on the released 5.2.0 is the first task; if it shows no gap, the EPIC is closed with no change. Because: no skill changes without a recorded failure.

## Rabbit-holes

- **The check proves a quote exists, not that it supports the element.** The person's read of the draft and the technical owner's review do that.
- **The diagram is for correcting, not for design.** No layout work, styling or second diagram kind.
- **What `one-session-discovery` leaves.** Its round, read-back and order are read at the start of delivery, not assumed here.

## No-gos

- No change to the React template, its adapters or its model step.
- No static pages (`static-page-medium`) and no platform or workflow work (`low-code-realisation`).
- No second question round, no new pause, no change to the screen loop or the fate decision's outcomes.
- No diagram editor, no hand-drawn diagram, no rendering tool to install.
- No status-guidance method of its own.
- No new skill, agent, record class or requirements document.
- No change to engineered realisation's modelling or validation.

---

## What Changes

- `product-discovery`: the drafting step, the diagram, a check script, the seed form's requirements and model review.
- `conceptual-modelling`: a model may be drafted from a narrative and stays a draft until reviewed.

## Capabilities

### New Capabilities

### Modified Capabilities
- `product-discovery`: the draft from the narrative, its diagram, its sources and its review.

## Impact

- Files: see `tasks.md`.
- `static-page-medium` and `one-session-discovery` edit the same files,
  `skills/product-discovery/SKILL.md` and `tests/manual/product-discovery.feature`, and the same
  capability. The later to land rebases and merges the requirement text. `low-code-realisation` also
  shares discovery.
- The step is part of discovery, so `prototype-first` and `low-code` both get it.
