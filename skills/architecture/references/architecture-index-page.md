# The architecture index page

The architecture document of a product repo is one index page: `architecture/modules/architecture/pages/index.adoc`.
It summarises and points; the ADRs, use cases, model and diagrams live on their own pages.

## The shape

The page opens with the scope and the change that made it.
Then, in this order:

1. **Summary.** The use cases delivered, by id, not the purpose again; what changed from the
   earlier plan, each change linked to its ADR.
2. **Scope.** In scope as a table: service, what the user can do, use cases. Out of scope: one line
   naming the change whose story file or No-gos lists it, then only what no record holds yet.
3. **Stakeholders**, then **Architecture drivers.** Included;
   a driver with an empty `shapes` cell is a gap. Mark assumptions.
4. **Context (C4 L1)**, **Containers (L2)**, **Components (L3)**: one diagram each, with a short
   text; L3 has one subsection per container that matters.
5. **Key flows.** A sequence diagram per flow that crosses containers.
6. **Deployment.** Included: the nodes, then the components (`runs_on`).
7. **Decisions.** Included.
   A decision's status is its row's: draft while proposed; planned or present once the developer
   accepted it, after the walkthrough. A superseded one keeps its row, its successor's `supersedes`
   names it; a rejected one's draft row and page are removed. Say where the developer's answers are
   recorded.
8. **Risks, debts and threats.** Included, rows by `priority`, 1 first, then the contracts; an empty `mitigated_by` or `guarded_by` is a gap.
9. **Cross-cutting rules.** Included.
10. **Open questions.** A list, or "none".
11. **References.** Use case catalogue, conceptual model, libraries' pages, research.

**Rows.** A change plans each missing row: `components.csv`, one per module or package directly in
the product package (empty ones and `__main__.py` too, the latter with no `package`);
`contracts.csv`, one per HTTP server (no specification: `file` empty, `guarded_by` still due).

## Consumer needs (a library)

A library built for others adds a **Consumer needs** section after the drivers: one row per need
(`N-1`, a generic sentence). The library never names its consumer. Each consumer maps its own ADRs and use cases onto these ids
in its own architecture page. A consumer need with no library feature, or a feature no need asks
for, is a finding for the library.

## Walkthrough and spike

When they run in a delivery is `epic-delivery`'s.

- **Walkthrough** (the architect, with the developer, while shaping). Trace each in-scope use case,
  step by step, through the C4 views and the ADRs: which container and component does each step,
  through which contract, with which access check (the contract's `guarded_by`; a way past it is a `threat` row). Then check that every driver is met by at least
  one decision. A step with no home, or a driver with no decision, sends the ADR's row back to draft.
  Evidence: `evidence/walkthrough.md`.
- **Spike** (a builder, while shaping). A throw-away experiment that answers one question an ADR
  depends on. It ends with yes or no and the evidence, in `evidence/spike-<topic>.md`. Its code is
  not kept.
