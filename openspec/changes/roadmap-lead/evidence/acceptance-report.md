# Acceptance demo record: roadmap-lead

The six `@manual` scenarios of `tests/features/roadmap-lead.feature` run in a real Orca, after the
owner has installed `docs/environment/orca-bot.md` from the release that carries the lead. The lead
never accepts (DEC-3): each row is filled by whoever ran the scenario, with the date and versions.

**State at the end of stage 7 (2026-12-17):** not run. The install needs the released plugins and the
owner's Orca settings, which no session can set. The close step writes the full report (D-8) around
this table.

| Scenario | Result | Date | Versions (Orca, skillery) |
|---|---|---|---|
| A ready plan pull request merges and stage 1 starts | not run | | |
| A red plan pull request goes back to draft | not run | | |
| A stall resumes at the tick | not run | | |
| A deferred EPIC never starts | not run | | |
| A stop leaves a draft pull request and an answer resumes it | not run | | |
| The session start shows the census line | not run | | |
