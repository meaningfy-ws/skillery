# EPIC: Architecture records a person reads and a check validates

**Parents:** seeds `inputs/seeds/handover-modelling-architecture.md` (MA 4, MA 5, MA 7) and `inputs/seeds/handover-living-specification.md` (the single source, the seven kinds, LS 3, LS 5's two homes, LS 11's read-back field); `inputs/seeds/session-brief.md`; failure case `inputs/qa.md` Q-6
**Starts after:** `living-specification` archived (it owns the statuses and the read-back this EPIC's fields carry). `use-case-requirements` starts after this EPIC and cites DEC-1. Open changes that edit `skills/project-setup/` (`Makefile.tmpl`, `scaffold.sh`) or `tiers.tsv`, namely `integrity-guard`, `conformance-and-drift` and `contracts-in-code`, may land first: the second to land rebases.

## Why

A scaffolded project's architecture is prose a tool cannot read. Its drivers and decisions are
tables typed into the index page; it has no home for a standing risk or a cross-cutting rule; a
component, a contract and a use case have no record of whether they exist yet, who read them, or
how they are confirmed. So a builder guesses which decision a driver shapes, a dangling `ADR-` id
goes unnoticed, and a planner cannot cite a record under `## Records touched`. The initiative's
other EPICs need one source folder and one record form to build on, so this EPIC fixes both first.

## Appetite

`VERY LARGE`: a record schema with relations, a check and an RDF rendering with tests; the
scaffold's architecture templates move to the source folder every EPIC of the initiative builds
on; the tier registry, the Makefile, the scaffold and this repository's CI are wired;
`architecture` is touched; six stages, task groups 0 to 5. No new skill or agent.

## Kind

general: a change to the method and its project templates, none of the three defined kinds.

## Solution outline

- **One source folder,** `architecture/`: the records, `use-cases/` and `model/`; the site reads it
  as a second start path (DEC-1).
- **Records are instances of a LinkML schema with relations,** kept as one table per kind and
  rendered as RDF, so a walkthrough question is a query (DEC-2, DEC-16).
- **Every record says where it stands:** status, the person who read it and when, its Confirmation
  and strength (DEC-10, DEC-15); a planned row may sit beside the present row (DEC-14).
- **One check,** `make check-records`: rows against one schema, references against existing ids,
  readers against the list; failures only, one line each (DEC-7, DEC-9); run in CI (DEC-13).

## Success measure

- Measured: of the seven invalid record sets (a missing field, a wrong type, a dangling reference, a
  duplicate id, a planned record with no change, a reviewed Confirmation with no reason, a reader
  not on the list), how many the check rejects with one line naming file, record and field; and
  whether the valid set passes with no output.
- Inputs: the sample project `tests/fixtures/sample-project/`, run with LinkML 1.12.1 in CI.
- Baseline: 0 of 7 rejected; nothing checks records today (DEC-6).
- Target: 7 of 7, and the valid set exits 0 silently.
- Not reached by: loosening the schema, an exemption list, or code that knows the fixture's ids.

## Demo

The `@manual` feature `features/architecture-records.feature`, run in task 5.1: the owner scaffolds a Standard-tier sample project, builds its site and sees the drivers table
rendered from `architecture/`; he adds a driver that cites `ADR-0099`, runs the check script and
reads one line naming that row; the render script and one query list the drivers that shape no
decision. Both scripts run directly against this repository's
`quality/architecture-records/records.yaml`, since a scaffold's pin predates it
(`design.md#risks--trade-offs`); `QUALITY_DIR` is never pointed at the repository (task 5.1).

## Key decisions

- **DEC-1** The source folder is `architecture/` at the repository root, a second Antora start path
  of the docs component: `architecture/antora.yml`; prose records in
  `architecture/modules/architecture/pages/` (ADRs under `pages/decisions/`); tables in
  `architecture/modules/architecture/examples/`; the readers list `architecture/readers.txt`; use
  cases in `architecture/use-cases/<white-name-kebab>/spec.md` (`use-case-requirements`); the model
  in `architecture/model/` (`source-changes`). The scaffold writes it at Standard and Critical with
  or without docs, at Script only with docs. Because: `inputs/seeds/handover-living-specification.md#one-folder`
  (owner ruling 2026-12-21), in Antora's `modules/` layout, which the spike chose
  (`evidence/spike.md#verdicts`). So: every EPIC of the initiative cites these paths.
- **DEC-2** The records are instances of one LinkML schema whose classes carry their relations as
  multivalued slots ranging over the target class: `shapes`, `depends_on`, `supersedes`, and
  `refines`, which only a Blue (`UC-B`) row carries and which names White (`UC-W`) ids only (owner,
  2026-12-21) (D-3). They are kept as one CSV table per kind in `examples/`, the form the owner reads on GitHub
  and in the site by a plain include (`evidence/spike.md#verdicts`); a relation cell holds
  space-separated ids, read as `design.md#d-1-the-check-validates-in-process` says. An ADR file holds prose only, its typed fields in `decisions.csv`; a use case's row
  carries its standing fields, `file` and `refines`. Not: YAML instance files (no table to read), a
  typed header in each prose file (a parser).
- **DEC-3** Identifiers: `DR-<n>` driver, `UC-W<n>` and `UC-B<n>.<m>` use case, `CT-<n>` contract,
  `C-<n>` component, `ADR-<nnnn>` decision, `RK-<n>` standing risk, `XC-<n>` cross-cutting rule.
  Because: `CC-` and `RISK-` are taken (`inputs/qa.md` F-6). So: each table's id column has its
  pattern (`design.md#d-3-slots-beyond-dec-10`).
- **DEC-4** The text records are the source; an Enterprise Architect model is a view drawn from
  them for an audience that needs one. So: one sentence in `architecture`.
- **DEC-5** The golden thread is MA 7's matter: `golden-thread.md`, its provisional note and
  `epic-planning` are not edited; the RDF rendering (DEC-16) is what MA 7's wider query set,
  `generated-views` DEC-11, queries.
- **DEC-6** The recorded failure is the scaffold's templates as found (typed tables in the index
  page, no home for a risk or a rule) and a dangling reference nothing rejects. No paid agent run.
- **DEC-7** A tier row `records make check-records off enforced enforced`. The check validates what
  exists: no folder or an empty table passes. So: it never demands a full set.
- **DEC-9** The schema's one home is `quality/architecture-records/records.yaml`, owned by
  `architecture`; projects get it by `make quality-fetch`; the script is `project-setup`'s
  `scripts/quality/check_records.py`. Its `id` is
  `https://github.com/meaningfy-ws/skillery/quality/architecture-records/` (owner, 2026-12-21).
  Because: bundles install apart. So: no schema copy in a skill.
- **DEC-10** Each row carries `status` (draft, planned, present, as `living-specification` defines
  them), `realised_by` (required when planned), `read_by` and `read_on` (required when planned or
  present), `confirmation_strength` (generated, checked, reviewed) and `confirmation` (always: the
  command or test, or the reason when reviewed).
- **DEC-11** No changed skill grows: each byte added is offset by a cut in the same skill, never by
  deleting a rule; no `over_budget` entry.
- **DEC-12** The planner writes the one capability's spec delta inline. Because: one capability.
- **DEC-13** Proof runs on one sample project, `tests/fixtures/sample-project/`, the initiative's
  only one: `use-case-requirements`, `source-changes` and `generated-views` extend it. CI installs
  `linkml==1.12.1`, so the record tests skip nowhere.
- **DEC-14** Per id, at most one present row and at most one row that is not present; any other
  repeat is the duplicate-id error. A reference resolves when any row carries the id. Because: a
  change adds a planned row beside the present one and never edits it (the archive step is
  `source-changes`').
- **DEC-15** `read_by` names a person on `architecture/readers.txt`, never an agent; the check
  rejects any other name.
- **DEC-16** `make records-rdf` renders the checked records as Turtle, one node per id, its IRI the
  project's base IRI plus the id (D-13). Because: the walkthrough's questions as queries
  (`inputs/seeds/handover-modelling-architecture.md#the-records-have-a-schema-of-their-own-ma-4`).
  So: a test answers one ("which driver shapes no decision") by SPARQL. The Turtle conversion is
  untried: spike task 0.1 runs first, with D-13's fallback.

## Risks

- **RISK-1** LinkML checks no references. Mitigated: the script checks ids and references
  (`evidence/spike.md#form-r-tables-validated-by-linkml`).
- **RISK-2** `living-specification` names its statuses otherwise. Mitigated: the cross-check aligns
  the schema's enum with its file.
- **RISK-3** The open `project-setup` EPICs edit the same files. Accepted: rebase.
- **RISK-4** `use-case-requirements` defines the use case file. Accepted: this EPIC owns only the
  `use-cases.csv` row, its `file` and `refines`.
- **RISK-5** `architecture` has 40 bytes of headroom and two other EPICs edit it. Mitigated: each
  offsets its own bytes (DEC-11); the second to land re-measures.
- **RISK-6** Records become bureaucracy. Mitigated: Script needs none; the check never asks for a
  full set (DEC-7).
- **RISK-7** LinkML adds 96 packages to every CI run (`design.md#d-10-ci-installs-linkml`). Accepted: the record tests prove the
  Success measure; the pin is exact.
- **RISK-8** The list proves a name, not a reading. Accepted: the read-back is the person's word.
- **RISK-9** LinkML's Turtle dumper fails on the loaded records. Mitigated: spike 0.1 first; D-13's
  fallback writes the triples with rdflib.

## Rabbit-holes

- A relation for every pair of kinds: only `shapes`, `depends_on`, `supersedes`, `refines`. MA 4's
  `realises` (a code path), `crosses` (a trust boundary) and `confirms` (a test) need records that
  are out of scope.
- Rendering more than tables by include and the RDF file: views are `generated-views`'.

## No-gos

- No generated page, diagram or `.importlinter` (`generated-views`).
- No deltas, merge or flip from planned to present (`source-changes`); no use case file or model
  file placed here (`use-case-requirements`, `source-changes`).
- No use case scenarios or scenario ids, no edit of `use-cases-cockburn.md` (`use-case-requirements`).
- No Critical-tier records (lifecycle, trust boundary, failure semantics, deployment view); no
  code-to-record tracing; no fitness test per driver; no model versions; no Vale rules; no arc42
  coverage table; no per-component tier column; no review lens or ADR template change (MA 5).
- No check that a change cites a draft record (LS check 15, deferred with the tracing).
- No change to `requirements/index.adoc` beyond its links.

---

## What Changes

- `quality/architecture-records/records.yaml` (new); `quality/README.md`.
- `skills/project-setup/`: the check and render scripts and `architecture/` templates (new; the
  index page and ADR-0001 move there), the links of `nav.adoc` and four ROOT pages, playbooks, docs workflow, Makefile,
  scaffold. **BREAKING** for a re-scaffold: the architecture pages change path.
- `tiers.tsv` one row; `architecture` (skill, reference); two lines in `living-specification` (its table of homes and one Common mistakes line);
  `validate.yml`; `CHANGELOG.md`.
- `tests/`: `test_check_records.py`, `test_render_records.py`, `fixtures/sample-project/`,
  `test_project_setup_templates.py`, `manual/architecture-records.feature`. Files per task: `tasks.md`.

As delivered: stages 1 to 5 (PRs 809, 813, 817, 819, 823), the acceptance report (824) and the docs
stage (828). Nothing the shape promised was left out; the delta merged into `openspec/specs/architecture-records`.

## Capabilities

### New Capabilities
- `architecture-records`: the source folder, the record tables, fields and relations, the readers
  list, the check and its tier, the RDF rendering.

### Modified Capabilities

## Impact

New scaffolds; `make quality-fetch`'s content; CI time; the sibling EPICs, which cite DEC-1 to
DEC-3, DEC-14 and the sample project.
