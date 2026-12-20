# EPIC: use-case-requirements — the use case is the requirement

**Parents:** seed `inputs/seeds/handover-living-specification.md` statement 3, LS 10 and its fallback; `inputs/seeds/handover-modelling-architecture.md` rule 2 of form; `inputs/seeds/session-brief.md`
**Starts after:** `living-specification` archived, `architecture-records` archived. Shares `skills/architecture/` with both and the fixture project of `architecture-records` task 1.2 with `source-changes` and `generated-views`: the second to land rebases and offsets its own bytes.

## Why

In a scaffolded project, behaviour is written three times by hand: White and Blue use cases
(`architecture`, `use-cases-cockburn.md`), OpenSpec spec files `openspec/specs/README.md` calls
"THE TRUTH", and the functional table and use case skeleton of `requirements/index.adoc`. The owner
reads only the use cases (LS handover). The three copies are the recorded failure (DEC-7).

## Appetite

**MEDIUM.** One reference, its two templates, three skills, one scaffold template, the fixture
project's use case files; no new check, target or scaffold step.

## Kind

general: none of the three defined kinds.

## Solution outline

- A use case file *is* an OpenSpec spec file, `openspec/specs/<white-name-kebab>/spec.md`, where
  OpenSpec already reads it; nothing moves and nothing is generated.
- A use case is a spec with a row in `use-cases.csv`; the row's `file` names that `spec.md`.
- Each scenario carries an identifier that features, tests and pages cite.
- The requirements page stops repeating the use cases; `spec-stewardship` names them.

**The costs of DEC-1, in plain words.** Use cases become Markdown, not AsciiDoc; both templates are
rewritten; use cases share `openspec/specs/` with other specs, told apart by the csv row.

## Success measure

- **One copy.** Input: the scaffold templates and the `architecture` templates. Baseline: 3 hand-written
  homes of behaviour (above). Target: 1, the use case file. Not by: generating a file, or deleting the
  non-functional table.
- **OpenSpec still works.** Input: the fixture project of `architecture-records` task 1.2, extended
  here, with the pinned OpenSpec 1.4.1. Baseline: no test runs OpenSpec on a use case. Target: strict
  validation and an archive into the use case file pass, and every use case has its row. Not by: a
  wrapper script around OpenSpec.

## Demo

`pytest tests/test_use_case_spec.py -v` shows a use case file passing strict validation, a change's
new extension merged into it by the archive, and each use case id with its `use-cases.csv` row.

## Key decisions

DEC-1, DEC-4, DEC-5, DEC-6, DEC-10 and DEC-12 as worded here: owner, 2026-12-20: go on the main
session's round 2 proposal (R-A, R-E, defined in `evidence/decisions-log.md`); the detail that makes
them buildable is a planner choice, logged there. The rest: main session defaults shown to the owner (`inputs/qa.md`).

- **DEC-1** One file, where OpenSpec reads it: the use case is `openspec/specs/<white-name-kebab>/spec.md`,
  an ordinary folder; no link, no use case folder elsewhere, no migration of a project's `openspec/specs`.
  Because: a source stays where its tool already reads it. So: no `specs-project` target and no
  freshness check (check 16, `inputs/seeds/handover-living-specification.md`). Not: a link from
  `openspec/specs` to an `architecture/use-cases/` folder (every repository turns a folder into a
  link; OpenSpec 1.4.1 has no link handling); a generated second file (a parser and a delta generator).
- **DEC-2** Compact form (D-1): a SHALL guarantee line and a metadata line, then scenarios; context in
  `## Purpose`. Because: it passes OpenSpec 1.4.1 and 2.4.1 and keeps every testable rule in a delta.
  So: a Purpose edit is outside deltas and a guard finding a decision line lifts.
- **DEC-3** A scenario identifier is `<UC id>.<key>` (D-2), e.g. `UC-W1.E2a`; never reused. Steps are
  never renumbered: an inserted step takes the next unused number. Because: it reuses Cockburn's step key the owner reads.
- **DEC-4** One folder per White use case, holding the White requirement and its Blue ones, each header
  led by its use case id.
- **DEC-5** Starts after `living-specification` and `architecture-records` archived. Because: the row
  needs the tables and the fixture project. So: nothing provisional ships.
- **DEC-6** The integrity guard needs no change: its kind 4 pattern `openspec/specs/*` already matches
  every use case file (`fnmatch`'s `*` crosses `/`).
- **DEC-7** The failure case is the three copies (Why); the owner's account is the reason.
- **DEC-8** Proof is pytest on the fixture project with the pinned OpenSpec through `npx`, skipped when `npx` is
  absent, plus text tests; no paid scenario run, a recorded skip (`docs/development/README.md#9-definition-of-done`).
- **DEC-9** `requirements/index.adoc` loses its functional table and use case skeleton for one pointer
  to the use cases; the non-functional table stays (drivers are `architecture-records`').
- **DEC-10** `spec-stewardship` states that a spec a `use-cases.csv` row names is a use case, and that
  a change adding a use case adds its planned row, and its archive replaces OpenSpec's placeholder
  title and Purpose. So: `living-specification`'s table of homes says use cases are those specs, offset in its body cap.
- **DEC-11** Every byte added to `architecture` is offset in the same skill; no `over_budget` entry.
- **DEC-12** Level, primary actor and Refines stay in the use case file; `use-cases.csv` keeps one row
  per use case id, White and Blue: standing and `file`, the White folder's `spec.md`. Because: the file
  is the requirement. So: a new use case adds its row. Not: the metadata line leaving the file, one
  requirement in two homes.

## Rabbit-holes

Migrating a project's existing AsciiDoc catalogue or hand-written specs; checking scenario ids or
rows in projects by a script; making Antora render Markdown.

## No-gos

- Deltas and merge for the model and the other records; no direct edit (`source-changes`).
- Typed pages, view freshness, the orientation index, a rendered use case page (`generated-views`).
- The record header, statuses, the `use-cases.csv` schema, the source folder's path (`architecture-records`).
- Skillery's own `openspec/specs/`; generating `.feature` files by script.
- A new check, target, scaffold step or `tiers.tsv` row.

---

## What Changes

The skills, templates and tests each task names in `tasks.md`; `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `use-case-requirements`: the use case as spec file, its ids and row, and its neighbours' wording.

### Modified Capabilities
- `living-specification`: the table of homes names use cases as the specs `use-cases.csv` names.

## Impact

New projects write use cases as specs in `openspec/specs/`.
