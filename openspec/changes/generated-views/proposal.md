# EPIC: The site shows the use cases, and import contracts come from the components table

**Parked:** 2026-12-21. Resumes when `architecture-records`, `use-case-requirements` and `source-changes` are archived.

**Parents:** seeds in `inputs/seeds/`: `handover-living-specification.md` (LS 4, LS 7, LS 8, checks 8, 10), `handover-modelling-architecture.md` (MA 4's generation half; MA 7's query set, DEC-11), `session-brief.md`; `architecture-records` DEC-1, D-3; `use-case-requirements` DEC-1; failure cases DEC-7
**Starts after:** `architecture-records` archived, `use-case-requirements` archived, `source-changes` archived. Shared: `Makefile.tmpl`, `scaffold.sh`, the playbooks (`integrity-guard`, `conformance-and-drift`, `contracts-in-code`).

## Why

The site shows no use case file, so its reader sees no requirement.
Component dependencies sit in `components.csv` and again, translated by hand, in `.importlinter`,
so an import the table forbids passes `make check-architecture`.

## Appetite

`LARGE`: one build-time copy step and one generator, with tests; docs templates, Makefile,
scaffold and `records-flip` wired; two prose edits (DEC-10); the query set over the records' RDF,
with tests (DEC-11). No new skill, agent or tier row. Was MEDIUM until DEC-11: the dropped PLAN
used 22,474 of MEDIUM's 22,528 bytes without the query set.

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
  `make check-architecture` with a line naming the cause.
- Inputs: the fixture project `tests/fixtures/sample-project/` (`architecture-records`),
  extended here; import-linter 2.16, Antora 3.1.14, `@antora/collector-extension` 1.0.3.
- Baseline: (a) 0 pages; (b) 0 of 4 traced to the table: no check reads `components.csv` today.
- Target: (a) every file; (b) 4 of 4, and the valid fixture passes silently.
- Not reached by: committing generated pages, an exemption list, or code that knows fixture names.

## Demo

`pytest tests/test_derive_importlinter.py tests/test_stage_use_cases.py -v` shows the table rendered
into contracts, a stale file failing the check, and a fixture site with one page per use case.

## Key decisions

Defaults shown to the owner (`inputs/qa.md`); DEC-2, DEC-4 owner-revised (`evidence/decisions-log.md`);
DEC-11 owner, 2026-12-21.

- **DEC-1** Scope is the use case pages, the generated `.importlinter` and the query set (DEC-11). Deferred until a
  recorded failure: typed page headers (a tool reads the type); the single-home lint (a page
  restates a requirement); the orientation index (an agent reads a whole document for a few
  facts); the pages-owed list (from the tables' diff). So: LS 4's page types and lint, LS 7, LS 8 cut.
- **DEC-2** The Antora collector extension runs a copy step at build time: each `spec.md` in
  `architecture/use-cases/` a `use-cases.csv` row's `file` names becomes a page and a nav entry.
  Because: the file stays in its home; Asciidoctor reads it as written (`evidence/spike.md`).
  So: nothing generated is committed, no freshness gate for pages. Not: pandoc.
- **DEC-3** The use case templates say: no Markdown links, tables or HTML comments; cite
  identifiers. Because: the three render raw (spike probes 2, 9). So: one line in each of
  `use-case-requirements`' two templates.
- **DEC-4** When `components.csv` has a present or planned row, `.importlinter` is wholly
  generated, contracts from present rows only; a hand-written file is overwritten only on an
  explicit flag. Because: one home for component dependencies; a present fact holds until the
  archive. So: an exception between components is a `depends_on` entry, never `ignore_imports`.
- **DEC-5** `make architecture-derive` writes the file; `make check-architecture` first checks it is
  fresh. Because: tier row `layers` already gates that target. So: no new tier row.
- **DEC-6** A regenerated `.importlinter` is an integrity-guard finding (`K6_NAMES`) lifted by a
  decision line. Because: a component change is an architecture change. So: no guard change; the
  realising change's decision line names it, as the flip regenerates it.
- **DEC-7** The recorded failures: the use cases missing from the site; a fixture whose
  `depends_on` omits an import a hand-translated `.importlinter` allows, which nothing fails.
- **DEC-8** Proof: pytest on fixtures, Antora builds skipped without `npx`, template text tests; no
  paid run; no scenario sign-off (`docs/development/README.md` §9).
- **DEC-9** `make build-docs` passes `--log-failure-level=warn`. Because: a page linking a removed
  use case must fail (spike probe 8).
- **DEC-10** Two prose edits, each byte-neutral: `architecture-guardrails.md`, `spec-stewardship`'s
  *Records at archive*; no `over_budget`.
- **DEC-11** The wider RDF query set over the architecture records, work package MA 7 of
  `architecture-records/inputs/seeds/handover-modelling-architecture.md` (L157, L337), is this
  EPIC's: the owner's approval of 2026-12-21. Because: rendered as RDF, the records answer the
  walkthrough's questions as queries. So: `architecture-records` keeps `make records-rdf` and its
  one query test, which driver shapes no decision (`architecture-records` DEC-16, task 2.6); this
  EPIC adds the other queries over that rendering, with tests on the fixture. Not: the rendering or the record schema.

## Risks

- **RISK-1** A use case's link, table or comment shows raw; an Asciidoctor warning in one fails the
  build. Likelihood medium, impact low. Mitigated: DEC-3.
- **RISK-2** The collector and its copy are untried on a remote git URL.
  Low, medium. Mitigated: the copy and the fixture site are proved on a `file://` URL.
- **RISK-3** The shared files above. Accepted: the second to land rebases.
- **RISK-4** `project-setup` is near its prose budget. Mitigated: DEC-10.

## Rabbit-holes

- Converting Markdown constructs in the copy step: that is a converter (DEC-2).
- Tiers or layer lists per component: the generator reads only `status`, `package`, `depends_on`.

## No-gos

- The deferrals of DEC-1; diagrams rendered from records; API, model or configuration reference
  pages; a glossary; Vale vocabulary or coverage checks.
- A scheduled job; an agent in a derivation; rewriting a hand-written page; Skillery's own docs.
- A change to the integrity guard, `check_records.py` or the record schema.

---

## What Changes

The files the PLAN names.

## Capabilities

### New Capabilities
- `generated-views`: use case pages from the use case files; `.importlinter` from the components
  table, with its freshness check.

## Impact

Projects scaffolded afterwards.
