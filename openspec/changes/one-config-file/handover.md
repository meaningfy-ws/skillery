# Hand-over: one-config-file, documentation written

## Done
The EPIC is accepted (`evidence/acceptance.md`) and its docs stage is done in #1196: `evidence/docs-owed.md`, `evidence/cold-read.md`.
Merged PRs of this EPIC: #1190 (the plan), #1192 (stage 1), #1193 (stage 2, the last build stage), #1195 (three fixes from #1191, after the demo), #1194 (the acceptance report), #1196 (the docs stage).
Findings that are not Critical are in issue #1191.
The gates need `TMPDIR` on the disk of `/` where `/tmp` is a mount of its own (as on lps-desktop): else `test_exit_2_with_one_stderr_line_when_git_cannot_be_read` fails.

## Decided since the PLAN
DD-1 to DD-28 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
The archive: the review-cost record, then archive the change per `spec-stewardship`, in the archive PR `docs: archive one-config-file`. Once it is merged after the local gates, the same session runs the close-out (`closeout.py one-config-file`).

## Prompt
On `feature/one-config-file`: Start on opus (guardrails §5). Act as the team lead. Close openspec/changes/one-config-file from handover.md: the archive, then the close-out.
