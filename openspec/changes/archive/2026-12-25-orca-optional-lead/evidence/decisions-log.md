# Decisions log

## Shaping and planning

2026-12-25 · closing round · answered · the owner: "Accept all". RISK-1 accepted with stage 1 as the proof and a re-shape on a fail; RISK-2 and RISK-3 accepted, the starting allow-list as the documented starting point; the names `--form`, `--harness-cmd`, `--scripts-dir` and `--save-as` accepted; the blocked-EPIC message goes to the open pull request, else to one issue; macOS in scope and untried, acceptance on Linux only; the owner runs the two manual scenarios on a scratch repository once after stage 3
2026-12-25 · D-2 · the cron form prints a start script that carries its cron line · the whole precheck, prompt and `PATH` can pass cron's limit of 998 characters, and a file can be run by hand
2026-12-25 · RISK-1 · Claude Code documents a wait for background subagents, capped at 10 minutes by default and adjustable · stage 1 still proves it once, with the cap raised to two hours
2026-12-25 · attack · inline; fixed: a daily repeat of the same blocked message (D-6), a full path in a public comment (D-6), `gh` or `git push` not signed in under cron (error matrix, task 3.1), `--allowedTools` swallowing the prompt (D-5 uses a settings file), `exec` refusing a leading `NAME=value` (anti-patterns)
2026-12-25 · impact · GitNexus does not index `lead-automation.py`, so its risk is unknown · a text search finds only its test

## Delivery decisions

2026-12-25 · D-7 · the headless run passed 4 of 4, but `sha=$(git rev-parse HEAD) && git merge` was refused under `Bash(git *)`, with no rule named · task 3.1 states this on the page and tells the reader to add a rule for the merge command or to run the stage loop's merge by hand; the allow-list is not widened in this EPIC (recommendation, owner not asked: no scope change)
2026-12-25 · D-8 · stage 3 review: 0 Critical; cold read of `lead-without-orca.adoc`: fail · accepted, fixed in one docs pass: the three blocking gaps (how to notice and merge a waiting stage; the Claude Code sign-in and the keyring under cron; the whole message for `answer`, `accept` and `reject`, which is also W1), D-7 with its consequence under *What is proven*, W2 (a stage pull request left open can mean a refused merge, and the `@manual` one-task scenario will likely stop at the stage 1 merge), W3 (prerequisites) and the one-line smaller gaps · rejected under the floor: W4, W5 (the spec Purpose is reworded at archive)
2026-12-25 · follow-up (W4) · the third start of a day does no work: the precheck logs the start, then the session's own `--peek` finds the cap of three reached and prints nothing · existing defect of `lead-precheck.py`, outside this diff
