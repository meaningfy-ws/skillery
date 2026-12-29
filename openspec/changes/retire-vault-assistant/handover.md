# Hand-over: retire-vault-assistant, waiting for the owner's answer

## Done
The three build stages, the acceptance report (`evidence/acceptance-report.md`) and the fix of the defect that our own check found (D-24), in the close PR #1176, which is open and not merged.
Merged PRs of this EPIC: #1171 (the plan), #1172 (stage 1), #1173 (stage 2), #1174 (stage 3).

## Decided since the PLAN
D-8 to D-28 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
The owner's answer to the close PR: `accept retire-vault-assistant` or `reject retire-vault-assistant: <what is wrong>`. No standing acceptance is logged; nobody merges the close PR before the answer. The lead recommends an accept.
After `accept`: `evidence/acceptance.md`, the merge after the local gates, the docs decision (`evidence/docs-owed.md`), the archive, the close-out. After `reject`: log it, then one fix stage.

## Prompt
On feature/retire-vault-assistant: Start on opus. Act as the team lead. The owner answered the close PR of openspec/changes/retire-vault-assistant: <paste the answer>. Go on from handover.md, Next. Remove no vault skill: that is remove-vault-assistant, which waits for vaultsmith 0.2.0.
