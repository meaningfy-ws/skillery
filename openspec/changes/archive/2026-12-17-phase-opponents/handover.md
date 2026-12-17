# Hand-over: phase-opponents, after stage 2 (last stage)

## Done
Stage 2 (tasks 2.1 to 2.7): `opponent` set in the release, documentation, devops, architecting and
modelling workflows (D-1); the D-2 `fails` clauses for release `bump` and documentation `write`; the
D-3 line in the four skills that place a read; `FILLED` holds the five names; the D-10 paragraph in
`docs/development/workflows.md` and one Unreleased `CHANGELOG.md` line; the acceptance run in
`evidence/acceptance.md` (four fresh `adversarial-reader` runs, all four quotations found, nothing on
the sound ADR). Full gates (`make validate`, `make validate-spine`) green on a844a592; no review
(small stage); merge: `merge-on: local-gates`, `ci-lanes: partial`.

## Decided since the PLAN
The architecture skill sat 342 bytes over its prose budget with the D-3 line; the lead trimmed
existing prose in `skills/architecture/SKILL.md` (two Common-mistakes rows folded into step 3, small
wording cuts) instead of listing the skill as over budget. Undo: restore those rows. RISK-1 did not
fire: tasks 2.4 and 2.5 were kept.

## Open
None.

## Next
Close the EPIC: accept, docs, archive (the coordinator automation prepares the owner's acceptance
report). Owner seeds from the acceptance run: check each docs-owed "updated with" claim by quoting
the page; state each file's provenance in a generation read.

## Prompt
Close openspec/changes/phase-opponents: accept, docs-archive, archive.
