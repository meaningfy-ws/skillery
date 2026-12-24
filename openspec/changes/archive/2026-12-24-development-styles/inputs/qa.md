# Q&A record (secondary, never groomed)

Shaping session of 2026-12-23. Project and client names are left out: this repository is public.

fit: 4 · general (a change to the method and its assets, none of the three defined kinds) · consulted: none

## What was read

- `AGENTS.md`, `docs/development/README.md`, `spine.md`, `governance.md`; rules P-0006, P-0017,
  P-0018 (planning).
- The catalogue: `product-discovery`, `assurance-profile`, `project-setup`, and by search
  `cosmic-python`, `test-driven-development`, `epic-delivery`, `epic-planning`, `guardrails`,
  `meaningfy-code-review`, `tests/ownership.yaml`, `docs/rules/`, `docs/practice/`, the roadmap,
  the open GitHub issues, use case UC-W21.
- The governance-platform project's agent folder and documents (a digest, not a full read).
- Published prior art: `prior-art.md`.

## Round 1

## Q: What are the two styles, when does each apply, and what failure made you want this?
- Asked because: the topic line was the only seed.
- Answer: `seeds/2026-12-23-owner-seed.md`. The engineered chain (architect, planner, implementer,
  hard rules) must survive and evolve. Beside it, a business user builds with the agent: narrative,
  interview, draft architecture requirements and a LinkML model behind the scenes, then a prototype
  in React, on a low-code platform or as static HTML; a proper implementation follows, shorter for
  low-code. Each is its own named development style, chosen per project, with its own setup, tools
  and level of testing.

## Round 2

## Q: Three styles, not two?
- Asked because: the low-code track ends in a running application, the other two tracks end in a
  seed for a proper implementation.
- Answer: yes, three styles.
- → DEC-1

## Q: One EPIC or an initiative, and which EPIC first?
- Asked because: the seed is larger than one appetite.
- Answer: an initiative; shape the frame EPIC first.
- → DEC-2

## Q: Which concrete failure case?
- Asked because: failure-first.
- Answer: the governance-platform project is a good example; a second case is a business user who
  wants a no-code or low-code application. Recorded in `failure-case.md` (F-2, F-3); the details of
  F-3 are open.

## Q: Does LinkML on the fly exist, or is it the target?
- Asked because: the governance-platform project holds no LinkML.
- Answer: the target, reusing standards and applying best practice for ontology engineering.

## Q: Narrow rule P-0013 to the engineered style and to code kept after promotion?
- Asked because: P-0013 is hard and has no exemption, so it contradicts the lighter styles.
- Answer: not answered in round 2; asked again in round 3.

## Round 3 (the last at MEDIUM)

The planner proposed the frame EPIC as a picture and seven decisions. The owner: "yes to all",
with one question and two additions, below.

## Q: The concept is a "development style", the EPIC `development-styles`, the styles `engineered`, `prototype-first`, `low-code`?
- Asked because: the working id was the branch name.
- Answer: yes.
- → DEC-1

## Q: Does the frame name low-code but mark it planned?
- Asked because: nothing released may route to a lifecycle with no skills behind it.
- Answer: yes, and a question: cannot some skills already be reused for low-code, or are they very
  different from those of the live prototype? The planner's answer: the phases before the build
  reuse existing skills as they are (the interview, the use cases, the model and its example
  instances, end-to-end tests); only the platform setup, the build on the platform and its
  operation have no owner. So the planned mark sits on a phase, not on the whole style.
- → DEC-4, DEC-5

## Q: Narrow rule P-0013 to the engineered style and to code kept after promotion?
- Asked because: P-0013 is hard and has no exemption.
- Answer: yes.
- → DEC-9

## Q: Are the three yes or no questions the right deciding facts?
- Asked because: a project must be able to choose its style the way it chooses its tier.
- Answer: yes.
- → DEC-6

## Q: Which facts must always stay true?
- Asked because: invariants, each one a property a test could check.
- Answer: yes to the three proposed. One style per project at a time (holds: one `style` value;
  breaks: two values, or none after setup). A style changes only through the gate with a decision
  id (holds: a change with `DEC-n`; breaks: the value edited with none). No prototype code enters a
  product without a promotion decision (holds: a build that cites the fate decision; breaks: a
  build EPIC shaped from a prototype with no decision recorded).

## Q: What must the EPIC prove, and what is its demo?
- Asked because: the test-scenario interview.
- Answer: yes to the trial run on the two cases, each resolving to the expected style, and to a
  prototype-first project refusing a build without the fate decision; baseline, today's interview.

## Q: Replace the project name and the local path in the verbatim seed?
- Asked because: the repository is public.
- Answer: yes.

## Q: Which risks?
- Asked because: the risk question.
- Answer: yes to the three proposed. RISK-1 four axes (style, tier, archetype, appetite) confuse:
  mitigated, the style gives the default tier. RISK-2 a lighter style is chosen to dodge
  discipline: mitigated, the questions and the gate. RISK-3 low-code is named long before it is
  delivered: accepted, with the planned mark on its phases.

## Added by the owner in round 3

- "We need a project setup stage when we set up the project." → DEC-3
- "Adopt and integrate into existing ones best practices from other techniques and frameworks as
  appropriate." Read by the planner as: a practice taken from a published method goes into the
  skill that already owns its subject, and the new skill holds only what no skill owns. → DEC-8

## Round 4 (the owner's question, after the shape)

## Q: Do the styles build on one another, one a lower level automated inside a higher one, or are they fundamentally different?
- Asked by the owner. The planner's answer: two layers. Discovery (what to build) is one activity
  in every style. Realisation is one of two crafts, engineered or on a platform; only platform
  realisation needs a method of its own. `prototype-first` is discovery plus the gate on top of
  engineered realisation. The direction is engineered realisation run by agents beneath a business
  user's session.
- Answer: yes, re-shape the EPIC to the layered definition.
- → DEC-1, DEC-4, DEC-5, DEC-9 re-shaped; DEC-11 added

## Round 5 (before the freeze)

The planner raised five points; the owner: "apply all five, write the delta, then commit and push".

- One style per repository, not per project; a mixed product is two repositories. → DEC-10
- Two approvals at a promotion: the business user for the content, the technical owner for the
  promotion. → DEC-12
- Workflow prototyping has no owning skill; said in the outline and in the roadmap row of
  `prototype-first-workflow`.
- The spec delta of the new capability is written now, so the spine check passes; the EPIC carries
  the parked line and no PLAN.
- The reuse test: see A-3.

## Assumed by the planner, for the owner to correct

- A-3 The second user of the new skill is the owner's colleagues who scaffold client projects.
  Asked in round 5; applied without a stated answer.

- A-1 A project whose assurance tier is Critical takes the engineered style unless a decision id
  says otherwise (DEC-7). Taken from the published selection criteria; not asked.
- A-2 The three later EPICs and their order (the roadmap rows). Named in round 3's picture and not
  contested; not shaped.
