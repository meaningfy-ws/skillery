# Hand-over: own-code-shipped-scripts, after the acceptance report

## Done
The acceptance report, `evidence/acceptance-report.md`, in the close PR `docs: own-code-shipped-scripts acceptance report` (open, into `develop`, not merged). All thirteen build stages are merged: #1118, #1121, #1124, #1125, #1129, #1130, #1131, #1132, #1133, #1136, #1137, #1138, #1139. The figures were measured again on 10c1ed37: 21 of 70 files on the Ruff list, 34 findings hidden, no `PLR2004`, 7 contract suites inherited by 18 test classes, 7,747 tests passed and none failed. The demo's four steps pass. One criterion of section 6 reads fail by its letter: 2 of the 34 hidden findings (`SIM115` in `phase_times.py`, D-14) are of none of the three kinds the success measure allows. Gate: `make lint` and `make validate-spine`, run once.

## Decided since the PLAN
D-54 to D-58 (evidence/decisions-log.md, Delivery decisions). None in the close.

## Open
The owner's answer on the close PR: `accept own-code-shipped-scripts` or `reject own-code-shipped-scripts: <what is wrong>`. No standing acceptance is logged for this EPIC, and one criterion reads fail, so the lead does not accept in the owner's place.

## Next
The owner's accept. Then the lead adds `evidence/acceptance.md` to the close PR and merges it after the local gates; then the docs stage (`evidence/docs-owed.md`; the report's section 4, item 7, proposes one CHANGELOG line for the scripts of stages 8 to 13), the archive and the close-out (epic-delivery, stage loop, The close). On a reject: log it in `evidence/decisions-log.md` and plan a fix stage; nothing is archived.

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Continue the close of openspec/changes/own-code-shipped-scripts from handover.md: read the owner's answer on the close PR, then the accept path (acceptance record, merge, docs, archive, close-out) or the reject path.
