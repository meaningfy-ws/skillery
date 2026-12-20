# EPIC: What is true changes only through a change

**Parents:** seeds `inputs/seeds/handover-living-specification.md` (statements 5 and 6, "How the source changes", LS 2, LS 3, LS 6, LS 9, checks 12, 13, 15, the three phases) and `inputs/seeds/handover-modelling-architecture.md` (MA 3 context, the rules between kinds); `inputs/seeds/session-brief.md`; `architecture-records` DEC-1, DEC-2, DEC-10; failure cases `inputs/qa.md` F-1, F-4, F-7
**Starts after:** `architecture-records` archived, `use-case-requirements` archived, `integrity-guard` archived (`living-specification` before them). Files shared with open changes: `check_test_integrity.py` (`contracts-in-code`, `mutation-on-changed-code`), `Makefile.tmpl`, `scaffold.sh` and `tiers.tsv` (`conformance-and-drift`, `contracts-in-code`, `generated-views`): the second to land rebases.

## Why

In a project that uses the toolkit, the architecture records and the model can be edited by anyone,
on any branch, and nothing notices: the integrity guard watches tests, scenarios and gates, not
`architecture/` or `model/` (F-4). An accepted decision can be rewritten in place. A row marked
planned names a change, yet nothing checks that the change exists (F-7) and nothing ever turns it
present. A development change can add a component or a required slot although the fit test sent
that work to an architecture or modelling shape. So the source drifts from what was decided, and
"planned" stops meaning anything.

## Appetite

`LARGE`: several related capabilities (two guard rules and a guard input, an archive step, one
records rule, one new check with its tier row) and a boundary move: `spec-stewardship` widens from
the spec files to the whole source. No new skill or agent.

## Kind

general: a change to the method and its project templates, none of the three defined kinds.

## Solution outline

- **Git is the merge.** A change edits the records and the model on its own branch; a row it adds or
  changes names the change that will build it, planned once read back, draft until then (DEC-1).
- **Nobody edits the source outside a change.** The guard fails an edit to `architecture/` or
  `model/` that no decision line names; an accepted decision is never rewritten; an archived copy
  of a spec delta is no finding (DEC-2 to DEC-4).
- **The archive makes it present.** One deterministic step turns the archived change's planned rows
  present (DEC-5); a planned row naming no open change fails `check-records` (DEC-8).
- **Each change keeps to its kind.** A development change that alters the records, or edits the
  model without a declared ride-along, fails `check-fit` and is told which shape it needs (DEC-6).

**What DEC-1 costs, in plain words.** A change that is cut after its records were merged leaves its
planned rows behind until another change removes them; `check-records` points at them. While a
change that edits a present record is in flight, the source shows the new, planned text, and the old
present text is only in git history until the archive.

## Success measure

- Measured: of five invalid fixture states (an edit to a record that no decision line names; an
  accepted decision rewritten with an ordinary decision line; a planned row naming no open change; a
  development change adding a component row; a development change editing the model with no
  ride-along), how many the three checks reject with one line naming the file; and whether the
  archive step turns exactly the change's planned rows present and a second run changes nothing.
- Inputs: fixture git repositories that the tests build in `tmp_path`.
- Baseline: 0 of 5 rejected; no archive step exists.
- Target: 5 of 5, each passing once its lift or declaration is added; the step exact and idempotent.
- Not reached by: matching fixture ids or paths in a script, an exemption list, or running a command
  read from a table cell.

## Demo

On a fixture project's branch `feature/add-cache`, a development change, the owner adds a component
row and runs `make check-fit`: one line names the architecture shape it needs. After the change is
archived he runs `make records-flip CHANGE=add-cache` and reads `drivers.csv: DR-3: planned ->
present`; a second run prints nothing.

## Key decisions

All are main session defaults, shown to the owner (`inputs/qa.md`). DEC-1 and DEC-9 depart from the
handover and are listed for the owner at the close.

- **DEC-1** Git is the merge for the records and the model: a change edits rows and schema files on
  its branch; a row it adds or changes carries `realised_by` naming the change that will build it,
  status planned once read back, draft until then. Because: no delta format, parser or merge script, and two changes on one row
  meet as a git conflict, not a silent overwrite. So: behaviour keeps OpenSpec's own merge
  (`use-case-requirements`). Not: the handover's delta per record merged at archive, which keeps the
  present text during the build but needs all three pieces.
- **DEC-2** The guard watches `architecture/` and `model/`: any added, changed or deleted file there
  is a finding, lifted by a decision line of the branch's own naming it (design D-1, D-3).
  `realised_by` lifts nothing; it is the row's status. Because: the least new mechanism. So: the
  wording exception is a decision line in the commit message.
- **DEC-3** An accepted decision is never rewritten: a change to a present ADR's `decisions.csv` row
  or its prose file is a finding that only a decision line holding the path, the ADR id and
  `wording only` lifts. Replacing a decision is a new ADR row whose `supersedes` names it; the old one is not
  edited, and "replaced" is read from the successor (F-6).
- **DEC-4** The guard also reads the decision lines of changes archived since the merge base. A
  change that realises planned rows names each table the archive step will touch in a decision line
  of its `design.md`. Because: the archive moves the change folder, whose lines the guard skips
  (F-1). The guard's spec-delta rule stops matching archived copies (F-3, design D-10).
- **DEC-5** An archive step, `make records-flip`, runs after `openspec archive` and turns the
  change's planned rows present; it runs no command from a cell, because the full gates already ran
  each Confirmation (design D-4).
- **DEC-6** `make check-fit` fails a development change that edits the source, naming the shape it
  needs, unless a TINY or SMALL change declares the file a ride-along; a record table never rides
  along, nor a page; a use case and its `use-cases.csv` row are exempt (design D-6). Because: "breaking" has no script (MA 3), so the declaration is what the
  check can read.
- **DEC-7** The fit check's tier row is `off advisory enforced`, as the handover places check 13.
- **DEC-8** `check_records.py` fails a planned row whose `realised_by` names no open change folder.
  So: a cut change and a forgotten archive step both show.
- **DEC-9** The model stays in `model/`. Because: one path meets the one-home rule, and moving it
  touches 20 places and breaks existing repositories (F-9).
- **DEC-10** `living-specification` states the rule of change (a change names each source file it
  edits; planned turns present at the archive of the change it names); `spec-stewardship` cares
  for the whole source and runs the archive step, citing it. `epic-planning`, `architecture` and
  `project-setup` prose are not edited.
- **DEC-11** The recorded failure is F-1, F-4 and F-7 as found, and a fixture repository where an
  edit to a record outside any change passes the guard today.
- **DEC-12** Proof is pytest on fixture git repositories and tables; no paid run; no scenario
  sign-off (R-0033); no `tests/features/` scenario, since no agent changes.
- **DEC-13** The one capability's spec delta is written inline by the planner at LARGE, not by a
  subagent. Because: one capability, and the planner holds the design.

## Rabbit-holes

- Classing a model change as breaking: the declaration stands until MA 3 has a script.
- Recording why a present record was removed: the commit and the change hold it.

## No-gos

- Deltas and a merge script for records (DEC-1); the model's move (DEC-9).
- Anything rendered or generated, including a "replaced by" column (`generated-views`).
- Model versions and breaking-change detection (MA 3, deferred until a model has a second consumer).
- The check that a change builds on a draft (check 15, deferred with tracing, MA 7): it needs
  Records touched parsed, not one rule over the status column.
- Critical-tier records (MA 6); Vale rules; Skillery's own `openspec/specs/`.
- Any other change to the guard's spec-delta rule than not matching archived copies (D-10);
  `integrity-guard` is not edited.

---

## What Changes

- `skills/project-setup/assets/templates/quality/`: `check_test_integrity.py`, `check_records.py`,
  new `flip_records.py` and `check_fit.py`; `root/Makefile.tmpl`; `scripts/scaffold.sh`.
- `skills/assurance-profile/assets/tiers.tsv`: one row.
- `skills/spec-stewardship/SKILL.md`; `skills/living-specification/SKILL.md`.
- `tests/`: `test_check_test_integrity.py`, `test_check_records.py`, `test_flip_records.py`,
  `test_check_fit.py`, `test_project_setup_templates.py`, `test_source_changes_text.py`;
  `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `source-changes`: the source watched, accepted decisions kept, the archive step, the claimed
  planned row, the fit check and the widened stewardship.

### Modified Capabilities

## Impact

Standard and Critical projects: the guard fails unnamed edits to `architecture/` and `model/`;
`check-records` gains one rule; Critical blocks on `check-fit`. Error matrix and invariants:
`design.md`.
