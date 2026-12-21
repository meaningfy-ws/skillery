# EPIC: What is true changes only through a change

**Parked:** 2026-12-21. Resumes when `architecture-records`, `use-case-requirements` and `conformance-and-drift` are archived.

**Parents:** seeds `inputs/seeds/handover-living-specification.md` (statements 5 and 6, "How the source changes", LS 2, LS 3, LS 6, LS 9, checks 12, 13, 15, the three phases) and `inputs/seeds/handover-modelling-architecture.md` (MA 3 context, the rules between kinds); `inputs/seeds/session-brief.md`; `architecture-records` DEC-1, DEC-2, DEC-10; failure cases `inputs/qa.md` F-1, F-4, F-7. LS n and MA n below are the numbered items of these two seeds.
**Starts after:** `architecture-records` archived, `use-case-requirements` archived, `integrity-guard` archived, `conformance-and-drift` archived (`living-specification` before them). Files shared with open changes: `check_test_integrity.py` (`contracts-in-code`, `mutation-on-changed-code`), `Makefile.tmpl`, `scaffold.sh` and `tiers.tsv` (`conformance-and-drift`, `contracts-in-code`, `generated-views`): the second to land rebases.
**Precondition:** a project the owner names has had its records read back by a person; the owner records its name in `evidence/decisions-log.md` before delivery starts.

## Why

In a project that uses the toolkit, anyone can edit the architecture records and the model on any
branch, and nothing notices: the integrity guard does not watch `architecture/` or `model/` (F-4).
The model sits in `model/`, outside the one folder the handover names for the source (LS L228).
A present record can be rewritten in place, and a record read back can change after the reading. A
planned row names a change, yet nothing checks that the change exists (F-7) or ever turns the row
present. A development change can add a component or a required slot that the fit test sent to an
architecture or modelling shape. So the source drifts from what was decided.

## Appetite

`VERY LARGE`: several related capabilities (four guard rules and a guard input, an archive step, one
records rule, one new check with its tier row), a boundary move (`spec-stewardship` widens from
the spec files to the whole source) and a migration: the model moves to `architecture/model/` in
the scaffold and five skills (DEC-9). It was `LARGE` until the owner's ruling of 2026-12-21 added
the move. No new skill or agent.

## Kind

general: a change to the method and its project templates, none of the three defined kinds.

## Solution outline

- **What will be sits beside what is:** a planned row beside the present row of its id (DEC-1).
- **Nobody edits the source outside a change:** the guard (DEC-2 to DEC-4, DEC-14).
- **The archive makes it present:** one deterministic step (DEC-5); a planned row naming no open
  change fails `check-records` (DEC-8).
- **Each change keeps to its kind:** `check-fit` names the shape a development change needs (DEC-6).
- **One source folder:** the model moves into `architecture/model/` (DEC-9).

**What DEC-1 costs, in plain words.** A change that is cut after its records were merged leaves its
planned rows behind until another change removes them; `check-records` points at them (DEC-8).

## Success measure

- Measured: of seven invalid fixture states (a record edit no decision line names; a present row's
  meaning edited under an ordinary decision line; a meaning cell changed with no newer `read_on`;
  the readers list changed under an ordinary line; a planned row naming no open change; a
  development change adding a component row, or editing the model with no ride-along), how many the
  three checks reject with one line naming the file; and whether the archive step writes exactly
  the change's rows and a second run changes nothing.
- Inputs: copies of the one fixture project of `architecture-records`
  (`tests/fixtures/sample-project/`), made git repositories in `tmp_path`.
- Baseline: 0 of 7 rejected; no archive step exists.
- Target: 7 of 7, each passing once its lift, declaration or newer `read_on` is added; the step
  exact and idempotent.
- Not reached by: matching fixture ids or paths in a script, an exemption list, or running a command
  read from a table cell.

## Demo

On a fixture copy, branch `feature/add-cache` (development), the owner adds a component row; `make
check-fit` names the architecture shape it needs. With a planned DR-3 beside the present one and
the change archived, `make records-flip CHANGE=add-cache` prints `drivers.csv: DR-3: planned ->
present, replaces present`; a second run prints nothing.

## Key decisions

Round 2 (owner, 2026-12-20, `evidence/decisions-log.md`) set DEC-1, DEC-3, DEC-4, DEC-6 and DEC-14;
the rest are main session defaults, shown to the owner (`inputs/qa.md`); added detail is a planner choice (`evidence/decisions-log.md`). DEC-2 and
DEC-9 follow the owner's ruling of 2026-12-21.

- **DEC-1** A present row is never edited by a change. A change that alters a present record adds a
  row with the same id and status planned beside it, naming the change in `realised_by`, with its
  own `read_by` and `read_on`; a new record is a planned row with no present row; a row stays draft
  until read back. The uniqueness rule is `architecture-records`' (at most one present and one
  not-present row per id). Because: the table shows what is and what will be, with no delta format,
  parser or merge script. Not: the handover's delta per record merged at archive, nor an edit in place.
- **DEC-2** The guard watches `architecture/`, the model and use cases included: any added, changed or deleted file there
  is a finding, lifted by a decision line of the branch's own naming it; `realised_by`
  lifts nothing. Because: the least new mechanism.
- **DEC-3** A present record is never rewritten: a finding that only a decision line holding the
  path, the id and `wording only` lifts. An ADR is replaced by a new ADR whose `supersedes`
  names it; "replaced" is read from the successor (F-6).
- **DEC-4** The guard also reads the decision lines of changes archived on the branch, so a
  change that realises planned rows, or has a spec delta, names each table and use case file its
  archive touches in a decision line of its `design.md` (F-1). Fix PR #767 (archived spec copies) lands on `develop` before this EPIC starts.
- **DEC-5** An archive step, `make records-flip`, run after `openspec archive`, replaces each present
  row by the change's planned row of its id, or makes a lone planned row present; it runs no command
  from a cell, since the full gates ran each Confirmation.
- **DEC-6** `make check-fit` fails a development change that edits the source, naming the shape it
  needs, unless a declared ride-along covers it; the PLAN sets the rules. Because: "breaking" has no
  script (MA 3), so the declaration is what the check can read.
- **DEC-7** The fit check's tier row is `off advisory enforced`, as the handover places check 13.
- **DEC-8** `check_records.py` fails a planned row whose `realised_by` names no open change folder.
  So: a cut change and a forgotten archive step both show.
- **DEC-9** The model lives in `architecture/model/`: the scaffold and every skill text naming
  `model/` move to it. Because: the handover's source is one folder (LS L228, L234, L264,
  L532); a root `model/` was a stepping stone. Existing repositories: the Makefile's `MODEL_DIR`
  (default `architecture/model`) lets one keep `model/` until it moves, and `check-setup` reports
  the drift, since the scaffold manifest then lists `architecture/model/schema.yaml`. Not: a
  migration script; keeping `model/` (F-9 counted 20 places; the move is paid once here).
- **DEC-10** `living-specification` states the rule of change; `spec-stewardship` cares for the
  whole source and runs the archive step, citing it. Other skills change only the path
  `model/`.
- **DEC-11** The recorded failure is F-1, F-4 and F-7 as found, and a fixture repository where an
  edit to a record outside any change passes the guard today.
- **DEC-12** Proof is pytest on fixture git repositories; no paid run; no scenario sign-off
  (retired by `integrity-guard`); no `tests/features/` scenario: no agent changes.
- **DEC-13** The spec delta is written inline by the planner at LARGE, not by a subagent. Because:
  one capability, and the planner holds the design.
- **DEC-14** The read-back is checked: a change to a row's meaning cells with no newer `read_on`,
  and a change to the readers list of `architecture-records`, are guard findings.
  `architecture-records` owns the list and the check that `read_by` is on it.

## Rabbit-holes

- Classing a model change as breaking: the declaration stands until MA 3 has a script.
- Recording why a present record was removed: the commit and the change hold it.

## No-gos

- Deltas and a merge script for records (DEC-1); a script moving an existing repository's model
  (DEC-9); where an external model consumed at a pinned version sits (open for the owner).
- Anything rendered or generated, including a "replaced by" column (`generated-views`).
- Model versions and breaking-change detection (MA 3, deferred until a model has a second consumer).
- The check that a change builds on a draft (check 15, deferred with tracing, MA 7): it needs
  Records touched parsed, not one rule over the status column.
- Critical-tier records (MA 6); Vale rules; Skillery's own `openspec/specs/`.
- Any change to the guard's spec-delta rule (fix PR #767 owns it);
  `integrity-guard` is not edited.

---

## What Changes

- `skills/project-setup/assets/templates/quality/`: `check_test_integrity.py`, `check_records.py`,
  new `flip_records.py` and `check_fit.py`; `root/Makefile.tmpl`; `scripts/scaffold.sh`.
- `skills/assurance-profile/assets/tiers.tsv`: one row.
- `skills/spec-stewardship/SKILL.md`; `skills/living-specification/SKILL.md`; the `model/` path in
  `conceptual-modelling`, `linkml-engineering`, `project-setup` and `architecture` (DEC-9).
- `tests/`: `test_check_test_integrity.py`, `test_check_records.py`, `test_flip_records.py`,
  `test_check_fit.py`, `test_project_setup_templates.py`, `test_assurance_profile.py`, `test_source_changes_text.py`;
  `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `source-changes`: the source watched, present records kept, the read-back checked, the archive
  step, the claimed planned row, the fit check, the widened stewardship and the model's home.

### Modified Capabilities

## Impact

Standard and Critical projects: four new guard findings; `check-records` gains one rule; Critical
blocks on `check-fit`; new scaffolds put the model in `architecture/model/`, and an existing
repository on `model/` sets `MODEL_DIR` and sees one `check-setup` line. Error matrix and invariants: the PLAN.
