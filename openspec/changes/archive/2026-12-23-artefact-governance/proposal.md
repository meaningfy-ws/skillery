# EPIC: Every architecture artefact has one home, a named hand and a check

**Status:** shaped and planned, 2026-12-22; gate run 2 passed, self-scored (`evidence/clarity-gate.md`). DEC-3, DEC-5, DEC-9 and part of DEC-6 and DEC-7 are assumed.

**Parents:** the owner's words (`inputs/qa.md#the-owners-words-2026-12-22`) and round 1 (`inputs/qa.md#round-1-answered-2026-12-22-brought-by-the-lead`); failure cases F-1 to F-7 (`inputs/qa.md#failure-cases-the-recorded-failures-this-epic-answers`); the seeds `inputs/seeds/recheck-artefact-management.md` and `inputs/seeds/handover-architecture-coverage.md`; `architecture-records` DEC-15; `use-case-requirements` RISK-6; `source-changes` DEC-2, DEC-9; `generated-views` DEC-1.
**Starts after:** `architecture-records` archived, `assurance-profile` archived, `conformance-and-drift` archived; and `source-changes` archived, `architecture-coverage` archived (owner, 2026-12-22: waves). Shared files: `design.md`, D-10.

## Why

A project built with the toolkit keeps its architecture as artefacts of two sorts. A **source** is
written by a person and read back by a person. A **derived** artefact is made from a source by a
command. Today nothing says which is which, and they are managed unevenly:

- The scaffold and the modelling workflow name `make generate-models`, but the Makefile has no such
  target and no check that the generated files match the model (F-1).
- A pull request can merge with broken records, a stale `openspec/specs/` copy or a weakened test,
  because the scaffolded CI runs three lint targets and nothing else (F-2).
- A row may name a page or contract that does not exist (F-3), and no script checks a project's use
  case files (F-4).
- An ADR is "Accepted" in the skill and "present" in the table, with no mapping (F-5).
- Two navigator gates do not fit the scaffold's files (F-6).
- No page lists the artefacts, who acts on each and the check that guards it (F-7, O-2).
- Nobody can tell whether the C4 views and the page's prose were read since the records last changed.

## Appetite

`LARGE`: several related capabilities over the scaffold's templates, two workflow files and four
skills' wording. No new skill or agent; no boundary moves.

## Kind

general: a change to the method and its project templates, none of the three defined kinds.

## Solution outline

One registry of artefacts and an overview generated from it (DEC-3, DEC-4); a target and a freshness
check for the model's derived files (DEC-5); checks on the files rows name and on use case files (DEC-6);
a checked read-back of the architecture page (DEC-11); all of them in CI as the tier says (DEC-7); one
status vocabulary, and gates that fit the scaffold (DEC-8, DEC-9).

## Success measure

- Measured: (a) of eight invalid states (a decision row whose page is missing; a present contract row
  whose file is missing; a use case folder no row names; a scenario id repeated in one file; a model
  edited and not regenerated; a generated model file edited by hand; a record changed after the page
  was read; a registry row naming a check that `tiers.tsv` does not hold), how many the checks reject
  with a line naming the file or row; (b) of the architecture checks a Standard scaffold enforces, how
  many its CI workflow runs; (c) whether the overview lists every table of the records schema, every
  architecture check and the three derived artefacts, and a second generation changes nothing.
- Inputs: copies of the fixture project `tests/fixtures/sample-project/`; a rendered Standard scaffold.
- Baseline: (a) 0 of 8, (b) 0 of 4, (c) no overview (`evidence/spike.md#baseline`).
- Target: (a) 8 of 8, and the valid fixture, given its two missing files, still passes; (b) all, the
  model check included; (c) yes, twice.
- Not reached by: matching fixture ids or paths in a script; an overview typed by hand; a list of CI
  targets kept apart from the registry.

## Demo

On a fixture copy the owner deletes one ADR page: `make check-records` names the row and the file. He
edits a driver's title: it says the page must be read again, until `make page-read READER="<his name>"`.
He edits the model: `make check-models` fails until `make generate-models`. He opens the overview and
reads who writes and who confirms the drivers and the use cases, and the check for each.

## Key decisions

The owner's: DEC-1, DEC-2, DEC-4, DEC-8, DEC-11, which files must exist (DEC-6) and that CI runs the
checks (DEC-7). The rest are recommendations, assumed.

- **DEC-1** Every fact has one source, and every other place that shows it is derived by a command
  and guarded by a check (owner, O-1, O-2, O-5). So: this EPIC adds no second copy of any fact.
- **DEC-2** This EPIC takes only the gaps no open EPIC owns; conflicts between open EPICs are fixed by
  amendments the lead makes to them, each re-gated (owner, O-3); their text is in `evidence/amendments.md`.
- **DEC-3** A registry file holds one row per artefact of a project: its owner skill, the workflow
  phase in which a person acts, how the reading is recorded, what it is derived from and by which
  command, and the ids of the tier rows that check it (assumed). Because: that mapping has no home
  today (F-7). Not: a typed page; a column in `tiers.tsv`, which is keyed by check.
- **DEC-4** The catalogue publishes an overview generated from the registry; each scaffolded project
  ships the registry and includes it in its docs site (owner, Q1). A lint proves the registry both
  ways: what a row cites exists; each records table has a row, and each check is cited or set aside.
- **DEC-5** The Makefile template gains `generate-models` and `check-models`, and `tiers.tsv` one row,
  `off enforced enforced` (assumed, Q2). The check regenerates into a temporary folder and compares,
  so a stale file and a hand-edited one are the same finding; a project that generates nothing passes.
- **DEC-6** The file a present record or a planned decision names exists, by `make check-records` (owner, OQ-3);
  each use case file is named by a row and has well-formed, unique scenario ids, by `make check-specs`
  (assumed). No new target or tier row. Because: F-3, F-4.
- **DEC-7** The scaffolded CI runs, on each pull request, the architecture checks the project's tier
  enforces, at Standard and Critical (owner, O-4); the list is read from the registry and the
  project's `CHECKS` (assumed, Q7). The lint job stays as it is.
- **DEC-8** A decision has one status, its row's: draft, planned or present. One sentence maps the ADR
  words to it, and the ADR page carries none (owner, Q3).
- **DEC-9** The gates `drivers`, `c4` and the modelling `examples` get globs that the scaffold's files
  meet and the record tables' folder does not meet by accident (assumed).
- **DEC-10** The recorded failure is F-1 to F-7 and the baseline. Proof is pytest on fixture copies and
  rendered scaffolds; no paid run and no `tests/features/` scenario, since no agent's behaviour changes.
- **DEC-11** The architecture page has one read-back record: the reader, the date and the state of the
  records it was read against; `make check-records` fails when that state has changed (owner, Q6). The
  reader is on `architecture/readers.txt`, never an agent. It judges no prose. Its place: D-6 (owner, OQ-4).
- **DEC-12** The spec deltas are written inline at LARGE, a deviation: the planner is a subagent and
  cannot start another.

## Rabbit-holes

- `skills/architecture/SKILL.md` is near its lint limit: DEC-8 replaces words and adds none.

## No-gos

- Any guard on `architecture/`, the status flip, the fit check, or a watch on contract files outside
  `architecture/` (`source-changes`, by amendment AM-1); any generated view, query or freshness gate for
  pages (`generated-views`); new record kinds or columns (`architecture-coverage`, `product-discovery`).
- Coverage from a use case scenario to a Gherkin scenario (Q5, assumed: a change of its own, `scenario-trace`).
- A lint for rows typed into the page (deferred by `generated-views` DEC-1).
- A check that a `confirmation` command exists or passes, or that a reader is a person.
- A migration script for existing projects.

---

## As delivered

| Part | Stage PR |
|---|---|
| Model targets and their tier row | #878 |
| Named files exist; use case file form | #882 |
| Page read-back | #886 |
| Registry, its lint and the overview | #893 |
| CI job in the scaffold | #896 |
| Decision statuses, three gate globs, documentation | #898 |

Accepted on 2026-12-23. Departures from the PLAN are D-11 to D-20 in `evidence/decisions-log.md`,
each with its reason. Not shown: the demo's pull-request scenario on a GitHub runner. What was left
open is section 7 of `evidence/acceptance-report.md`.

## What Changes

- `skills/project-setup/`: `Makefile.tmpl`, `ci.yaml.tmpl`, the docs navigation, the registry and the
  page that includes it, `check_records.py`, `project_specs.py`, two new scripts, `scaffold.sh`,
  `SKILL.md`, `references/ci-and-infra.md`.
- `skills/assurance-profile/assets/tiers.tsv`: one row.
- `skills/architecture/`, `skills/living-specification/`, `skills/conceptual-modelling/`,
  `skills/linkml-engineering/`: wording; the workflow files of the first and third (three globs).
- The catalogue: `tools/artefact_overview.py`, its page under `docs/development/`,
  `docs/development/architecture-records.md`, `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `artefact-governance`: registry, overview and lint; model targets; page read-back; CI lane.

### Modified Capabilities
- `architecture-records`: the file a row names exists; the form of a use case file.
- `assurance-profile`: one tier row.
- `workflow-definitions`: three gates.

## Impact

At Standard and Critical a pull request that passed before may fail: on a missing file, a use case
file out of form, a page not read since the records changed, or stale model files. `make check-setup`
reports the missing files and changed scripts only; what an existing project copies by hand is listed
in the CHANGELOG (task 6.4). The Script tier and documentation-only projects gain no gate from CI.
