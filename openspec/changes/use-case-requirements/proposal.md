# EPIC: use-case-requirements — the use case is the requirement

**Parents:** seed `inputs/seeds/handover-living-specification.md` statement 3, LS 10 and its fallback; `inputs/seeds/handover-modelling-architecture.md` rule 2 of form; `inputs/seeds/session-brief.md`
**Starts after:** `living-specification` archived, `architecture-records` archived. Shares `skills/architecture/` with both, `scaffold.sh` with `architecture-records` and `check_test_integrity.py` with `integrity-guard`: the second to land rebases and offsets its own bytes.

## Why

In a scaffolded project, behaviour is written three times by hand: White and Blue use cases
(`architecture`, `use-cases-cockburn.md`), OpenSpec spec files `openspec/specs/README.md` calls
"THE TRUTH", and the functional table and use case skeleton of `requirements/index.adoc`. The owner
reads only the use cases (LS handover). The three copies are the recorded failure (DEC-7).

## Appetite

**MEDIUM.** One reference, its two templates, four skills, two scaffold files, one guard rule, the use
case row of the record schema; no new check or target.

## Kind

general: none of the three defined kinds.

## Solution outline

- A use case file *is* the OpenSpec spec file, the one the owner reads; `openspec/specs` links to the
  use case folder; nothing is generated (`evidence/spike.md`).
- Each scenario carries an identifier that features, tests and pages cite.
- The guard watches the use case files; the requirements page stops repeating them;
  `spec-stewardship` names them the truth.

**The costs of DEC-1, in plain words.** Use cases become Markdown, not AsciiDoc; both templates are
rewritten; until `generated-views` renders them the site does not show them: the owner reads them on
GitHub, which renders Markdown.

## Success measure

- **One copy.** Input: the scaffold templates and the `architecture` templates. Baseline: 3 hand-written
  homes of behaviour (above). Target: 1, the use case file. Not by: generating a file, or deleting the
  non-functional table.
- **OpenSpec still works.** Input: the fixture of task 1.2 with the pinned OpenSpec 1.4.1. Baseline:
  no test runs OpenSpec on a use case. Target: strict validation and an archive through the link pass.
  Not by: a wrapper script around OpenSpec.

## Demo

`pytest tests/test_use_case_spec.py -v` shows a use case file passing strict validation and a change's
new extension merged into it through the link; a scaffolded project's `openspec/specs` opens the use
case folder.

## Key decisions

All are main session defaults, shown to the owner (`inputs/qa.md`; DEC-12 the cross-check's, `evidence/decisions-log.md`); DEC-1 goes to the owner at the close.

- **DEC-1** One file: the use case is the OpenSpec spec file; `openspec/specs` is a relative link to
  the use case folder. Because: proven on the pin, nothing generated, the handover's own fallback.
  So: no `specs-project` target and no projection freshness check (handover check 16). Not: projection, which needs a parser, a delta generator and a freshness check.
- **DEC-2** Compact form (D-1): a SHALL guarantee line and a metadata line, then scenarios; context in
  `## Purpose`. Because: it passes OpenSpec 1.4.1 and 2.4.1 and keeps every testable rule in a delta.
  So: a Purpose edit is outside deltas and a guard finding a decision line lifts.
- **DEC-3** A scenario identifier is `<UC id>.<key>` (D-2), e.g. `UC-W1.E2a`; never reused. Steps are
  never renumbered: an inserted step takes the next unused number. Because: it reuses Cockburn's step key the owner reads.
- **DEC-4** One folder per White use case, `<use case folder>/<white-name-in-kebab-case>/spec.md`,
  holding the White requirement and its Blue ones, each header led by its use case id. The use case
  folder's path is `architecture-records` DEC-1's.
- **DEC-5** Starts after `living-specification` and `architecture-records` archived. Because: the link
  needs the folder's path. So: nothing provisional ships.
- **DEC-6** The guard also watches the target of `openspec/specs` when it is a link inside the
  repository. Because: git records the real path. So: no path is written into the guard.
- **DEC-7** The failure case is the three copies (Why); the owner's account is the reason.
- **DEC-8** Proof is pytest on a fixture with the pinned OpenSpec through `npx`, skipped when `npx` is
  absent, plus text tests; no paid scenario run, a recorded skip (§9).
- **DEC-9** `requirements/index.adoc` loses its functional table and use case skeleton for one pointer
  to the use case folder; the non-functional table stays (drivers are `architecture-records`').
- **DEC-10** `spec-stewardship` states that where `openspec/specs` links to the use case folder, the use
  case files are the durable truth the archive merges into; elsewhere `openspec/specs/` stays the truth.
  So: `living-specification`'s table of homes says the same in its behaviour row, offset in its body cap.
- **DEC-11** Every byte added to `architecture` is offset in the same skill; no `over_budget` entry.
- **DEC-12** Level, primary actor and Refines stay in the use case file; `use-cases.csv` keeps one row
  per use case id, White and Blue: standing and `file`, the White folder's `spec.md`. Because: the file
  is the requirement. So: `refines` leaves the table (D-7); a new use case adds its row. Not: the
  metadata line leaving the file, one requirement in two homes.

## Rabbit-holes

Migrating a project's existing AsciiDoc catalogue or hand-written specs; checking scenario ids in
projects by a script; making Antora render Markdown.

## No-gos

- Deltas and merge for the model and the other records; no direct edit (`source-changes`).
- Typed pages, view freshness, the orientation index, a rendered use case page (`generated-views`).
- The record header, statuses, the source folder's path (`architecture-records`).
- Skillery's own `openspec/specs/`; generating `.feature` files by script.
- A new check, target or `tiers.tsv` row.

---

## What Changes

The skills, templates, scripts and tests each task names in `tasks.md`; `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `use-case-requirements`: the use case file as spec file, its ids, the link, the guard's view, the
  requirements page, the stewardship wording.

### Modified Capabilities
- `architecture-records`: `--no-docs` keeps `architecture/use-cases/` only; no `refines` column (DEC-12).

## Impact

Projects scaffolded afterwards keep their use cases in the use case folder.
