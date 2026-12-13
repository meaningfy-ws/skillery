# Acceptance, stage 2 (task 2.11)

## Proof 3: the steward nudge (done, 2026-12-13)

A throwaway vault in the session scratchpad holds `08 How to/Rules/.steward-last`. The three
`LANGFUSE_*` variables are set to a dummy value. Command:
`MEANINGFY_VAULT=<vault> python skills/rulebook/scripts/rules.py load --activity coding`.

| Case | Last lines printed | Verdict |
|---|---|---|
| Stamp `2026-12-05` (8 days old) | `NUDGE rule-steward: last report 8 days ago; ask the owner to type /meaningfy-core:rule-steward`, then `-- end --` | pass |
| After `rules.py reported` (stamp today) | no NUDGE line, `-- end --` | pass |
| `LANGFUSE_SECRET_KEY` unset | no NUDGE line, `-- end --` | pass |

## Proof 2, after: the listing with the branch's bundles (pending: the developer)

To be run in one session started with this branch's bundles installed, with the same other plugins
as in `listing.md`, then `python3 skills/session-retrospective/scripts/agent_audit.py listing
--bundles bundles.yaml`. Accept: every `entry` skill of the installed bundles shows its
description on a 1,000,000-token model.

## `skill-listing.feature` by hand (pending: the developer)

## Report mode, one run in a test vault (pending: the developer; deferred from 2.7)
