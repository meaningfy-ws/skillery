# Failure case, 2026-12-23 (secondary, never groomed)

Recorded before any skill or agent is proposed (failure-first). Project and client names are left
out on purpose: this repository is public. The owner knows which cases are meant.

## F-1 The catalogue offers one lifecycle

- **Prompt.** A business user wants to build an application by talking with the agent: a narrative,
  some functional requirements, then a prototype they can see and steer.
- **What comes out today.** `project-setup`'s interview resolves an archetype (product, library,
  doc-only) and an assurance tier (Script, Standard, Critical). Neither names a lifecycle. The only
  lifecycle the catalogue routes to is architect, then planner, then implementer, under the
  `cosmic-python` layers and tests first (rule P-0013, hard, no exemption). `product-discovery`
  gives a React prototype before an EPIC, but as a step in front of that same lifecycle.
- **What should come out.** The project chooses one named development style, and the style decides
  which lifecycle runs, which setup and tools it calls and which evidence proves the work done.
- **Source.** The owner's seed (`seeds/2026-12-23-owner-seed.md`) and the survey of the catalogue of
  this day (`qa.md`, *What was read*). Stated from the catalogue's files; no session transcript
  shows it yet, so the behavioural baseline is still to run.

## F-2 A prototype with no method (the governance-platform project)

- **What happened.** In a project where a business user steers a live React prototype, the agent
  invented widgets, fields and seed records nobody asked for, and a separate demo application
  drifted away from the real user interface.
- **What the project did.** It wrote its own rules: start the mock application first and invent
  nothing; one codebase with a typed port, a mock adapter and a live adapter; agree before the build
  whether a change is kept on screen only, per user or system-wide.
- **Source.** That project's agent rules and delivery documents, as read on 2026-12-23. The owner
  named the project as an example on the same day.
- **Not known.** The prompts and outputs of the sessions where it went wrong.

## F-3 A business user who wants a low-code application (the low-code case)

- **What the owner said.** A second example: a business user who wants a no-code or low-code
  application.
- **Not known.** What was asked, what the agent did and what should have happened. To be supplied
  by the owner before the low-code EPIC is shaped; the frame EPIC does not depend on it.
