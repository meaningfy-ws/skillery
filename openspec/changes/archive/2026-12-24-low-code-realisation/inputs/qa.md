# Q&A record (secondary, never groomed)

Shaping session of 2026-12-24. The owner answered through the lead, one question at a time.

fit: 4 · general (a change to the method and its assets) · consulted: none

## What was read

- `epic-planning` with its references, `branch-lifecycle.md`, `live-conversation`,
  `development-style` with its data, `product-discovery`, `clarity-gate`.
- The archived change `2026-12-24-development-styles` (proposal, Q&A, failure case, prior art, seed).
- `openspec/roadmap.yaml`, the specs `development-styles` and `product-discovery`, rules P-0006,
  P-0009, P-0013, P-0017, P-0018.
- Vendor documentation on export and import (`prior-art.md`).

## Round 1

## Q: Which platform is this EPIC for?
- Asked because: the platform substance comes from the owner.
- Answer: Appsmith, NocoDB and n8n.
- → DEC-1

## Q: How is an application on that platform set up, changed, released and looked after today?
- Asked because: the build method must not be invented.
- Answer: everything manually; a person or the agent makes changes in the platforms; git must hold
  the latest state so it can be recreated at any moment. Nothing beyond that is fixed.
- → DEC-2, DEC-3

## Q: One real low-code attempt: asked, done, expected?
- Asked because: failure-first.
- Answer: a real project in progress, name withheld; no finished failure story.
- → assumption A-1

## Q: Who is the colleague, what do they build first, by when?
- Asked because: the how-to page and the demo need a reader.
- Answer: a business owner with minimal technical or terminal skills (the owner typed "tribunal").
  No first application or date: assumption A-2.
- → DEC-9

## Q: Does this EPIC cover prototyping too?
- Asked because: scope.
- Answer: also the prototype-first backlog. After the split round these are other EPICs.

## Q: Is workflow prototyping (n8n) in?
- Asked because: the phase is marked planned.
- Answer: yes, with n8n.
- → DEC-7

## Q: How should discovery get faster?
- Asked because: faster low-code cycles.
- Answer: one session, one question round; screens still corrected one by one. After the split round
  this is the EPIC `one-session-discovery`.

## Q: How is "faster" measured?
- Asked because: the success measure needs inputs and a baseline.
- Answer: time and number of operations overall, engineering lifecycle against low-code lifecycle.
- → DEC-10

## Q: How does the colleague learn to instruct the agents?
- Asked because: first use.
- Answer: a short page, and the agent says the process, where they are, what is next, the options.
- → DEC-8, DEC-9

## Q: What must the EPIC prove; demo; edge cases?
- Asked because: the test-scenario interview.
- Answer: depends on the situation; cannot name one now. The planner derived the scenarios from the
  other answers.

## Q: Which facts must always stay true?
- Asked because: invariants.
- Answer: exactly two. (1) The person always knows the status, what comes next and the options.
  (2) Git always holds the latest platform state, so the application can be recreated from git at any
  moment.
- → INV-1, INV-2

## Q: Which risks?
- Asked because: the risk question.
- Answer: four accepted, all mitigated inside the EPIC: secrets exported into git; an agent damaging
  live data; an export that cannot be loaded back; the EPIC grown and in need of splitting.
- → RISK-1 to RISK-4

## Round 2: the split

## Q: The scope is HUGE; how should it be split?
- Asked because: HUGE is split before planning.
- Answer: four EPICs, each with its own planner and branch, all planned now:
  `low-code-realisation` (this one), `one-session-discovery`, `prototype-first-workflow`,
  `static-page-medium`.
- → DEC-11

## Closing round

Answered by the owner on 2026-12-24. Asked: points 1 to 3 and 5 to 10 with the recommendation
"accept"; answer: "Accept all nine (recommended)".

1. Git holds structure, configuration and demo data, no live records and no secrets. → DEC-2
2. Screens are built and corrected on Appsmith, with no React prototype first. → DEC-7
3. Hand edits reach git at the next capture, with no scheduled capture. → RISK-7 accepted
5. A secret under an unrevealing name could pass the scan. → DEC-5, RISK-1 accepted
6. A workflow that writes data can damage it once active; new ones stay inactive on live. → RISK-2 accepted
7. A platform that cannot be recreated returns the EPIC to shaping. → DEC-4, RISK-3 accepted
8. A platform upgrade can change the export. → RISK-5 accepted
9. "Faster" is one measured run per lifecycle, low-code lower on both and recreated from git. → DEC-10, RISK-8 accepted
10. No finished low-code failure is recorded yet; the trial records one. → RISK-6 accepted

## Q: Are the instances self-hosted community editions?
- Asked because: point 4; the round-trip trial needs disposable copies (A-3).
- Answer: "Yes, all three self-hosted community editions".
- → confirms the editions of A-3; that a copy runs in local containers stays assumed.

## Unconfirmed assumptions (shown in round 1, none named wrong)

1. Low-code has no unit tests of platform configuration; functional demos and end-to-end checks.
2. The three styles, setup questions, both gates and the default tier do not change.
3. The engineered path does not change.
4. Demo data comes from the model's example instances.
5. The platform is one the organisation already runs; this EPIC installs no server.
6. A planned phase out of scope still says so and stops.

## Assumed by the planner

- A-1 The low-code failure case of F-3 is still without details (`failure-case.md`).
- A-2 The first application is the project in progress; no deadline.
- A-3 The instances are self-hosted community editions, and a disposable copy of each can run in
  local containers for the round-trip trial.
- A-4 "Operations" means agent tool calls plus the person's messages and approvals (DEC-10).
