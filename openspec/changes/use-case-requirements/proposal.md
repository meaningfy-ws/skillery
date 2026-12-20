# EPIC: use-case-requirements — the use case is the requirement

**Parents:** seed `inputs/seeds/handover-living-specification.md` statement 3, LS 10 and its fallback; `inputs/seeds/handover-modelling-architecture.md` rule 2 of form; `inputs/seeds/session-brief.md`
**Starts after:** `living-specification` archived, `architecture-records` archived. Shares `skills/architecture/` with both, `scaffold.sh` with `architecture-records` and `check_test_integrity.py` with `integrity-guard`: the second to land rebases and offsets its own bytes.

## Why

In a project scaffolded by the toolkit, behaviour is written three times by hand: as White and Blue
use cases (`architecture`, `use-cases-cockburn.md`), as OpenSpec spec files that
`openspec/specs/README.md` calls "THE TRUTH", and as the functional requirements table and use case
skeleton of `requirements/index.adoc`. The copy treated as truth is the one its owner does not read:
he reads the use cases (the owner's account, LS handover). The three copies are the recorded failure
(DEC-7).

## Appetite

**MEDIUM.** One reference, its two templates, three skills, two scaffold files and one guard rule; no new
check or target.

## Kind

general: a change to the method and its templates, none of the three defined kinds.

## Solution outline

- In a project, a use case file *is* the OpenSpec spec file; `openspec/specs` links to the use case
  folder. OpenSpec works on the files the owner reads; nothing is generated (`evidence/spike.md`).
- Each scenario carries an identifier that features, tests and pages cite.
- The integrity guard watches the use case files; the requirements page stops repeating them;
  `spec-stewardship` names them the durable truth.

**The costs of DEC-1, in plain words.** Use cases become Markdown files, not AsciiDoc. The two use case
templates are rewritten. Until `generated-views` renders them, the documentation site does not show the
use cases: the owner reads them in the repository, where GitHub renders Markdown.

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

All are main session defaults, shown to the owner (`inputs/qa.md`); DEC-1 is listed for the owner at the close.

- **DEC-1** One file: the use case is the OpenSpec spec file; `openspec/specs` is a relative link to
  the use case folder. Because: proven on the pin, nothing generated, the handover's own fallback.
  So: no `specs-project` target and no projection freshness check (handover check 16 has nothing to
  check). Not: projection, which needs a parser, a delta generator and a freshness check.
- **DEC-2** Compact form (D-1): a SHALL guarantee line and a metadata line, then scenarios; context in
  `## Purpose`. Because: it passes OpenSpec 1.4.1 and 2.4.1 and keeps every testable rule in a delta.
  So: a Purpose edit is outside deltas and a guard finding a decision line lifts.
- **DEC-3** A scenario identifier is `<UC id>.<key>` (D-2), e.g. `UC-W1.E2a`; never reused. Steps are
  never renumbered: an inserted step takes the next unused number. Because: it reuses Cockburn's step key the owner reads. So: `source-changes` and
  `generated-views` cite this form.
- **DEC-4** One folder per White use case, `<use case folder>/<white-name-in-kebab-case>/spec.md`,
  holding the White requirement and its Blue ones, each header led by its use case id. The use case
  folder's path is `architecture-records` DEC-1's.
- **DEC-5** Starts after `living-specification` and `architecture-records` archived. Because: the link
  needs the folder's path. So: nothing provisional ships.
- **DEC-6** The guard also watches the target of `openspec/specs` when it is a link inside the
  repository. Because: git records the real path. So: no path is written into the guard.
- **DEC-7** The failure case is the three copies in the files (Why); the owner's account is the reason.
- **DEC-8** Proof is pytest on a fixture with the pinned OpenSpec through `npx`, skipped when `npx` is
  absent, plus text tests; no paid scenario run, a recorded skip (§9).
- **DEC-9** `requirements/index.adoc` loses its functional table and use case skeleton for one pointer
  to the use case folder; the non-functional table stays (drivers are `architecture-records`').
- **DEC-10** `spec-stewardship` states that where `openspec/specs` links to the use case folder, the use
  case files are the durable truth the archive merges into; elsewhere `openspec/specs/` stays the truth.
  It is the first statement of behaviour's new home (`living-specification` DEC-3 states today's).
- **DEC-11** Every byte added to `architecture` is offset in the same skill; no `over_budget` entry.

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

- `skills/architecture/references/use-cases-cockburn.md`, `SKILL.md`; the two templates become `.md`.
- `skills/bdd-gherkin/SKILL.md`, `skills/spec-stewardship/SKILL.md`.
- `project-setup`: `scaffold.sh`, `specs-README.md.tmpl`, `requirements/index.adoc`, `check_test_integrity.py`.
- Tests: `tests/test_use_case_form.py`, `tests/test_use_case_spec.py` and its fixture,
  `tests/test_check_test_integrity.py`, `tests/test_project_setup_templates.py`; `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `use-case-requirements`: the use case file as the spec file, its identifiers, the link, the guard's
  view of it, the requirements page and the stewardship wording.

### Modified Capabilities

## Impact

Projects scaffolded afterwards keep their use cases in the use case folder.
