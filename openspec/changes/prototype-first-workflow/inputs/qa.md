# Q&A record (secondary, never groomed)

Shaping session of 2026-12-24. This repository is public: no client, project or person names.

fit: 3 · general (a change to the method and its assets) · consulted: none

## What was read

- The planners' shared brief and the owner's round-1 answers of 2026-12-24.
- `openspec/changes/archive/2026-12-24-development-styles` (proposal, Q&A, seed, failure case, prior
  art, baseline), `openspec/roadmap.yaml`.
- `product-discovery` (body, stack reference, seed form, model step), `conceptual-modelling`,
  `development-style`, `architecture` (drivers), the record schema, the scaffold's handling of
  `architecture/`.

## Found

- Present already: the React prototype, the typed port with a mock and a live adapter, and mock data
  from the model's example instances (`product-discovery`).
- Missing: a step that drafts requirements and a model from the narrative. Today use cases are
  written when a screen needs one, drivers are never recorded in discovery, and a missing model is
  built term by term.
- A draft driver row with empty `shapes`, `owned_by` and `priority` passes the record check.
- A repository at the Script tier without docs has no `architecture/` folder.

## Round 1

The planner sent four questions to the lead. The lead stopped without answering and told the planner
to decide and report the choice. **The four answers below are the planner's, not the owner's.**

## Q: What are the "draft architecture requirements" of the owner's message?
- Asked because: the catalogue has use cases and drivers, and no other requirements form for discovery.
- Answer (planner): use cases plus architecture drivers (users, data volume, access, integrations,
  data sensitivity), as draft rows of the existing records; no new document.
- → DEC-1

## Q: What does the business user see of the model drafted "behind the scenes"?
- Asked because: `conceptual-modelling` has the developer confirm every definition.
- Answer (planner): plain-words terms and example records, never LinkML; the model stays a draft until
  a promotion, when the technical owner reviews it.
- → DEC-2, DEC-4

## Q: A separate EPIC, or part of `one-session-discovery`?
- Asked because: what is left is small and edits the same phases.
- Answer (planner): separate, starting after `one-session-discovery` is archived.
- Planner's later judgement: the appetite is MEDIUM, not the SMALL proposed in the question, because
  the change adds a check with tests (DEC-3).

## Q: Which failure record allows a skill change?
- Asked because: no observed session records a failure of the narrative-to-model step.
- Answer (planner): a baseline run with an invented narrative is the first task; with no gap shown,
  the EPIC is closed with no change.
- → DEC-6

## Round 1, the owner's answers (2026-12-24, after the first plan; they decide)

Relayed by the lead. Words in quotes are the owner's own.

## Q: What are the draft architecture requirements?
- Answer: A, use cases plus drivers, as the planner had assumed.
- → DEC-1

## Q: What does the business user see of the model?
- Answer: B, "Also a diagram of the model, to correct in the session", besides plain-words terms and
  example records. This replaces the planner's answer.
- → DEC-2

## Q: A separate EPIC?
- Answer: A, separate, after `one-session-discovery` is archived.

## Q: Which failure record?
- Answer: A, a baseline run on 5.2.0 as the first task.
- → DEC-6

## Closing round, the owner's answer (2026-12-24)

Ten points, each with the planner's recommendation as option A. The owner's words: "Accept all ten
(recommended)".

| Point | Accepted |
|---|---|
| What may justify a model element (DEC-3) | only words the user typed |
| Who checks the drafted model (DEC-4) | draft until the technical owner reviews it at promotion |
| Where the step lives (DEC-5) | `product-discovery`, no new skill |
| Where the diagram is seen (`design.md` D-5) | a Mermaid block in the reply and a file to open |
| RISK-1 quote without support, example values unchecked | accepted; read-back and review guard it |
| RISK-2 corrected diagram taken as validated | accepted; draft status and reviewer named |
| RISK-3 5.2.0 baseline lacks `one-session-discovery` | accepted; no second run |
| RISK-4 discarded prototype takes the model | accepted; words and story stay |
| RISK-5 prose budget of `product-discovery` | accepted; at most 400 bytes, detail in a reference file |
| RISK-6 a business user may not read the diagram | accepted; terms and examples stand beside it |

## Test scenarios and invariants

The owner gave no edge cases ("stay alert and vigilent. Cannot name one now"). The invariants are the
planner's reading for this EPIC: fact (1) of the owner's two applies (INV-2); fact (2) does not, since
this EPIC touches no platform; INV-1 restates the existing rule that the prototype invents nothing,
for the drafted model.
