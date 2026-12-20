# EPIC: The site shows the use cases, and import contracts come from the components table

**Parents:** seeds in `inputs/seeds/`: `handover-living-specification.md` (LS 4, LS 7, LS 8, checks 8, 10), `handover-modelling-architecture.md` (MA 4's generation half), `session-brief.md`; `architecture-records` DEC-1, D-3; `use-case-requirements` DEC-1, D-1; failure cases DEC-7
**Starts after:** `architecture-records` archived, `use-case-requirements` archived, `source-changes` archived. Shared: `Makefile.tmpl`, `scaffold.sh`, the playbooks (`integrity-guard`, `conformance-and-drift`, `contracts-in-code`).

## Why

After the sibling EPICs, a scaffolded project holds two facts twice. The site cannot show the
use case files, so its reader sees no requirement. Component dependencies sit in `components.csv`
and again in `.importlinter`, translated by hand (`architecture-guardrails.md`), so an import the
table forbids passes `make check-architecture` until someone re-translates. This EPIC shows the use
cases in the site as written and generates `.importlinter` from the table, gated on staleness.

## Appetite

`MEDIUM`: one build-time copy step and one generator, with tests; docs templates, Makefile,
scaffold and `records-flip` wired; two prose edits (DEC-10). No new skill, agent or tier row.

## Kind

general: the toolkit's project templates and scripts.

## Solution outline

- One page per use case file, built at build time (DEC-2, DEC-3); a broken link fails (DEC-9).
- `.importlinter` written from `components.csv`; a stale file fails the check (DEC-4, DEC-5).

## Success measure

- Measured: (a) of the fixture's use case folders, how many have a page in the built site; (b) of
  four wrong states (an import the table forbids, a module no component claims, a table not
  regenerated, a generated file edited by hand), how many fail `make check-architecture` with a line
  naming the cause.
- Inputs: the fixtures under `tests/fixtures/generated-views/` and `use-case-requirements`', with
  import-linter 2.16, Antora 3.1.14 and `@antora/collector-extension` 1.0.3.
- Baseline: (a) 0 pages; (b) 0 of 4 traced to the table: no check reads `components.csv` today.
- Target: (a) every folder; (b) 4 of 4, and the valid fixture passes silently.
- Not reached by: committing generated pages, an exemption list, or code that knows fixture names.

## Demo

`pytest tests/test_derive_importlinter.py tests/test_stage_use_cases.py -v` shows the table rendered
into contracts, a stale file failing the check, and a fixture site with one page per use case.

## Key decisions

All are main session defaults, shown to the owner (`inputs/qa.md`). DEC-1 is listed for the owner.

- **DEC-1** Scope is the use case pages and the generated `.importlinter`. Deferred, with triggers:
  - typed page headers: when a tool reads the type;
  - the single-home lint: when a project page is recorded restating a requirement (citing an id is
    allowed, so a script cannot tell the two apart);
  - the orientation index: when a recorded session shows an agent reading a whole document for a
    few facts (`spec-stewardship`'s deferral stands);
  - the pages-owed list: after `source-changes` is archived, from the diff of the tables.

  Because: none has a recorded failure. So: three handover packages (LS 4's page types and lint,
  LS 7, LS 8) are cut.
- **DEC-2** The Antora collector extension runs a copy step at build time: each use case file becomes
  a page and a nav entry. Because: Asciidoctor reads the file as written (`evidence/spike.md`) and
  nothing generated is committed. So: no freshness gate for pages. Not: pandoc, a binary every
  machine would install.
- **DEC-3** The use case templates say: no Markdown links, tables or HTML comments; cite
  identifiers. Because: the three render raw (spike probes 2, 9). So: one line in each of
  `use-case-requirements`' two templates.
- **DEC-4** When `components.csv` has a present or planned row, `.importlinter` is wholly generated;
  otherwise it stays hand-owned. Because: one home for component dependencies. So: an exception
  between components is a `depends_on` entry, never an `ignore_imports` line.
- **DEC-5** `make architecture-derive` writes the file; `make check-architecture` first checks it is
  fresh. Because: tier row `layers` already gates that target. So: no new tier row.
- **DEC-6** A regenerated `.importlinter` is an integrity-guard finding (`K6_NAMES`) lifted by a
  decision line. Because: a component change is an architecture change. So: no guard change;
  the flip regenerates it (D-5), so the realising change's decision line names it.
- **DEC-7** The recorded failures: the use cases missing from the site; a fixture whose
  `depends_on` omits an import a hand-translated `.importlinter` allows, which nothing fails.
- **DEC-8** Proof: pytest on fixtures, Antora builds skipped without `npx`, template text tests; no
  paid run; scenario sign-off not asked (R-0033), recorded as a skip.
- **DEC-9** `make build-docs` passes `--log-failure-level=warn`. Because: a page linking a removed
  use case must fail (spike probe 8).
- **DEC-10** Two prose edits, each byte-neutral: `architecture-guardrails.md`, `spec-stewardship`'s
  *Records at archive*; no `over_budget`.

## Risks

- **RISK-1** A use case's link, table or comment shows raw; an Asciidoctor warning in one fails the
  build. Medium, low. Mitigated: DEC-3.
- **RISK-2** The collector is untried on a remote git URL. Low, medium. Mitigated: task 2.5 builds
  from a `file://` URL.
- **RISK-3** The shared files above. Accepted: the second to land rebases.
- **RISK-4** `project-setup` has about 110 bytes of prose headroom. Mitigated: DEC-10.
- **RISK-5** A component row a change edits is planned until the flip (`source-changes` DEC-1),
  so in no forbidden contract: a forbidden import added on that branch passes, then fails on
  `develop` after the archive and needs a repair PR. Low, medium. Accepted.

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

The files of `tasks.md`.

## Capabilities

### New Capabilities
- `generated-views`: use case pages from the use case files; `.importlinter` from the components
  table, with its freshness check.

### Modified Capabilities

## Impact

Projects scaffolded afterwards.
