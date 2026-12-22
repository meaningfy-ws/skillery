# Q&A record: source changes

**Secondary input, never groomed.** Round 1 sent 2026-12-20 through the main session (the planner
runs as a subagent and cannot ask). Answers are recorded as **main session default, shown to the
owner**, never as the owner's answer.

## What was read

- Seeds: `seeds/handover-living-specification.md` and `seeds/handover-modelling-architecture.md`
  (pointers; the sections used are listed in each); `seeds/session-brief.md`.
- Parents, read-only in their worktrees: `living-specification` (`proposal.md`, spec delta
  `living-specification`); `architecture-records` (`proposal.md`, `design.md`, spec delta);
  `use-case-requirements` (`proposal.md`, `design.md`, `evidence/spike.md`).
- On `develop`: `openspec/changes/integrity-guard/` (`proposal.md`, `design.md` D-2 to D-7, error
  matrix, `tasks.md` head); `skills/project-setup/assets/templates/quality/check_test_integrity.py`
  (whole); `skills/spec-stewardship/SKILL.md` (whole); `skills/epic-delivery/SKILL.md` (Quick
  Start, Sessions); `skills/epic-planning/references/plan-shapes.md` (kinds table);
  `skills/assurance-profile/assets/tiers.tsv` (header, guard row); `scaffold.sh` (model block);
  the `meaningfy` proposal template (`## Kind`); the archived `2026-12-20-shape-kinds` seed pointer.

## Facts found while reading (verified 2026-12-20)

- F-1. The guard lifts a finding only by a line holding a decision id (`DEC-n`, `D-n`, `ADR-n`) and
  the path, read from commit messages since the merge base and from `design.md` and
  `evidence/decisions-log.md` of open changes; it skips every folder under
  `openspec/changes/archive/` (`read()`, lines 253 to 257).
- F-2. So at the close, once `openspec archive` has moved the change, its own decision lines no
  longer lift anything. `integrity-guard`'s error matrix says the archive needs no lift because it
  "follows the last full gates". The archive lands by its own PR (`stage-loop.md`, *Close-out*:
  "once the archive PR has merged"), and `merge-ready.sh local-gates` asks for a full-gates verdict
  sha; whether the lead runs the full gates on the archive commit is not stated anywhere.
- F-3. Spike: the guard's K4 glob `openspec/changes/*/specs/*` matches
  `openspec/changes/archive/<date>-<id>/specs/...`, because `fnmatch`'s `*` crosses `/`. Every
  archive is therefore a K4 finding today. This is `integrity-guard`'s matter, reported to the main
  session, not fixed here.
- F-4. The guard watches nothing under `architecture/` except, after `use-case-requirements`, the
  use case folder through the link. Records, ADR prose and `model/` are unwatched.
- F-5. Spike: a stdlib `csv` read and write keeps rows byte-identical for LF, CRLF and a BOM when the
  line ending is detected, but drops quotes a spreadsheet added where none were needed
  (`"Quoted"` becomes `Quoted`). A flip that rewrites whole tables would show unrelated rows as
  changed.
- F-6. In `architecture-records`, an ADR's status, reader and date live only in its `decisions.csv`
  row (D-3), whose status is draft, planned or present; supersession is the successor's
  `supersedes` cell. "Accepted" therefore reads "present", and "superseded" is derived from another
  row; the old ADR needs no edit at all.
- F-7. A planned row's `realised_by` names a change; the schema checks only its kebab-case form, not
  that the change exists.
- F-8. `scaffold.sh` creates no `openspec/roadmap.yaml` in projects; open changes are the folders
  under `openspec/changes/` outside `archive/`.
- F-9. `model/` is named in 20 places across skills, templates and the scaffold
  (`conceptual-modelling`, `linkml-engineering`, `cosmic-python`, `project-setup`).
- F-10. The proposal's `## Kind` holds the kind as its first word (template comment), so a script
  can read it.

## Round 1 (sent and answered 2026-12-20)

## Q: Q-1 How do records and the model change: git as the merge, or a delta per record merged by a script?
- Asked because: the handover designs deltas and a merge script; the brief's hypothesis is git.
  Compared: git needs no delta format, parser or merge script and shows two changes on one row as a
  conflict; deltas keep the present text during the build and die with a cut change.
- Answer: A, git is the merge. The two costs (a cut change leaves planned rows; an edit in flight
  shows the planned text while the present text is only in history) go into the proposal in plain
  words; the departure from the handover is listed for the owner at the close. Main session default,
  shown to the owner.
- → DEC-1

## Q: Q-2 What does the guard watch, and how does a change declare its edits?
- Asked because: F-4; the least new mechanism.
- Answer: A. The guard watches `architecture/` and `model/`; a decision line naming the file lifts;
  `realised_by` lifts nothing. Main session default, shown to the owner.
- → DEC-2

## Q: Q-3 How is decision integrity (check 12) enforced?
- Asked because: F-6; a file rule alone leaves "never rewritten" to review.
- Answer: A. A finding "accepted decision rewritten" on a present ADR's prose file or its
  `decisions.csv` row, lifted only by a decision line holding `wording only`. Main session default,
  shown to the owner.
- → DEC-3

## Q: Q-4 How does the archive commit pass the guard?
- Asked because: F-1, F-2.
- Answer: A. The guard also reads the decision lines of changes archived since the merge base.
  Main session default, shown to the owner.
- → DEC-4

## Q: Q-5 What does "its Confirmation passes" mean at the flip?
- Asked because: running commands from table cells.
- Answer: A. The flip runs after the full gates and runs no command from a cell. Main session
  default, shown to the owner.
- → DEC-5

## Q: Q-6 What form does the fit check take?
- Asked because: LS 6's script half; the guard's tier differs from the handover's level for fit.
- Answer: A. `check_fit.py` with its own target and tier row. Main session default, shown to the
  owner.
- → DEC-6

## Q: Q-7 At which levels does the fit check run?
- Asked because: the handover runs check 13 blocking only at Critical.
- Answer: A. `off advisory enforced`. Main session default, shown to the owner.
- → DEC-7

## Q: Q-8 Is "a planned statement no open change claims" checked?
- Asked because: F-7, F-8; the brief allows it only if cheap.
- Answer: A. One rule in `check_records.py`: a planned row whose `realised_by` names no open change
  fails. Main session default, shown to the owner.
- → DEC-8

## Q: Q-9 Does the model move into the source folder?
- Asked because: the handover lists it for the owner; F-9.
- Answer: A. The model stays in `model/`; listed for the owner at the close. Main session default,
  shown to the owner.
- → DEC-9

## Q: Q-10 Confirmation of the understanding, proofs, invariants and risks
- Asked because: the test-scenario interview, the invariant question and the risk question.
- Answer: confirmed as written, with one condition: MEDIUM if the three shaped files and the task
  count fit it honestly, LARGE only if not. Proofs, three invariants and four risks confirmed. Fact 2
  is `integrity-guard`'s and is planned as fixed there, kept as a risk. Main session default, shown
  to the owner.
- → DEC-10 to DEC-13; RISK-1 to RISK-4; INV-1 to INV-3

## Owner answer, 2026-12-22

## Q: Q-11 Do the three invariants stand?
- Asked because: Q-10 confirmed them by a main session default; the gate needs the owner's word.
- Asked by the lead: "INV-1: the archive step (records-flip) changes only the rows of its own change.
  INV-2: flipping twice equals flipping once. INV-3: no planned row names an archived or missing
  change. Do you confirm them?"
- Answer, the owner's own (Eugeniu Costetchi, 2026-12-22): "Confirm all three: INV-1, INV-2 and
  INV-3 stand as written, each with its named tests. The planner still has to close the other nine
  gaps and the attack findings before the gate can pass."
- → INV-1 to INV-3

## Amendment round, 2026-12-22

The owner's decision, recorded in `inputs/qa.md` of `artefact-governance` (O-3) and relayed by the lead:
conflicts with the planned `architecture-coverage` and `artefact-governance` are fixed "by small
amendments to `source-changes`, `product-discovery` and `generated-views`, each re-gated".

Owner decisions that bind the wording, relayed by the lead:
- The guard also watches every file that a present row's `file` cell names; a cell starting with
  `https://` names no file. → DEC-2, D-1, D-2
- The page's read-back record is `openspec/architecture-read-back.txt`, outside `architecture/`. → no
  exception here
- A table another change adds is covered by "every table", never by a count, and `check-fit` lets no
  edit of `risks.csv` through. → D-2, D-4, D-6

What was done with each amendment, and what is assumed: `evidence/decisions-log.md`, last entries.

## Scenario sign-off

Skipped: the developer is not asked to sign off scenarios (R-0033).
