# EPIC: Deployment, risks, threats and stakeholders become records

**Parents:** seeds `inputs/seeds/arc42-requirements.md` (sections 1, 7, 8 and 11) and `inputs/seeds/coverage-comparison.md#needs-with-no-home-as-the-subagent-listed-them`; failure cases F-1 to F-4, `inputs/qa.md`, *Recorded failures*; `architecture-records` DEC-2, DEC-3, DEC-9, DEC-14, DEC-16
**Starts after:** `architecture-records` archived (done, 2026-12-22). It shares files with `product-discovery`, `source-changes` and `generated-views`; the second to land rebases (assumed; order and risk per file: D-6).

## Why

A project that uses the toolkit cannot record four things the arc42 checklist asks of an architecture:

- **Where a component runs** (F-1): no record, no relation, no section of the architecture page.
- **Which risks and debts stand, how urgent, and what is done** (F-2): a `risks.csv` row has a title
  only; debt has no home; a risk with its mitigation lives in a PLAN and is archived with it.
- **How access is controlled and which threats the design faces** (F-3): security is reviewed in
  code, never designed; the walkthrough asks "with which access check" and no cell holds the answer.
- **Who the stakeholders are and which goals come first** (F-4): the drivers checklist asks for an
  owner and a priority per driver; no column holds either.

## Appetite

`LARGE`: four related capabilities on one schema, the page template, one skill's text and the docs
page. No new skill, agent, check or tier row.

## Kind

general: a change to the method and its project templates, none of the three defined kinds.

## Solution outline

- **Deployment:** nodes, and the nodes a component runs on (DEC-3).
- **Risks, debts and threats:** one table, linked to what each concerns and what mitigates it (DEC-4, DEC-5).
- **Access:** a contract names the rule that guards it (DEC-5).
- **Stakeholders and ranked goals:** a driver names its owners and has a priority (DEC-7, DEC-8).
- **One home:** the architecture page includes the tables (DEC-2); who keeps each: D-7 (`design.md`).

## Success measure

- Measured: (a) of eight invalid fixture states, how many `make check-records` rejects with one line
  naming the table, the record and the field, the valid set passing: a `runs_on`, `concerns`,
  `mitigated_by`, `guarded_by` or `owned_by` naming no record; a present risk with no priority; one
  with no measure; one whose kind is outside the three. (b) Of the five new relations, how many appear as triples in
  `build/architecture.ttl`. (c) Whether the scaffolded site builds with the four new sections and
  shows the fixture's rows.
- Inputs: copies of `tests/fixtures/sample-project/`, each seeded by its test; a fresh scaffold.
- Baseline (`evidence/baseline.md#eight-states`): (a) 0 of 8, the unchanged check rejects the valid set too;
  (b) 0 of 5; (c) the page has no such section.
- Target: (a) 8 of 8, and the valid fixture passes; (b) 5 of 5; (c) yes.
- Not reached by: a rule written in the script instead of the schema, code that knows fixture ids,
  a typed copy of a row on a page, or a column that is always empty in the fixture.

## Demo

In a scaffolded project the owner adds a node row, a `runs_on` cell and a threat row mitigated by
`XC-1`; `make check-records` passes, then fails with one line when the cell names a missing id. The
built architecture page shows the Deployment and Risks sections with those rows and no typed copy.

## Key decisions

Each DEC says whose it is: the owner's (2026-12-22, `inputs/qa.md`) or assumed.

- **DEC-1** The four gaps are one EPIC (owner). Because: one schema, one check and one page carry
  all four. So: nothing else from the comparison is taken (No-gos).
- **DEC-2** Every new fact is a row or a column under `architecture/`, checked by
  `make check-records`; a page shows it only by an include or a generated view; a typed relation is
  preferred over prose (owner). Because: one source, managed as docs and as architecture records
  together. So: the page template gains includes and no typed table.
- **DEC-3** A node is a record of a new kind, `nodes.csv`, id `DN-<n>`, with its `environment`; a
  component's `runs_on` names nodes (owner). Because: arc42 section 7 asks for the infrastructure and the
  mapping of blocks to it. So: the project's rows are the source of which component runs where; the
  infrastructure repository's stack README stays the source of image, address and data path, and
  nothing is checked across repositories. Not: a node-to-node relation for topology.
- **DEC-4** `risks.csv` holds risks, debts and threats: a `kind` of the three, a `priority` and a
  `measure` (what is done or why it is accepted), both required once the row is planned or present;
  one id series, `RK-<n>` (owner). A priority is a positive integer, 1 highest, and `kind` is
  required on a draft too (assumed). Because: arc42 section 11 asks for one list ordered by
  priority with measures. So: one table, one page section, its rows kept in priority order.
  Not: likelihood and impact columns; a `threats.csv`.
- **DEC-5** Three relations carry what prose would: a risk row's `concerns` (components and
  decisions) and its `mitigated_by` (rules, decisions and contracts) (owner), and a contract's
  `guarded_by` (rules) (assumed).
  Because: a threat with no mitigation and a contract with no guard then show as empty cells. So: an empty cell is a visible gap, never a failure: a public contract has no
  guard. Cut: risk to use case, risk to driver, component to contract.
- **DEC-6** A PLAN's `RISK-n` stays the risk of its change, and a development change does not edit
  `risks.csv`; a `RISK-n` that outlives the archive is written as an `RK` row, then its only home, by a
  follow-up change after the archive (owner). Because: the fit check of `source-changes` stays strict.
  So: one sentence in the `architecture` skill's Records rule; no check, and the step can be forgotten
  (RISK-7); `epic-planning` and `epic-delivery` are not edited.
- **DEC-7** A stakeholder is a record of a new kind, `stakeholders.csv`, id `SH-<n>`: the role as
  its title and an optional `expectation` (assumed). Not: a contact column (personal data, and it goes stale).
- **DEC-8** A driver gains `owned_by` (stakeholders) and the same `priority` slot (assumed). Because: the
  drivers checklist already asks for both. So: `source` stays what it is, who or what said so; a
  quality goal is a driver, and its decisions are the `shapes` relation that exists.
- **DEC-9** The `architecture` skill says when the rows are written: nodes and `runs_on` at "Verify
  and trace"; threats and `guarded_by` at the walkthrough's access-check question; stakeholders,
  owners and priorities at "Drivers". It names no threat method. The `security` review
  lens and `SECURITY.md` are not changed (assumed).
- **DEC-11** The recorded failure is F-1 to F-4 and the baseline above. Proof is pytest on fixture
  copies and template text tests; no paid run; no `tests/features/` scenario, since no agent and no
  skill description changes.
- **DEC-12** For every artefact it adds or changes, the PLAN states who writes it, who reads it back
  and what confirms it, or its generator, its command and the check that keeps it in step; a gap is
  closed by a task or handed over by name (owner).
## Rabbit-holes

- One relation slot, one target kind in `check_records.py`, but `concerns` and `mitigated_by` name
  two and three: settled by D-1 (`design.md`).
- An include of a table the project has not created: settled by D-3.
- A project with `risks.csv` rows from a release would fail on the required columns. No release holds
  the record tables (the last is 4.6.0), and 4.7.0 waits for this change (owner): RISK-1.
## No-gos

- An arc42 document template, a coverage table, or a topic column on `rules.csv`.
- Any other gap of the comparison: inputs and outputs per partner, start-up scenarios, per-block
  quality attributes, the quality scenario form, a technical glossary, the other section 8 topics.
- A generated view, a joined table, a deployment diagram or a new query.
- The protocol labels of the page's context diagram: they serve none of F-1 to F-4.
- A change to the `security` lens, to any agent, to `epic-planning` or `epic-delivery`.
- A check across repositories; a required set of rows at any tier; records at the Critical tier only.
- Threat modelling as a method of its own (a skill, a category list, a scoring scheme).

---

## What Changes

- `quality/architecture-records/records.yaml`: two classes, the new slots and the risk rule.
- `skills/project-setup/assets/templates/quality/check_records.py` and `render_records.py`: the two
  tables and the five relations.
- `skills/project-setup/assets/templates/architecture/modules/architecture/pages/index.adoc`: four
  sections by include; six tables with a header only beside it.
- `skills/living-specification/SKILL.md`: two rows of its homes table (DEC-6).
- `skills/architecture/SKILL.md` and its references `architecture-index-page.md` and
  `business-requirements-to-architecture.md` (DEC-6, DEC-9).
- `tests/fixtures/sample-project/` and the tests the PLAN names; `quality/setup-manifest.json` by
  `make bundles`; `docs/development/architecture-records.md`; `CHANGELOG.md`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `architecture-records`: two record kinds, the new columns and relations, the risk rule and the
  page's included sections.

## Impact

Projects at the Standard and Critical tiers: a risk row needs a `kind`, and once planned or present a
priority and a measure. No released project has such rows (RISK-1).

## As delivered

PR #868 (the records) and PR #869 (the page and the text) deliver What Changes, the capability and the
impact as above; D-8 to D-11 (`evidence/decisions-log.md`) hold what was decided in delivery. Not got:
`make check-records` in a new project exits 2 until a release holds the schema (`evidence/acceptance.md`).
Review findings left open: issue #870.