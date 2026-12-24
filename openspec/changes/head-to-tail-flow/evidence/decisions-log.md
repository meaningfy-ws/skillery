# Decisions log: head-to-tail-flow

## Shaping and planning

2026-12-24 · plan · derived the PLAN before the predecessors are archived, against rule P-0017 · the owner asked to plan this EPIC now; stage 1 reads neither predecessor
2026-12-24 · design, tasks · plan attack, 10 findings, all addressed (skills loaded by the second walk, record check scope, the person's yeses, a truncated baseline, run noise, no GitHub at archive, lost items, counting over sessions, a player that knows the breaks) · plan-attacker read at LARGE
2026-12-24 · DEC-9 · baseline moves from "the released catalogue that holds both predecessor EPICs" to one pinned `develop` commit · decided on the lead's recommendation from the owner's words of 2026-12-24 in the Home chat: "okay i accept the prototype first , low code and not yet for a new release, lets wait for head to tail epic first, then release"
2026-12-24 · closing round · answered: RISK-5 accepted with the strict rule (one run per walk, not above the baseline), RISK-6 accepted (low-code fixes proven by scenario only), RISK-7 accepted (an agent plays the person), RISK-8 accepted and reported as not exercised · the owner, "Accept all four"

## Delivery decisions

2026-12-24 · D-10 (task 2.1, lead) · the pin is `8c5c9bd629f3712e5c96875e148092db0e8dae54`: on `origin/develop`, lists both predecessors' archive folders, and no commit of this EPIC in it touches `skills/`, `agents/` or `mods/` · undo: pin another commit and rebuild `plugins/` before the baseline
2026-12-24 · D-11 (task 2.1, lead) · D-1's command also gets `--settings '{"claudeMdExcludes":["/home/lps/.claude/CLAUDE.md","/home/lps/.claude/RTK.md","/home/lps/.claude/rules/**"]}'`, in both walks · a trial turn under `~/walks` loaded the owner's global `CLAUDE.md`, which says when to ask; with the setting a load hook recorded only the repository's own `CLAUDE.md`, on a new and on a resumed turn · undo: drop the setting before the baseline
2026-12-24 · D-12 (task 2.1, lead) · D-1's environment also gets `UV_TOOL_BIN_DIR=uv-tools/bin`, and `PATH` starts with the walk's `npm/bin` and `uv-tools/bin`, in both walks · without them the walk's installs reach the machine, as in the low-code runs' limits · undo: drop both before the baseline
2026-12-24 · D-13 (task 2.1, lead) · the operator sends D-8's two nudges itself; its brief carries them, `cases.md` stays unchanged · the operator is the only one that writes to the walk · undo: none needed
2026-12-24 · D-14 (task 2.1, owner, relayed by the bot lead's message of 23:05 CET) · D-1's *Machine* row is overridden: the baseline runs at once, with other agent sessions and containers active · "go on, just execute all the epics as soon as possible, head to tail asap, uninterrupted, just do it" · what ran beside the walk is sampled each minute and named in `measure.md`, next to every timing it can disturb · undo: run the baseline again on a quiet machine
