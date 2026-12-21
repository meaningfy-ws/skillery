# EPIC: use-case-requirements — the use case is the requirement

**Parked:** 2026-12-21. Resumes when `architecture-records` is archived.

**Parents:** seed `inputs/seeds/handover-living-specification.md` statement 3, LS 10 and its fallback; `inputs/seeds/handover-modelling-architecture.md` rule 2 of form; `inputs/seeds/session-brief.md`
**Starts after:** `living-specification` archived, `architecture-records` archived. Shares `skills/architecture/` with both and the fixture project of `architecture-records` task 1.2 with `source-changes` and `generated-views`: the second to land rebases and offsets its own bytes.

## Why

In a scaffolded project, behaviour is written three times by hand: White and Blue use cases
(`architecture`, `use-cases-cockburn.md`), OpenSpec spec files `openspec/specs/README.md` calls
"THE TRUTH", and the functional table and use case skeleton of `requirements/index.adoc`. The owner
reads only the use cases (LS handover). The three copies are the recorded failure (DEC-7).

## Appetite

**LARGE.** One reference, its two templates, three skills, one scaffold template and a scaffold
step, the fixture project's use case files, and one of two ways for OpenSpec to reach the use
cases, chosen by a spike. Was MEDIUM until the owner's ruling of 2026-12-21 moved the use cases to
`architecture/use-cases/` and added the spike and the scaffold step.

## Kind

general: none of the three defined kinds.

## Solution outline

- A use case is `architecture/use-cases/<white-name-kebab>/spec.md`, in OpenSpec's compact form: the
  one file the owner reads (DEC-1).
- `openspec/specs/` is never written by hand: a spike first tries to generate it from the use cases
  and to merge a change back into them; if that fails, `openspec/specs` is a relative link to the
  use case folder (DEC-13).
- A use case has a row in `use-cases.csv` whose `file` names it; each scenario carries an id that
  features, tests and pages cite.
- The requirements page stops repeating the use cases; `spec-stewardship` names them.

**The costs, in plain words.** Use cases become Markdown, not AsciiDoc; both templates are
rewritten; OpenSpec sees the use cases only through a generated copy or a link, and a project with
hand-written specs keeps them until it moves them by hand.

## Success measure

- **One copy.** Input: the scaffold templates and the `architecture` templates. Baseline: 3 hand-written
  homes of behaviour (above). Target: 1, the use case file. Not by: a second hand-written file, or
  deleting the non-functional table.
- **OpenSpec still works.** Input: the fixture project of `architecture-records` task 1.2, extended
  here, with the pinned OpenSpec 1.4.1. Baseline: no test runs OpenSpec on a use case. Target: strict
  validation and an archive that ends in the use case file pass, and every use case has its row.
  Not by: a wrapper script around OpenSpec.

## Demo

`pytest tests/test_use_case_spec.py -v` shows a use case file under `architecture/use-cases/`
passing strict validation through `openspec/specs`, a change's new extension merged into it at
archive, and each use case id with its `use-cases.csv` row.

## Key decisions

DEC-1, DEC-6, DEC-10, DEC-12 and DEC-13 follow the owner's ruling of 2026-12-21 (the EPICs follow
the handovers), which supersedes round 2's R-A of 2026-12-20 (`evidence/decisions-log.md`). DEC-4
and DEC-5: owner, 2026-12-20 (R-A, R-E). The detail that makes them buildable is a planner choice,
logged there. The rest: main session defaults shown to the owner (`inputs/qa.md`).

- **DEC-1** The use case's one home is `architecture/use-cases/<white-name-kebab>/spec.md`
  (`architecture-records` DEC-1); nothing in `openspec/specs/` is written by hand. Because: LS
  statement 3 and "One folder" (L19, L228-247, L305). So: the row's `file` names that path.
- **DEC-2** Compact form: a SHALL guarantee line and a metadata line, then scenarios; context in
  `## Purpose`. Because: it passes OpenSpec 1.4.1 and 2.4.1 and keeps every testable rule in a delta.
  So: a Purpose edit is outside deltas and a guard finding a decision line lifts.
- **DEC-3** A scenario identifier is `<UC id>.<key>`, e.g. `UC-W1.E2a`; never reused. Steps are
  never renumbered: an inserted step takes the next unused number. Because: it reuses Cockburn's step key the owner reads.
- **DEC-4** One folder per White use case, holding the White requirement and its Blue ones, each header
  led by its use case id.
- **DEC-5** Starts after both EPICs of the header archived. Because: the row
  needs the tables and the fixture project. So: nothing provisional ships.
- **DEC-6** The integrity guard is not changed here: kind 4's `openspec/specs/*` does not see a use
  case edit (git records the real path, spike probe 8); `source-changes` watches `architecture/`.
- **DEC-7** The failure case is the three copies (Why); the owner's account is the reason.
- **DEC-8** Proof is pytest on the fixture project with the pinned OpenSpec through `npx`, skipped when `npx` is
  absent, plus text tests; no paid scenario run, a recorded skip (`docs/development/README.md#9-definition-of-done`).
- **DEC-9** `requirements/index.adoc` loses its functional table and use case skeleton for one pointer
  to the use cases; the non-functional table stays (drivers are `architecture-records`').
- **DEC-10** `spec-stewardship` states that the use cases in `architecture/use-cases/` are the
  behaviour it cares for, `openspec/specs/` their projection, that a change adding a use case adds
  its planned row, and that its archive replaces OpenSpec's placeholder title and Purpose. So:
  `living-specification`'s table of homes names that home, offset in its body cap.
- **DEC-11** Every byte added to `architecture` is offset in the same skill; no `over_budget` entry.
- **DEC-12** Level and primary actor stay in the use case file; what a Blue use case refines is its
  row's `refines` (`architecture-records` DEC-2); `use-cases.csv` keeps one row per use case id,
  White and Blue. Because: one home per fact. So: a new use case adds its row.
- **DEC-13** Spike first: can `make specs-project` generate `openspec/specs/` from the
  use cases, and can a change archived there end in the use case file? Pass: LS 10's test (one use
  case, two extensions: one requirement, three scenarios, strict validation; a hand-edited copy
  fails the freshness check) and the merge back; the projection is built. Fail: LS L220's fallback,
  `openspec/specs` a relative link to `../architecture/use-cases` (the form an earlier plan of
  this EPIC gated); the link is built. The lead follows the verdict; nobody is asked.

## Rabbit-holes

Migrating a project's existing AsciiDoc catalogue or hand-written specs; checking scenario ids or
rows in projects by a script; making Antora render Markdown; a projection that changes the text.

## No-gos

- Deltas and merge for the model and the other records; no direct edit (`source-changes`).
- Typed pages, view freshness, the orientation index, a rendered use case page (`generated-views`).
- The record header, statuses, the `use-cases.csv` schema, the source folder's path (`architecture-records`).
- Skillery's own `openspec/specs/`; generating `.feature` files by script.
- A guard change; a check or tier row beyond the projection's freshness check.

---

## What Changes

The skills, templates, scaffold and tests the PLAN names; `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `use-case-requirements`: the use case file and its home, how OpenSpec reaches it, its ids and
  row, and its neighbours' wording.

### Modified Capabilities
- `living-specification`: the table of homes names `architecture/use-cases/` as the home of use
  cases and `openspec/specs/` as their projection.

## Impact

New projects write use cases in `architecture/use-cases/`; `openspec/specs` is generated or linked.
