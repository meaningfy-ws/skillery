# EPIC: Architecture records a person reads and a check validates

**Parents:** seeds `inputs/seeds/handover-modelling-architecture.md` (MA 4, MA 5) and `inputs/seeds/handover-living-specification.md` (the single source, the seven kinds, LS 3, LS 5's two homes, LS 11's read-back field); `inputs/seeds/session-brief.md`; failure case `inputs/qa.md` Q-6
**Starts after:** `living-specification` archived (it owns the statuses and the read-back this EPIC's fields carry). `use-case-requirements` starts after this EPIC and cites DEC-1. Open changes that edit `skills/project-setup/` (`Makefile.tmpl`, `scaffold.sh`) or `tiers.tsv`, namely `integrity-guard`, `conformance-and-drift` and `contracts-in-code`, may land first: the second to land rebases.

## Why

A scaffolded project's architecture is prose a tool cannot read. Its drivers and decisions are
tables typed into the index page; it has no home for a standing risk or a cross-cutting rule; a
component, a contract and a use case have no record of whether they exist yet, who read them, or
how they are confirmed. Only an ADR states a Confirmation, and in free text. So a builder guesses
which decision a driver shapes, a dangling `ADR-` id goes unnoticed, and a planner cannot cite a
record under `## Records touched` because there is none. The other four EPICs of the initiative
(rendering, changes to the source, use cases as requirements) need one source folder and one record
form to build on, so this EPIC fixes both first.

## Appetite

`LARGE`: a record schema and a check with tests; the scaffold's architecture templates move to a
new source folder; the tier registry, the Makefile and the scaffold are wired; `architecture` and
one review lens are touched. No new skill or agent.

## Kind

general: a change to the method and its project templates, none of the three defined kinds.

## Solution outline

- **One source folder.** A project keeps its architecture records in `architecture/`, which the
  documentation site reads as a second start path, so the owner reads them as written on GitHub
  and in the site (DEC-1).
- **Records are tables.** Each of the seven kinds is one table; a prose record (an ADR, a use case)
  keeps its prose and its typed fields sit in one row of a register table (DEC-2).
- **Every record says where it stands.** Each row carries its status, who read it and when, and
  its Confirmation with its strength (DEC-10).
- **One check.** `make check-records` validates every row against one schema and every reference
  against the ids that exist; it prints failures only, one line each (DEC-7, DEC-9).

## Success measure

- Measured: of the six invalid record sets (a missing field, a wrong type, a dangling reference, a
  duplicate id, a planned record with no change, a reviewed Confirmation with no reason), how many
  the check rejects with one line naming file, record and field; and whether the valid set passes
  with no output.
- Inputs: the fixture set under `tests/fixtures/architecture-records/`, run with LinkML 1.12.1.
- Baseline: 0 of 6 rejected; nothing checks records today (DEC-6).
- Target: 6 of 6, and the valid set exits 0 silently.
- Not reached by: loosening the schema, an exemption list, or code that knows the fixture's ids.

## Demo

The owner scaffolds a Standard-tier sample project, builds its site and sees the drivers table
rendered from `architecture/`; he adds a driver that cites `ADR-0099`, runs `make check-records`
and reads one line naming that row.

## Key decisions

- **DEC-1** The source folder is `architecture/` at the repository root, a second Antora start path
  of the docs component: `architecture/antora.yml`; prose records in
  `architecture/modules/architecture/pages/` (ADRs under `pages/decisions/`); tables in
  `architecture/modules/architecture/examples/`; Markdown use cases in `architecture/use-cases/`,
  which Antora does not read. Because: the spike's rule chose A' (`evidence/spike.md`: two lines of
  `antora.yml`, `start_paths` in the playbook, no generator, no copy). So: every EPIC of the
  initiative cites this path. Listed for the owner at the close.
- **DEC-2** Form R: one CSV table per kind in `examples/`; an ADR or use case file holds prose only,
  its typed fields in `decisions.csv` or `use-cases.csv`; a relation is one cell of space-separated
  ids. Because: least hand-written code that fails all six cases, and tables render on GitHub and
  in the site by a plain include (spike). Not: a typed header in each prose file, which needs a
  parser and is not shown on the rendered page.
- **DEC-3** Identifiers: `DR-<n>` driver, `UC-W<n>` and `UC-B<n>.<m>` use case, `CT-<n>` contract,
  `C-<n>` component, `ADR-<nnnn>` decision, `RK-<n>` standing risk, `XC-<n>` cross-cutting rule.
  Because: `CC-` and `RISK-` are taken (`inputs/qa.md` F-6). So: each table's id column has its
  pattern.
- **DEC-4** The text records are the source; an Enterprise Architect model is a view drawn from
  them for an audience that needs one. So: one sentence in `architecture`. Listed for the owner.
- **DEC-5** `golden-thread.md` and its provisional note are unchanged; `epic-planning` is not
  edited.
- **DEC-6** The recorded failure is the scaffold's templates as found (drivers and decisions typed
  into the index page, a status line for one build iteration, no home for a risk or a cross-cutting
  rule) and a fixture with a dangling reference that nothing rejects today. No paid agent run.
- **DEC-7** A tier row `records make check-records off enforced enforced`. The check validates what
  exists: no folder or an empty table passes. So: it never demands a full set.
- **DEC-8** The `design` lens reviews each touched record's Confirmation, not only an ADR's.
- **DEC-9** The schema's one home is `quality/architecture-records/records.yaml`, owned by
  `architecture`; projects get it by `make quality-fetch`; the script is `project-setup`'s
  `scripts/quality/check_records.py`. Because: `architecture` and `project-setup` install as
  separate bundles, so a copy by sibling path breaks, and `quality/` reaches every project at its
  pin. So: no schema copy in any skill.
- **DEC-10** Each row carries `status` (draft, planned, present, as `living-specification` defines
  them), `realised_by` (required when planned), `read_by` and `read_on` (required when planned or
  present), `confirmation_strength` (generated, checked, reviewed) and `confirmation` (always: the
  command or test, or the reason when reviewed).
- **DEC-11** No changed skill grows: each byte added is offset by a cut in the same skill, never by
  deleting a rule; no `over_budget` entry.
- **DEC-12** The one capability's spec delta is written inline by the planner, not by a subagent.
  Because: one capability, and the planner already holds the spike.
- **DEC-13** Proof runs on the fixture set (no pilot project is named: an assumption). The LinkML
  tests skip where LinkML is absent, as the repo's Semgrep tests do; the acceptance runs them at
  1.12.1.

## Risks

- **RISK-1** LinkML checks no references. Mitigated: the script checks ids and references (spike).
- **RISK-2** `living-specification` names its statuses otherwise. Mitigated: the cross-check aligns
  the schema's enum with its file.
- **RISK-3** The open `project-setup` EPICs edit the same files. Accepted: rebase.
- **RISK-4** `use-case-requirements` adds the use case files. Accepted: this EPIC owns only the
  `use-cases.csv` row.
- **RISK-5** `architecture` has 40 bytes of headroom, and `living-specification` and
  `use-case-requirements` edit it too. Mitigated: each EPIC offsets its own bytes; here the drivers
  and decisions tables leave its index-page reference (DEC-11); the second to land re-measures.
- **RISK-6** Records become bureaucracy. Mitigated: Script needs none; the check never asks for a
  full set (DEC-7).

## Rabbit-holes

- A relation for every pair of kinds: only those the skill already uses (driver shapes decision,
  Blue refines White, component depends on component, decision supersedes decision).
- Making Antora render more than tables by include: views are `generated-views`'.

## No-gos

- No rendering from the records beyond a plain AsciiDoc include: no generated page, diagram or
  `.importlinter` (`generated-views`).
- No deltas, merge or flip from planned to present (`source-changes`); no move of `model/`.
- No use case scenarios or scenario ids, no edit of `use-cases-cockburn.md` (`use-case-requirements`).
- No Critical-tier records (lifecycle, trust boundary, failure semantics, deployment view); no
  graph or code-to-record tracing; no fitness test per driver; no model versions; no Vale rules;
  no arc42 coverage table; no per-component tier column.
- No check that a change cites a draft record (LS check 15, deferred with the tracing).
- No change to `requirements/index.adoc` beyond its links.

---

## What Changes

- `quality/architecture-records/records.yaml` (new); `quality/README.md`.
- `skills/project-setup/`: `assets/templates/quality/check_records.py` (new),
  `assets/templates/architecture/` (new, with the index page and ADR-0001 moved from
  `assets/templates/docs/modules/ROOT/pages/`), `nav.adoc`, `requirements/index.adoc` links, both
  playbooks, `ci/docs.yaml.tmpl`, `root/Makefile.tmpl`, `scripts/scaffold.sh`. **BREAKING** for a
  re-scaffold: the architecture pages change path.
- `skills/assurance-profile/assets/tiers.tsv`: one row.
- `skills/architecture/`: `SKILL.md`, `references/architecture-index-page.md`,
  `assets/ADR_TEMPLATE.md`. `skills/meaningfy-code-review/SKILL.md`: one line.
  `skills/living-specification/SKILL.md`: its `architecture` row of the table of homes, offset
  inside its 6,144-byte body cap (DEC-11).
- `tests/`: `test_check_records.py`, `fixtures/architecture-records/`, `test_project_setup_templates.py`,
  `features/agents/code-reviewer.feature`. `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `architecture-records`: the source folder, the record tables and fields, the check and its tier.

### Modified Capabilities

## Impact

Every newly scaffolded project; `make quality-fetch`'s content; the four sibling EPICs, which cite
DEC-1 to DEC-3. Error matrix and invariants: `design.md`.
