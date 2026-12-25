# The architecture index page

A product repo's architecture document is one index page, `architecture/modules/architecture/pages/index.adoc`,
that summarises and points; ADRs, use cases, model and diagrams have their own pages.

## The shape

It opens with the scope and the change that made it, then:

1. **Summary.** The use cases delivered, by id, not the purpose again; what changed from the
   earlier plan, each change linked to its ADR.
2. **Scope.** In scope as a table: service, what the user can do, use cases. Out of scope: one line
   naming the change whose story file or No-gos lists it, then only what no record holds yet;
   a postponed item says where it goes.
3. **Stakeholders**, then **Architecture drivers.** Included;
   a driver with an empty `shapes` cell is a gap. Mark assumptions.
4. **Context (C4 L1)**, **Containers (L2)**, **Components (L3)**: a diagram and short text each;
   L3 has a subsection per container that matters.
5. **Key flows.** A sequence diagram per cross-container flow.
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

**Rows.** A change plans each missing row. `components.csv`: list the product package's folder, then
one row per module or package directly in it (not `__init__.py`), an empty one too. The start command
`__main__.py` gets a row with no `package`. `contracts.csv`: one per HTTP server (no specification: `file` empty, `guarded_by` still due). Once a planned or present row has a `package`, the layer check refuses a
hand-written `.importlinter`: carry its own rules into the table, then run
`make architecture-derive OVERWRITE=1` in the same change.

## Consumer needs (a library)

A library for others adds a **Consumer needs** section after the drivers: one row per need
(`N-1`, a generic sentence), never naming a consumer. Each consumer's architecture page maps its
ADRs and use cases onto these ids. A need without a feature, or the reverse, is a library finding.

## Walkthrough and spike

`epic-delivery` says when they run.

- **Walkthrough** (architect with developer, while shaping). Trace each in-scope use case,
  step by step, through the C4 views and ADRs: which container, component and contract do it,
  with which access check (the contract's `guarded_by`; a way past it is a `threat` row). Then check that each driver
  is met by a decision. A step with no home, or an unmet driver, returns the ADR's row to draft.
  Evidence: `evidence/walkthrough.md`.
- **Spike** (a builder, while shaping). A throw-away experiment on one question an ADR
  depends on: yes or no, with evidence, in `evidence/spike-<topic>.md`.
