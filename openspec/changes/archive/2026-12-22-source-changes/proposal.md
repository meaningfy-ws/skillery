# EPIC: What is true changes only through a change

**Status:** planned, 2026-12-22; scores in `evidence/clarity-gate.md`. Delivery waits for the precondition.

**Parents:** seeds `inputs/seeds/handover-living-specification.md` (statements 5 and 6, "How the source changes", LS 2, LS 3, LS 6, LS 9, checks 12, 13, 15, the three phases) and `inputs/seeds/handover-modelling-architecture.md` (MA 3 context, the rules between kinds); `inputs/seeds/session-brief.md`; `architecture-records` DEC-1, DEC-2, DEC-10, DEC-13 to DEC-15; failure cases `inputs/qa.md` F-1, F-4, F-7. Both seeds are pointers: the owner keeps the full texts, so each rule used is restated here; LS n, MA n and "check n" are their labels.
**Starts after:** `architecture-records` archived (done, 2026-12-22), `use-case-requirements` archived (done, 2026-12-22), `integrity-guard` archived (done, 2026-12-20), `conformance-and-drift` archived (done, 2026-12-22). Files shared with open changes that may run beside this one: `Makefile.tmpl`, `scaffold.sh`, `check_test_integrity.py` and its test (`mutation-on-changed-code`); `check_records.py`, `living-specification/SKILL.md` and the fixture project (`product-discovery`); `spec-stewardship/SKILL.md` (`roadmap-dates`, `product-discovery`); of the planned `architecture-coverage`, `check_records.py`, the fixture project and `living-specification/SKILL.md`, and of the planned `artefact-governance` these three, `Makefile.tmpl`, `scaffold.sh`, `tiers.tsv`, the two workflow files and `phase.test.ts`: the second to land rebases. `generated-views` starts after this EPIC.
**Precondition:** a project the owner names has had its records read back by a person; the owner records its name in `evidence/decisions-log.md` before delivery starts.

## Why

In a project that uses the toolkit, anyone can edit the architecture records and the model on any
branch, and nothing notices: the integrity guard does not watch `architecture/` or `model/` (F-4,
still so on 2026-12-22). `make check-records` proves that a row is well formed, not that a change
decided it. The scaffold puts the model in `model/`, though the handover's rule is one source folder,
`architecture/`, the model included. A present record can be rewritten in place, and a record read back can change
after the reading. A planned row names a change, yet nothing checks that the change exists (F-7) or ever turns the row
present. A development change can add a component or a required slot that the fit test sent to an
architecture or modelling shape. So the source drifts from what was decided.

## Appetite

`VERY LARGE`: several related capabilities (four guard rules, an archive step, one records rule, one
new check), a boundary move (`spec-stewardship` widens from the spec files to the whole source) and a
migration of the model's home (DEC-9). No new skill or agent.

## Kind

general: a change to the method and its project templates, none of the three defined kinds.

## Solution outline

- **What will be sits beside what is:** a planned row beside the present row of its id (DEC-1).
- **Nobody edits the source outside a change:** the guard (DEC-2 to DEC-4, DEC-14).
- **The archive makes it present:** one deterministic step (DEC-5); a planned row naming no open
  change fails `check-records` (DEC-8).
- **Each change keeps to its kind:** `check-fit` names the shape a development change needs (DEC-6).
- **One source folder:** the model moves into `architecture/model/` (DEC-9).

## Success measure

- Measured: of seven invalid fixture states (a record edit no decision line names; a present row's
  meaning edited under an ordinary decision line; a meaning cell changed with no newer `read_on`;
  the readers list changed under an ordinary line; a planned row naming no open change; a
  development change adding a component row, or editing the model with no ride-along), how many the
  three checks (`check-integrity`, `check-records`, `check-fit`) reject with one line naming the file; and whether the archive step writes exactly
  the change's rows and a second run changes nothing.
- Inputs: copies of the one fixture project of `architecture-records`
  (`tests/fixtures/sample-project/`); each copy adds what its case needs, an ADR page or a model.
- Baseline: 0 of 7 rejected (2026-12-22, the merged scripts); no archive step exists.
- Target: 7 of 7, each passing once its lift, declaration or newer `read_on` is added; the step
  exact and idempotent.
- Not reached by: matching fixture ids or paths in a script, an exemption list, or running a command
  read from a table cell.

## Demo

On a fixture copy, branch `feature/add-cache` (development), the owner adds a component row; `make
check-fit` names the architecture shape it needs. With a planned DR-3 beside the present one and the
change archived, `make records-flip CHANGE=add-cache` prints one line for DR-3; a second run, none.

## Key decisions

Round 2 (owner, 2026-12-20, `evidence/decisions-log.md`) set DEC-1, DEC-3, DEC-4, DEC-6 and DEC-14;
the rest are main session defaults, shown to the owner (`inputs/qa.md`); added detail is a planner choice (`evidence/decisions-log.md`). DEC-2 and
DEC-9 follow the owner's ruling of 2026-12-21.

- **DEC-1** A present row is never edited by a change. A change that alters a present record adds a
  row with the same id and status planned beside it, naming the change in `realised_by`, with its
  own `read_by` and `read_on`; a new record is a planned row with no present row; a row stays draft
  until read back. The uniqueness rule is `architecture-records` DEC-14, built in
  `check_records.py` (at most one present and one not-present row per id). Because: the table shows what is and what will be, with no delta format,
  parser or merge script. Not: the handover's delta per record merged at archive, nor an edit in place.
- **DEC-2** The guard watches `architecture/`, the model and use cases included, and every file that the
  `file` cell of a present row names, wherever it lives (owner, 2026-12-22; `https://` names none): any
  such file added, changed or deleted is a finding, lifted by a decision line of the branch's own naming
  it; `realised_by` lifts nothing. Because: the least new mechanism.
- **DEC-3** A present record is never rewritten: a finding that only a decision line holding the
  path, the id and `wording only` lifts. Taking `present` from it is a rewrite too; deleting its row
  is not, an ADR's excepted. An ADR is replaced by a new ADR whose `supersedes`
  names it; "replaced" is read from the successor (F-6).
- **DEC-4** The guard also reads the decision lines of changes archived on the branch, so a
  change that realises planned rows, or has a spec delta, names each table, use case file and use
  case copy its archive touches in a decision line of its `design.md` (F-1, A-3).
- **DEC-5** An archive step, `make records-flip`, run after `openspec archive` and, where use cases
  are kept, in place of one hand edit (A-2), replaces each present row by the change's planned row of
  its id, or makes a lone planned row present. It deletes no row of a removed record. It runs no
  command from a cell, since the full gates ran each Confirmation.
- **DEC-6** `make check-fit` fails a development change that edits the source, naming the shape it
  needs, unless a declared ride-along covers it; the PLAN sets the rules. Because: "breaking" has no
  script (MA 3), so the declaration is what the check can read.
- **DEC-7** The fit check's tier row is `off advisory enforced`: the handover blocks on it at Critical only.
- **DEC-8** `check_records.py` fails a planned row whose `realised_by` names no open change folder.
  So: a cut change and a forgotten archive step both show. The changes folder is a new, optional
  argument: without it the script behaves as `architecture-records` built it.
- **DEC-9** The model lives in `architecture/model/`: the scaffold and every text, glob and test
  naming the project's `model/` move to it. Because: the handover's one source folder
  (Why); a root `model/` was a stepping stone. Existing repositories: a new Makefile
  variable `MODEL_DIR` (default `architecture/model`), read by the `generate-models` recipe, lets one keep `model/` until it moves. `make check-setup` reports the
  drift, whatever `MODEL_DIR` says. Not: a migration script; keeping `model/`.
- **DEC-10** `living-specification` states the rule of change, naming no merge of deltas other than
  the spec deltas (its living spec, "The table of homes states what is true today", forbids one);
  `spec-stewardship` cares for the whole source and runs the archive step, citing it. Other skills
  change only the path `model/`.
- **DEC-11** The recorded failure is F-1, F-4 and F-7 (`inputs/qa.md`), and the baseline above.
- **DEC-12** Proof is pytest on fixture git repositories; no paid run; no scenario sign-off
  (retired by `integrity-guard`); no `tests/features/` scenario: no agent changes.
- **DEC-13** The spec deltas are written inline by the planner at VERY LARGE, not by a subagent.
  Because: one new capability, two requirements of `test-integrity-guard`, one of
  `use-case-requirements`, and the planner holds the design.
- **DEC-14** The read-back is checked: a change to the meaning cells of a row once read, with no newer `read_on`,
  and a change to the readers list, `architecture/readers.txt`, are guard findings.
  `architecture-records` owns the list and the check that `read_by` is on it
  (`architecture-records` DEC-15, built).

## Relied on from `use-case-requirements` (delivered, archived 2026-12-22)

Read again on 2026-12-22 against `openspec/specs/use-case-requirements/spec.md`, the archive passage of
`spec-stewardship` and the fixture project: all six hold as delivered.

- **A-1** A use case lives in `architecture/use-cases/<white-name-kebab>/spec.md`. Used by: DEC-2,
  DEC-4, DEC-6.
- **A-2** The archive order: (1) `make check-specs` passes, all is committed, `openspec archive`;
  (2) `make specs-absorb CHANGE=<id>`, which refuses a change that is not archived; (3) read each
  `removed` line; (4) write a new file's title and Purpose; (5) in `use-cases.csv`, by hand, make the
  change's planned rows present and delete a removed use case's row; (6) `make specs-project`. Used
  by: DEC-5: `records-flip` replaces the first half of (5) only; the deletion stays by hand.
- **A-3** The copies under `openspec/specs/` are committed and it leaves the guard alone, so one use
  case edit is two findings: the use case file and its copy, which the guard already reports. Used
  by: DEC-4.
- **A-4** A spec is a use case only when a `use-cases.csv` row's `file` names it, planned or present,
  so a change that adds a use case adds its planned row before the archive; one that only modifies
  a use case adds none. Used by: DEC-5, DEC-6 (a development change may edit both).
- **A-5** `spec-stewardship` holds that archive order and names as truth the use cases, and
  `openspec/specs/` for a spec no `use-cases.csv` row names;
  `living-specification`'s table of homes names their home, its living spec's ban on a
  source-folder path lifted. Used by: DEC-10, which widens that text.
- **A-6** The fixture project holds `architecture/use-cases/process-request/spec.md`, the folder
  `openspec/changes/add-rate-limit/` with a spec delta, and a planned row `UC-B1.2`; the tier row
  `specs` follows `records`. Used by: the success measure's inputs, DEC-7, DEC-8.

## Rabbit-holes

- Recording why a present record was removed: the commit and the change hold it.
- An exception for files generated beside the model, `architecture/model/generated/`: they are
  watched like any file there (DEC-2; assumed, for the owner); only `check-fit` passes them.

The anti-patterns, error matrix, invariants and test decisions are in `design.md`; the cases in `specs/`.

## No-gos

- Deltas and a merge script for records (DEC-1); a script moving an existing repository's model
  (DEC-9); where an external model consumed at a pinned version sits (open for the owner).
- Anything rendered or generated, including a "replaced by" column (`generated-views`).
- Model versions and breaking-change detection (MA 3, deferred until a model has a second consumer).
- The check that a change builds on a draft (check 15, deferred with tracing, MA 7): it needs
  Records touched parsed, not one rule over the status column.
- Critical-tier records (MA 6); Vale rules; Skillery's own `openspec/specs/`.
- Any change to which spec files the guard reports (`open_change_spec`, PR #767) or to its seven
  kinds of weakening; the archived `integrity-guard` change is not edited, its living spec is
  (Modified Capabilities).

---

## What Changes

- `skills/project-setup/assets/templates/quality/`: `check_test_integrity.py`, `check_records.py`,
  new `flip_records.py` and `check_fit.py`; in `skills/project-setup/`,
  `assets/templates/root/Makefile.tmpl` and `scripts/scaffold.sh`.
- `skills/assurance-profile/assets/tiers.tsv`: one row. `quality/setup-manifest.json`: regenerated
  by `make bundles`.
- `skills/spec-stewardship/SKILL.md`; `skills/living-specification/SKILL.md`; the `model/` path in
  `conceptual-modelling`, `linkml-engineering`, `project-setup` and `architecture`, two of them also
  in their workflow file's `model/**` glob (DEC-9).
- The same path in `docs/environment/navigator.md`, `use-cases/UC-W20-conceptual-modeller.md` and
  two navigator tests.
- When `artefact-governance` lands first: its registry `artefacts.csv` and generated overview (D-7, D-10).
- `tests/`: the files each task of `tasks.md` names; `CHANGELOG.md`.

## Capabilities

### New Capabilities
- `source-changes`: the source watched, present records kept, the read-back checked, the archive
  step, the claimed planned row, the fit check, the widened stewardship and the model's home.

### Modified Capabilities
- `test-integrity-guard`: a decision line also lifts from a change archived on the branch (DEC-4),
  and the guard's output covers the source findings besides the seven kinds.
- `use-case-requirements`: planned rows are made present
  by `make records-flip`, no longer by hand (DEC-5).

## Impact

Standard and Critical code projects: four new guard findings; `check-records` gains one rule;
Critical blocks on `check-fit`; new scaffolds put the model in `architecture/model/`. Until an
existing repository moves its model, that model is not watched. A doc-only project gets the
archive step, but no guard and no `check-records`, so its records stay unwatched.
