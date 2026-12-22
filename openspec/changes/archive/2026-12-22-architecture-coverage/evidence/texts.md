# Exact texts of stage 2

## Page sections

Task 2.4, in the template's `index.adoc`. The sections become: 1 Summary, 2 Scope, 3 Stakeholders,
4 Architecture drivers, 5 Context, 6 Containers, 7 Components, 8 Key flows, 9 Deployment,
10 Decisions, 11 Risks, debts and threats, 12 Cross-cutting rules, 13 References. The text of a kept section does not change.

Before the drivers:

```asciidoc
== 3. Stakeholders

[%header,format=csv]
|===
include::example$stakeholders.csv[]
|===
```

After the key flows:

```asciidoc
== 9. Deployment

.Nodes
[%header,format=csv]
|===
include::example$nodes.csv[]
|===

.Components and the nodes they run on
[%header,format=csv]
|===
include::example$components.csv[]
|===
```

After the decisions:

```asciidoc
== 11. Risks, debts and threats

.Risks, debts and threats, priority 1 first
[%header,format=csv]
|===
include::example$risks.csv[]
|===

.Contracts and the rules that guard them
[%header,format=csv]
|===
include::example$contracts.csv[]
|===

== 12. Cross-cutting rules

[%header,format=csv]
|===
include::example$rules.csv[]
|===
```

Built on 2026-12-22 with Antora 3.1.14 and `--log-failure-level=warn`: no message and exit 0, once
with headers only and once with rows.

## Architecture skill

Body plus references, limit 24,576 bytes: 24,120 before, 24,425 after task 2.5, 24,469 after task 2.6.

Task 2.5, `skills/architecture/SKILL.md`:

| Replace | With |
|---|---|
| "Drivers, decisions and their links are rows of" (*Records*) | "Stakeholders, drivers, decisions, contracts, components, nodes, rules, and risks with debts and threats are rows of" |
| "checked by `make check-records`; `read_by`" (*Records*) | "checked by `make check-records`; their links are relation cells, not prose; `read_by`" |
| "never an agent. An Enterprise" (*Records*) | "never an agent. Fill or change a present row's cell by a planned row beside it. A development change does not edit `risks.csv`: a `RISK-n` that outlives the archive is written as an `RK` row, then its only home, by a follow-up change after it. An Enterprise" |
| "the deployment view places the containers;" (step 7) | "the deployment view is `nodes.csv` and each component's `runs_on`;" |
| **Cut 1:** "It is the single source of authority for the ADR template: any other skill or doc" (*Boundary*) | "Any other skill or doc" |

Task 2.6, `skills/architecture/references/architecture-index-page.md`, the cuts first:

| Replace | With |
|---|---|
| **Cut 2:** " This file gives its shape, a library's consumer needs, the walkthrough and the spike." | nothing; step 7 of `SKILL.md` says it |
| **Cut 3:** "; evidence goes to `evidence/` in the change." | "."; each bullet below it names its file |
| **Cut 4:** the last line, "An ADR becomes Accepted only after the walkthrough has passed it." | nothing; `SKILL.md`, *Before you hand over*, asks it |
| **Cut 5:** "The template includes the driver table (`include::example$drivers.csv[]`);" | "Included;", the word the new items use; the template shows the directive |
| **Cut 6:** "The template includes the decision table (`include::example$decisions.csv[]`)." | "Included." |
| "3. **Architecture drivers.**" | "3. **Stakeholders**, then **Architecture drivers.**" |
| after item 5 | "6. **Deployment.** Included: the nodes, then the components (`runs_on`)." |
| "6. **Decisions.**" | "7. **Decisions.**" |
| "7. **Open questions.**" | "8. **Risks, debts and threats.** Included, rows by `priority`, 1 first, then the contracts; an empty `mitigated_by` or `guarded_by` is a gap.", "9. **Cross-cutting rules.** Included." and "10. **Open questions.**" |
| "8. **References.**" | "11. **References.**" |
| "with which access check." (*Walkthrough*) | "with which access check (the contract's `guarded_by`; a way past it is a `threat` row)." |

Task 2.6, `skills/architecture/references/business-requirements-to-architecture.md`, the checklist:

| Replace | With |
|---|---|
| "(who cares about it)" | "(`owned_by`, a `stakeholders.csv` row)" |
| "Drivers prioritised" | "Drivers prioritised (`priority`)" |

## Homes table

Task 2.7, `skills/living-specification/SKILL.md`, *Homes today*:

| Replace the first cell | With |
|---|---|
| "Drivers, ADRs, contracts, components, risks, cross-cutting rules: seven record tables, `make check-records`; C4 views" | "Stakeholders, drivers, ADRs, contracts, components, nodes, standing risks, debts and threats, cross-cutting rules: the record tables, `make check-records`; C4 views" |
| "Risks, a PLAN's invariants" | "A change's risks (`RISK-n`) and invariants" |

## How-to page

Task 2.8, `docs/development/architecture-records.md`:

- **The table list:** rows for `nodes.csv` (`DN-<n>`, `environment`) and `stakeholders.csv` (`SH-<n>`,
  `expectation`); the new columns of `drivers.csv`, `contracts.csv`, `components.csv`, `risks.csv`.
- **After the list:** which tables a new project ships with a header only.
- **Section 2:** who writes a row, who reads it back, what confirms it; a risk row's required cells;
  rows of `risks.csv` stand in priority order, 1 first; to change a present row, a planned row beside it; run
  `make records-rdf` again before a query, since nothing checks that its file is fresh.
- **"Move an existing project", new last step,** for a project that already has the records layout, in
  this order: raise `QUALITY_VERSION` to the release that has the two new tables; copy
  `check_records.py` and `render_records.py` again; add the header-only tables the page includes
  (without them the site shows "Unresolved include directive" and the build still passes); add the new
  columns to the tables you have and fill `kind`, and `priority` and `measure` on each planned or
  present risk; then copy the four sections into your page.
