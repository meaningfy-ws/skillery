# EPIC: use-case-requirements — the use case is the requirement

**Parents:** seed `inputs/seeds/handover-living-specification.md` statement 3, LS 10 and its fallback; `inputs/seeds/handover-modelling-architecture.md` rule 2 of form; `inputs/seeds/session-brief.md`
**Starts after:** `living-specification` archived, `architecture-records` archived. Shares the fixture project, `Makefile.tmpl`, `scaffold.sh` and `tiers.tsv` with `source-changes` and `generated-views`: the second to land rebases and offsets its own bytes.

## Why

In a scaffolded project, behaviour is written three times by hand: White and Blue use cases
(`architecture`, `use-cases-cockburn.md`), OpenSpec spec files the scaffolded
`openspec/specs/README.md` calls "THE TRUTH", and the functional table and use case skeleton of
`requirements/index.adoc`. The owner reads only the use cases (LS handover).

## Appetite

**LARGE.** Five skills, the scaffold, the fixture project, and a projection.

## Kind

general: none of the three defined kinds.

## Solution outline

- A use case is one Markdown file, the one the owner reads (DEC-1), with a row that names it; each
  scenario carries an id that features, tests and pages cite.
- `openspec/specs/` is generated from it, and an archived change is brought back into it (DEC-13).
- The requirements page stops repeating the use cases; the skills name their home.

**The costs, in plain words.** Use cases become Markdown, not AsciiDoc; OpenSpec sees them only
through a generated, committed copy, and an archive takes one more command; a project with
hand-written specs keeps them until it moves them by hand, and its `make check-setup` reports the
new scaffold files as missing until then.

## Success measure

- **One copy.** Input: the scaffold templates and the `architecture` templates. Baseline: 3 hand-written
  homes of behaviour (above). Target: 1, the use case file. Not by: a second hand-written file, or
  deleting the non-functional table.
- **OpenSpec still works.** Input: the fixture project `tests/fixtures/sample-project/`, extended
  here, with the pinned OpenSpec 1.4.1. Baseline: no test runs OpenSpec on a use case. Target: strict
  validation and an archive that ends in the use case file pass, and every use case has its row.
  Not by: a wrapper script around OpenSpec.

## Demo

`pytest tests/test_use_case_spec.py -v` (created here) shows a use case file passing strict validation
through `openspec/specs`, a change's new extension merged into it at archive, and each id with its row.

## Key decisions

DEC-1, DEC-6, DEC-10, DEC-12 and DEC-13 follow the owner's ruling of 2026-12-21 (the EPICs follow
the handovers); DEC-4 and DEC-5: owner, 2026-12-20; the rest: main session defaults shown to the
owner (`inputs/qa.md`).

- **DEC-1** The use case's one home is `architecture/use-cases/<white-name-kebab>/spec.md`
  (`architecture-records` DEC-1); no use case is written by hand in `openspec/specs/`. Because: LS
  statement 3 and "One folder". So: the row's `file` names that path; no scaffold template calls
  the copy the truth.
- **DEC-2** Compact form: a SHALL guarantee line and a metadata line, then scenarios; context in
  `## Purpose`. Because: it passes OpenSpec 1.4.1 and 2.4.1 and keeps every testable rule in a delta.
  So: a Purpose edit is outside every delta.
- **DEC-3** A scenario identifier is `<UC id>.<key>`, e.g. `UC-W1.E2a`; never reused. Steps are
  never renumbered: an inserted step takes the next unused number. Because: it reuses Cockburn's step key the owner reads.
- **DEC-4** One folder per White use case, holding the White requirement and its Blue ones, each header
  led by its use case id.
- **DEC-5** Starts after both EPICs of the header archived. Because: the row
  needs the tables and the fixture project.
- **DEC-6** The integrity guard is not changed here: `check_test_integrity.py` sees an edit of a use
  case only through its copy in `openspec/specs/`, until `source-changes` watches `architecture/`.
- **DEC-7** The failure case is the three copies (Why), on the owner's account.
- **DEC-8** Proof is pytest on the fixture project with the pinned OpenSpec through `npx`, skipped when `npx` is
  absent, plus text tests; no paid scenario run, a recorded skip (`docs/development/README.md#9-definition-of-done`).
- **DEC-9** `requirements/index.adoc` loses its functional table and use case skeleton for one pointer
  to the use cases; the non-functional table stays (drivers are `architecture-records`'). So: the
  architecture index page, whose Services row links `UC-1` to that skeleton, cites `UC-W1` instead
  (assumed: a consequence, not new scope).
- **DEC-10** `spec-stewardship` states that the use cases in `architecture/use-cases/` are the
  behaviour it cares for, `openspec/specs/` their projection, that a change adding a use case adds
  its planned row, and that its archive replaces OpenSpec's placeholder title and Purpose. So:
  `living-specification`'s table of homes names that home, within its body cap.
- **DEC-11** Every byte added to `architecture` is offset in the same skill; no `over_budget` entry.
- **DEC-12** Level and primary actor stay in the use case file; what a Blue use case refines is its
  row's `refines` (`architecture-records` DEC-2); every use case id, White and Blue, has its row in
  `use-cases.csv`, at most one present and one not present (`architecture-records` DEC-14). Because:
  one home per fact. So: a project's first use case creates the table, which the scaffold does not ship.
- **DEC-13** `openspec/specs/` is a projection: `make specs-project` copies each use case under a
  marker line, `make check-specs` fails on a copy that is not fresh, `make specs-absorb` writes an
  archived change back to its use case (all created here). Not: LS 10's
  fallback, `openspec/specs` as a link. Because: the spike passed LS 10's test and the merge back
  (`evidence/spike-projection.md`). So: when both sides changed, the command refuses.

## Rabbit-holes

Migrating a project's existing AsciiDoc catalogue or hand-written specs; checking scenario ids or
rows in projects by a script; making Antora render Markdown; a projection that changes the text;
pytest markers beyond what a tagged feature needs to pass the scaffold's gates.

## No-gos

- Deltas and merge for the model and the other records; no direct edit (`source-changes`).
- Typed pages, view freshness, the orientation index, a rendered use case page (`generated-views`).
- The record header, statuses, the `use-cases.csv` schema, the source folder's path (`architecture-records`).
- Skillery's own `openspec/specs/`; generating `.feature` files by script.
- A guard change; a check or tier row beyond the projection's freshness check.

---

## What Changes

- `architecture`: the use case step, its reference, both templates.
- `bdd-gherkin`, `spec-stewardship`, `living-specification`: wording (DEC-3, DEC-10).
- `project-setup`: two pages (DEC-9), the tag hook, the projection, and five templates that call
  `openspec/specs/` the truth (DEC-1); one row of `assurance-profile`'s `tiers.tsv`.
- Fixture project, tests, `CHANGELOG.md`. Files per task: `tasks.md`.

## Capabilities

### New Capabilities
- `use-case-requirements`: the use case file, how OpenSpec reaches it, its ids, row and neighbours.

### Modified Capabilities
- `living-specification`: the table of homes names `architecture/use-cases/` as the home of use
  cases, and `openspec/specs/` as their projection and the home of specs without one.

## Impact

New projects at Standard and Critical, and documentation-only ones, generate and check
`openspec/specs/`; Script has no `openspec/`.
