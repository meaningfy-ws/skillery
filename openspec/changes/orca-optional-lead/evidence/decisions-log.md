# Decisions log

## Shaping and planning

2026-12-25 · closing round · answered · the owner: "Accept all". RISK-1 accepted with stage 1 as the proof and a re-shape on a fail; RISK-2 and RISK-3 accepted, the starting allow-list as the documented starting point; the names `--form`, `--harness-cmd`, `--scripts-dir` and `--save-as` accepted; the blocked-EPIC message goes to the open pull request, else to one issue; macOS in scope and untried, acceptance on Linux only; the owner runs the two manual scenarios on a scratch repository once after stage 3
2026-12-25 · D-2 · the cron form prints a start script that carries its cron line · the whole precheck, prompt and `PATH` can pass cron's limit of 998 characters, and a file can be run by hand
2026-12-25 · RISK-1 · Claude Code documents a wait for background subagents, capped at 10 minutes by default and adjustable · stage 1 still proves it once, with the cap raised to two hours
2026-12-25 · attack · inline; fixed: a daily repeat of the same blocked message (D-6), a full path in a public comment (D-6), `gh` or `git push` not signed in under cron (error matrix, task 3.1), `--allowedTools` swallowing the prompt (D-5 uses a settings file), `exec` refusing a leading `NAME=value` (anti-patterns)
2026-12-25 · impact · GitNexus does not index `lead-automation.py`, so its risk is unknown · a text search finds only its test

## Delivery decisions

None yet.
