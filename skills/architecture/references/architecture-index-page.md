# The architecture index page

The architecture document of a product repo is one index page: `architecture/modules/architecture/pages/index.adoc`.
It summarises and points; the ADRs, use cases, model and diagrams live on their own pages. This file
gives its shape, a library's consumer needs, the walkthrough and the spike.

## The shape

A status line opens the page: draft or accepted, the date, the scope, and the change that made it.
Then, in this order:

1. **Summary.** What this version delivers and what changed from the earlier plan, each change
   linked to its ADR.
2. **Scope.** In scope as a table: service, what the user can do, use cases. Out of scope as a
   short list, with where it goes later.
3. **Architecture drivers.** The template includes the driver table (`include::example$drivers.csv[]`);
   a driver with an empty `shapes` cell is a gap. Mark assumptions.
4. **Context (C4 L1)**, **Containers (L2)**, **Components (L3)**: one diagram each, with a short
   text; L3 has one subsection per container that matters.
5. **Key flows.** A sequence diagram per flow that crosses containers.
6. **Decisions.** The template includes the decision table (`include::example$decisions.csv[]`).
   Say above it who decided: *Accepted* is the developer's decision; *Proposed* the author's call,
   awaiting review; *Partly accepted* mixes both (the ADR's status line says which). Say where the
   developer's answers are recorded.
7. **Open questions.** A list, or "none".
8. **References.** Use case catalogue, conceptual model, libraries' pages, research.

## Consumer needs (a library)

A library built for others adds a **Consumer needs** section after the drivers: one row per need
(`N-1`, a generic sentence). The library never names its consumer. Each consumer maps its own ADRs and use cases onto these ids
in its own architecture page. A consumer need with no library feature, or a feature no need asks
for, is a finding for the library.

## Walkthrough and spike

Both check the architecture before code depends on it; evidence goes to `evidence/` in the change.
When they run in a delivery is `epic-delivery`'s.

- **Walkthrough** (the architect, with the developer, while shaping). Trace each in-scope use case,
  step by step, through the C4 views and the ADRs: which container and component does each step,
  through which contract, with which access check. Then check that every driver is met by at least
  one decision. A step with no home, or a driver with no decision, sends the ADR back to Proposed.
  Evidence: `evidence/walkthrough.md`.
- **Spike** (a builder, while shaping). A throw-away experiment that answers one question an ADR
  depends on. It ends with yes or no and the evidence, in `evidence/spike-<topic>.md`. Its code is
  not kept.

An ADR becomes Accepted only after the walkthrough has passed it.
