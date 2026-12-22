# EPIC: The site shows the use cases, and import contracts come from the components table

**Planned ahead:** 2026-12-22, the owner overrides P-0017 for this round (`inputs/portfolio-review-2026-12-22.md`). Delivery still waits for the two archives below that remain.

**Parents:** seeds in `inputs/seeds/`: `handover-living-specification.md` (LS 4, LS 7, LS 8, checks 8, 10), `handover-modelling-architecture.md` (MA 4's generation half; MA 7's query set, DEC-11), `session-brief.md`; `architecture-records` DEC-1, DEC-2, DEC-14, DEC-16; `use-case-requirements` DEC-1; `source-changes` DEC-1, DEC-5; failure cases DEC-7
**Starts after:** `architecture-records` archived (done), `use-case-requirements` archived, `source-changes` archived. Files shared with open changes: `Makefile.tmpl` and `scaffold.sh` (`mutation-on-changed-code`), `spec-stewardship` (`roadmap-dates`, `product-discovery`).

## Why

The site shows no use case file, so its reader sees no requirement.
Component dependencies sit in `components.csv` and again, translated by hand, in `.importlinter`,
so an import the table forbids passes `make check-architecture`. The records render as RDF, but
only one question is asked of them.

## Appetite

`LARGE`: one copy step, one generator and four queries, tested and wired into the project
templates; two prose edits (DEC-10). No new skill, agent or tier row.

## Kind

general: the toolkit's project templates and scripts.

## Solution outline

- Use case pages copied at build time (DEC-2, DEC-3, DEC-9).
- `.importlinter` generated from `components.csv`, freshness checked (DEC-4, DEC-5).
- The wider query set over the records rendered as RDF (DEC-11).

## Success measure

- Measured: (a) of the use case files the fixture's `use-cases.csv` names, how many have a page in
  the built site; (b) of four wrong states (an import the table forbids, a module no component
  claims, a table not regenerated, a generated file edited by hand), how many fail
  `make check-architecture` with a line naming the cause; (c) of DEC-11's four queries, how many
  return exactly the gaps or relations seeded.
- Inputs: scaffolded projects and copies of `tests/fixtures/sample-project/`, seeded by each test; import-linter 2.16,
  Antora 3.1.14, `@antora/collector-extension` 1.0.3, LinkML 1.12.1.
- Baseline: (a) 0 pages; (b) 0 of 4: nothing compares the table with the imports;
  (c) 0 of 4.
- Target: (a) every file; (b) 4 of 4, and a valid project passes; (c) 4 of 4.
- Not reached by: committing generated pages, an exemption list, or code that knows fixture names.

## Demo

In a scaffolded project: the site with one page per use case; an import the table forbids and a
stale file, each failing `make check-architecture`; a query naming the decision no driver shapes.

## Key decisions

Defaults shown to the owner (`inputs/qa.md`); DEC-2, DEC-4 owner-revised (`evidence/decisions-log.md`);
DEC-11 owner, 2026-12-21, its list of queries assumed.

- **DEC-1** Scope is the use case pages, the generated `.importlinter` and the query set (DEC-11). Deferred until a
  recorded failure: typed page headers (a tool reads the type); the single-home lint (a page
  restates a requirement); the orientation index (an agent reads a whole document for a few
  facts); the pages-owed list (from the tables' diff). So: LS 4's page types and lint, LS 7, LS 8 cut.
- **DEC-2** The Antora collector extension runs a copy step at build time: each `spec.md` in
  `architecture/use-cases/` a `use-cases.csv` row's `file` names becomes a page and a nav entry.
  Because: the file stays in its home; Asciidoctor reads it as written (`evidence/spike.md`).
  So: nothing generated is committed, no freshness gate for pages. Not: pandoc.
- **DEC-3** The use case templates say: no Markdown links, tables or HTML comments; cite
  identifiers. Because: the three render raw (spike probes 2, 9, 20). So: one line in each of the two
  templates of `skills/architecture/assets/`, once `use-case-requirements` has made them Markdown.
- **DEC-4** When a present or planned row of `components.csv` has a package, `.importlinter` is
  wholly generated, and allows the imports either row lists; a hand-written file is overwritten only on
  an explicit flag. Because: one home for component dependencies; a change's branch stays green (owner,
  2026-12-22). So: an exception between components is a `depends_on` entry, never `ignore_imports`; the
  file keeps the scaffold's `domain-no-io` ban and layer order and passes `check_contracts.py`. The
  scaffold's own `.importlinter` counts as hand-written.
- **DEC-5** `make architecture-derive` writes the file; `make check-architecture` first checks it is
  fresh. Because: tier row `layers` already gates that target. So: no new tier row.
- **DEC-6** A regenerated `.importlinter` is an integrity-guard finding (`K6_NAMES`) lifted by a
  decision line. Because: a component change is an architecture change. So: no guard change; the
  realising change's decision line names it, as the flip regenerates it.
- **DEC-7** The recorded failures: the use cases missing from the site; a fixture whose
  `depends_on` omits an import a hand-translated `.importlinter` allows, which nothing fails.
- **DEC-8** Proof: pytest on fixtures, template text tests; no paid run; no scenario sign-off
  (`docs/development/README.md` §9). CI installs import-linter and runs its tests; the Antora builds
  need the network, so only the stage check runs them, not skipped.
- **DEC-9** `make build-docs` passes `--log-failure-level=warn`. Because: a page linking a removed
  use case must fail (spike probe 17). The scaffolded site already builds clean at that level
  (`openspec/changes/archive/2026-12-22-architecture-records/evidence/acceptance.md`).
- **DEC-10** Two prose edits, each byte-neutral: `architecture-guardrails.md`, and the archive step
  `source-changes` DEC-10 adds to `spec-stewardship`; no `over_budget`.
- **DEC-11** The wider RDF query set over the architecture records, work package MA 7
  (`openspec/changes/archive/2026-12-22-architecture-records/inputs/seeds/handover-modelling-architecture.md`,
  "Work packages"), is this EPIC's: the owner's approval of 2026-12-21. Because: rendered as RDF,
  the records answer the walkthrough's questions as queries. So: `make records-rdf` and its one
  query, which driver shapes no decision, stay as `architecture-records` DEC-16 built them; this
  EPIC adds four, one per relation the records hold (assumed; probed on the as-built rendering):
  - `shapes`: which decision no driver shapes;
  - `refines`: which White use case no Blue one refines;
  - `depends_on`: which components depend on each component, directly or through others;
  - `supersedes`: which decisions a later one replaces.

  The rendering holds one node per id, the present row before the planned one. Not: the seed's
  questions about a use case step's component, a use case's service function, or the code path that
  realises a driver, and MA 7's trace check and `golden-thread.md`: no record holds those relations.

## Assumed from unbuilt predecessors

Re-read against the archived predecessors before stage 1; a row that no longer holds revises the PLAN.

| Id | From | Assumed | Used by |
|---|---|---|---|
| A-1 | `use-case-requirements` DEC-1, DEC-4 | one Markdown `architecture/use-cases/<name>/spec.md` per White use case, its Blue ones inside | DEC-2 |
| A-2 | `use-case-requirements` DEC-2, DEC-10 | the file opens with a title heading; its form holds only what Asciidoctor renders as written | DEC-2 |
| A-3 | `use-case-requirements` (its two templates) | `use-case-template-white` and `use-case-template-blue` become `.md`; today they are `.adoc` | DEC-3 |
| A-4 | `use-case-requirements`, Success measure | the fixture holds the use case file its `use-cases.csv` names; today it does not | measure (a) |
| A-5 | `source-changes` DEC-1 | a change adds a planned row; the present one keeps its meaning cells and status until replaced | DEC-4 |
| A-6 | `source-changes` DEC-5 | `make records-flip CHANGE=<id>` exists in `Makefile.tmpl` and makes planned rows present | DEC-4, DEC-6 |
| A-7 | `source-changes` DEC-2, DEC-4 | the guard also reads the decision line of a change archived on the branch | DEC-6 |
| A-9 | `source-changes` DEC-10 | `spec-stewardship` describes the archive step; no such passage exists today | DEC-10 |

The copy step never reads `openspec/specs/`, which `use-case-requirements` DEC-13 generates from the
use case files.

## Risks

- **RISK-1** A use case's link, table or comment shows raw; an Asciidoctor warning in one fails the
  build. Likelihood medium, impact low. Mitigated: DEC-3.
- **RISK-2** `npm run build` builds from a remote git URL; `make build-docs`, which publishes, and the
  tests build the checkout. Low, low. Mitigated: spike probe 16 built it from one.
- **RISK-3** The shared files above. Accepted: the second to land rebases.
- **RISK-4** `project-setup` is near its prose budget. Mitigated: DEC-10.
- **RISK-5** A predecessor is built otherwise than assumed. Medium, medium. Mitigated: the table above.

## Rabbit-holes

- Converting Markdown constructs in the copy step: that is a converter (DEC-2).
- Tiers or layer lists per component: the generator reads only `id`, `status`, `package`, `depends_on`.
- A query tool or a report over the graph: four queries and their tests, no more (DEC-11).

## No-gos

- The deferrals of DEC-1; diagrams rendered from records; API, model or configuration reference
  pages; a glossary; Vale vocabulary or coverage checks.
- A scheduled job; an agent in a derivation; rewriting a hand-written page; Skillery's own docs site.
- A change to the integrity guard, `check_records.py`, `render_records.py` or the record schema.
- Port contracts (`check_port_contracts.py`) and the domain file I/O rule (`mfy-io-in-domain`).

---

## What Changes

Templates, `scaffold.sh` and `architecture-guardrails.md` of `project-setup`;
`spec-stewardship/SKILL.md`; the two use case templates; tests; docs. Files: `tasks.md`.

## Capabilities

### New Capabilities
- `generated-views`: use case pages from the use case files; `.importlinter` from the components
  table, with its freshness check; the queries over the records' RDF.

## Impact

Projects scaffolded afterwards. In an existing project `make check-setup` reports the new files of
`scripts/quality/`; it compares neither docs files nor Makefile lines, so the changelog lists them.
