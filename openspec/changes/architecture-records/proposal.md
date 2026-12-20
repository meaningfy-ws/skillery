# EPIC: Architecture records a person reads and a check validates

**Parents:** seeds `inputs/seeds/handover-modelling-architecture.md` (MA 4, MA 5) and `inputs/seeds/handover-living-specification.md` (the single source, the seven kinds, LS 3, LS 5's two homes, LS 11's read-back field); `inputs/seeds/session-brief.md`; failure case `inputs/qa.md` Q-6
**Starts after:** `living-specification` archived (it owns the statuses and the read-back this EPIC's fields carry). `use-case-requirements` starts after this EPIC and cites DEC-1. Open changes that edit `skills/project-setup/` (`Makefile.tmpl`, `scaffold.sh`) or `tiers.tsv`, namely `integrity-guard`, `conformance-and-drift` and `contracts-in-code`, may land first: the second to land rebases.

## Why

A scaffolded project's architecture is prose a tool cannot read. Its drivers and decisions are
tables typed into the index page; it has no home for a standing risk or a cross-cutting rule; a
component, a contract and a use case have no record of whether they exist yet, who read them, or
how they are confirmed. So a builder guesses which decision a driver shapes, a dangling `ADR-` id
goes unnoticed, and a planner cannot cite a record under `## Records touched`. The initiative's
other EPICs need one source folder and one record form to build on, so this EPIC fixes both first.

## Appetite

`LARGE`: a record schema and a check with tests; the scaffold's architecture templates move to a
new source folder; the tier registry, the Makefile, the scaffold and this repository's CI are
wired; `architecture` and one review lens are touched. No new skill or agent.

## Kind

general: a change to the method and its project templates, none of the three defined kinds.

## Solution outline

- **One source folder,** `architecture/`, read by the site as a second start path; use case files
  stay in `openspec/specs/` (DEC-1).
- **Records are tables,** one per kind; an ADR's typed fields sit in a row (DEC-2).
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

The owner scaffolds a Standard-tier sample project, builds its site and sees the drivers table
rendered from `architecture/`; he adds a driver that cites `ADR-0099`, runs `make check-records`
and reads one line naming that row.

## Key decisions

- **DEC-1** The source folder is `architecture/` at the repository root, a second Antora start path
  of the docs component: `architecture/antora.yml`; prose records in
  `architecture/modules/architecture/pages/` (ADRs under `pages/decisions/`); tables in
  `architecture/modules/architecture/examples/`; the readers list `architecture/readers.txt`. A use
  case file stays at `openspec/specs/<white-name-kebab>/spec.md`, where OpenSpec reads it; nothing
  is linked or moved. Because: the spike chose A' (`evidence/spike.md`: no generator, no copy); a
  source stays where its tool reads it. So: every EPIC of the initiative cites these paths.
- **DEC-2** Form R: one CSV table per kind in `examples/`; an ADR file holds prose only, its typed
  fields in `decisions.csv`; a use case's row in `use-cases.csv` carries its standing fields and
  `file`, and the file's own fields (level, primary actor, what it refines) are
  `use-case-requirements`'; a relation is one cell of space-separated ids. Because: least
  hand-written code that fails every case, and tables render on GitHub and in the site by a plain
  include (spike). Not: a typed header in each prose file, which needs a parser.
- **DEC-3** Identifiers: `DR-<n>` driver, `UC-W<n>` and `UC-B<n>.<m>` use case, `CT-<n>` contract,
  `C-<n>` component, `ADR-<nnnn>` decision, `RK-<n>` standing risk, `XC-<n>` cross-cutting rule.
  Because: `CC-` and `RISK-` are taken (`inputs/qa.md` F-6). So: each table's id column has its
  pattern.
- **DEC-4** The text records are the source; an Enterprise Architect model is a view drawn from
  them for an audience that needs one. So: one sentence in `architecture`.
- **DEC-5** `golden-thread.md` and its provisional note are unchanged; `epic-planning` is not
  edited.
- **DEC-6** The recorded failure is the scaffold's templates as found (typed tables in the index
  page, no home for a risk or a rule) and a dangling reference nothing rejects. No paid agent run.
- **DEC-7** A tier row `records make check-records off enforced enforced`. The check validates what
  exists: no folder or an empty table passes. So: it never demands a full set.
- **DEC-8** The `design` lens reviews each touched record's Confirmation, not only an ADR's.
- **DEC-9** The schema's one home is `quality/architecture-records/records.yaml`, owned by
  `architecture`; projects get it by `make quality-fetch`; the script is `project-setup`'s
  `scripts/quality/check_records.py`. Because: bundles install apart. So: no schema copy in a skill.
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

## Risks

- **RISK-1** LinkML checks no references. Mitigated: the script checks ids and references (spike).
- **RISK-2** `living-specification` names its statuses otherwise. Mitigated: the cross-check aligns
  the schema's enum with its file.
- **RISK-3** The open `project-setup` EPICs edit the same files. Accepted: rebase.
- **RISK-4** `use-case-requirements` defines the use case file. Accepted: this EPIC owns only the
  `use-cases.csv` row and its `file` slot.
- **RISK-5** `architecture` has 40 bytes of headroom and two other EPICs edit it. Mitigated: each
  offsets its own bytes (DEC-11); the second to land re-measures.
- **RISK-6** Records become bureaucracy. Mitigated: Script needs none; the check never asks for a
  full set (DEC-7).
- **RISK-7** LinkML adds 96 packages to every CI run (`design.md` D-10). Accepted: the record tests prove the
  Success measure; the pin is exact.
- **RISK-8** The list proves a name, not a reading. Accepted: the read-back is the person's word.

## Rabbit-holes

- A relation for every pair of kinds: only those the skill already uses (driver shapes decision,
  component depends on component, decision supersedes decision).
- Rendering more than tables by include: views are `generated-views`'.

## No-gos

- No rendering from the records beyond a plain AsciiDoc include: no generated page, diagram or
  `.importlinter` (`generated-views`).
- No deltas, merge or flip from planned to present (`source-changes`); no move of `model/` or of
  `openspec/specs/`.
- No use case scenarios or scenario ids, no edit of `use-cases-cockburn.md` (`use-case-requirements`).
- No Critical-tier records (lifecycle, trust boundary, failure semantics, deployment view); no
  graph or code-to-record tracing; no fitness test per driver; no model versions; no Vale rules;
  no arc42 coverage table; no per-component tier column.
- No check that a change cites a draft record (LS check 15, deferred with the tracing).
- No change to `requirements/index.adoc` beyond its links.

---

## What Changes

- `quality/architecture-records/records.yaml` (new); `quality/README.md`.
- `skills/project-setup/`: the check script and `architecture/` templates (new; the index page and
  ADR-0001 move there), five ROOT pages' links, playbooks, docs workflow, Makefile, scaffold.
  **BREAKING** for a re-scaffold: the architecture pages change path.
- `tiers.tsv` one row; `architecture` (skill, reference, ADR template); one line each in
  `meaningfy-code-review` and `living-specification`; `validate.yml`; `CHANGELOG.md`.
- `tests/`: `test_check_records.py`, `fixtures/sample-project/`, `test_project_setup_templates.py`,
  `code-reviewer.feature`. Files per task: `tasks.md`.

## Capabilities

### New Capabilities
- `architecture-records`: the source folder, the record tables and fields, the readers list, the
  check and its tier.

### Modified Capabilities

## Impact

New scaffolds; `make quality-fetch`'s content; CI time; the sibling EPICs, which cite DEC-1 to
DEC-3, DEC-14 and the sample project.
