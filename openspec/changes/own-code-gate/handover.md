# Hand-over: own-code-gate, at the close

## Done
The acceptance report, `evidence/acceptance-report.md`, in the close PR `docs: own-code-gate acceptance report` (open, not merged).
Merged PRs of this EPIC: #1062 (the plan), #1075 (stage 1), #1078 (the decision on the guard's lift), #1079 (stage 2), #1082 (stage 3).
The report judges one criterion as failed: the advisory CI step has never run, because the `validate` workflow is disabled in the repository's settings (issue #1076).

## Decided since the PLAN
D-3 to D-10 (evidence/decisions-log.md, Delivery decisions). Findings under the floor: issue #1076.

## Open
The owner's answer on the close PR: `accept own-code-gate` or `reject own-code-gate: <what is wrong>`.

## Next
Wait for the owner's answer. On `accept own-code-gate`: record what was shown, the verdict and the date in `evidence/acceptance.md` on the close PR, merge it after the local gates, then the docs decision (`evidence/docs-owed.md`), the archive and the close-out. On `reject`: log it in the decisions log and plan a fix stage.

## Prompt
On feature/own-code-gate: Act as the team lead. The owner answered the close PR of openspec/changes/own-code-gate; carry out that answer from handover.md.
