# Decisions log: one-config-file

## Shaping and planning

2026-12-30 · question rounds · none sent; every question of `inputs/qa.md` is answered by the planner's recommendation · the coordinator's task: "Ask the owner nothing: decide by recommendation and log it" (rule P-0010)
2026-12-30 · DEC-1 · `skillery-conf.toml` in every repository, kept after the attack of `design.md` D-1 · the coordinator chose it and asked for the attack; a first argument against `pyproject.toml` (the guard reports every change of it) was wrong and was replaced: the guard compares only the tool tables there
2026-12-30 · DEC-2 · the default tier is the style's default, not a fixed Standard · the living spec says so, and a promotion then raises the tier with no second edit; the cost is one copied table, `scripts/quality/development-styles.tsv`
2026-12-30 · DEC-2 · `archetype` defaults to `product`; doc-only stays the Makefile's line · only the setup check reads it
2026-12-30 · DEC-3 · a setup as `engineered` writes no gate entry, and the move leaves out a lone such entry with no decision · it holds a date and no approval; without this every default repository would keep a file
2026-12-30 · DEC-5 · the old files are read through 5.x; the end is 6.0.0, a later change · an update must need no action
2026-12-30 · DEC-6 · the move is an explicit command, not a part of the scaffold re-run · a re-run with `--skip-existing` keeps older check scripts, which could not read the new file
2026-12-30 · DEC-7 · the safeguard is the two lines of `AGENTS.md`, required when the value is not the default · cheapest: the scaffold writes them already; consequence RISK-3
2026-12-30 · DEC-8 · `development-progress.toml` stays · the coordinator's recommendation, taken
2026-12-30 · appetite · MEDIUM, not SMALL as the task expected · six readers change, one of them the integrity guard, and one module is new; the stages are two, as asked
2026-12-30 · stages · 2 stages, 18 tasks after the attack (15 before) · the limit of three files per task makes the tasks many; seventeen of them are small
2026-12-30 · code index · 1283 commits behind; `impact` found two of six symbols and rated one CRITICAL through a name it shares with other files; the callers in `tasks.md` come from a text search · not re-indexed in a planning session
2026-12-30 · scenarios · the `.feature` files are not written in this pull request; each is step 1 of its task, from the scenarios of the spec deltas · the coordinator's limit: the pull request carries spine files only
2026-12-30 · scenario sign-off · skipped (rule R-0033)
2026-12-30 · subagents · the attack by `plan-attacker` and gate run 1 by `gate-runner`, both on Opus, at MEDIUM · the coordinator asked for them
2026-12-30 · attack · 24 counterexamples, 10 of them breaks; all folded into the PLAN, none left open · it found no strong reason against `skillery-conf.toml` and no way to lose an approval
2026-12-30 · attack, DEC-4 re-shaped · the guard does not import the reader; it keeps its own copy of the read rule, tested by the reader's table of cases · `stage-check` runs the base's guard from standard input and a test holds it to the standard library
2026-12-30 · attack, D-6 · the old profile path keeps its rule; only the new path is compared on both sides; the guard never stops on a doubled base · three counterexamples on line numbers, exit codes and a base with both generations
2026-12-30 · attack, DEC-6 re-shaped · `move` finishes an interrupted run; it is built in stage 1, `init` in stage 2 · a crash between write and delete left both generations and no way out; the reader's error named a command that stage 1 did not have
2026-12-30 · attack, D-5 · the manifest lists no settings file; the `AGENTS.md` "names none" rules apply only where the file exists; the unknown-key stop is for the new file only; four existing tests change their expected line, each named in its task · the downloaded manifest would have told unmoved repositories that the new file is missing
2026-12-30 · attack, D-7 · the scaffold stops when the settings lack a line the run needs; a fresh default scaffold calls no Python · a re-run would otherwise have changed a tier silently
2026-12-30 · attack, RISK-7 · the upgrade is two pull requests: scripts first, the move second · the base's older guard reports the deleted profile
2026-12-30 · attack, DEC-1 · the reason corrected: only `--minimal` repositories and those not scaffolded as Python lack `pyproject.toml` · a doc-only scaffold has one
2026-12-30 · gate · run 1 by `gate-runner`: 8.1/10, 10 gaps; all folded into the PLAN without a change of a `DEC-`; gap check inline: 10 of 10 closed · `evidence/clarity-gate.md`
2026-12-30 · gate, invariants · INV-1 to INV-3 are taken as stated by the task, whose words `inputs/qa.md` quotes; the owner has not confirmed the wording separately · the task forbade a question; the pull request names it for the owner
2026-12-30 · gate, D-6 · a deleted profile is compared by what the settings give, and the finding `profile deleted` goes · the move of a default repository deletes two files and writes none
2026-12-30 · closing round · none sent; RISK-1 to RISK-7 accepted or mitigated by the planner's recommendation; the merge policy is the repository's; no external library · the coordinator's task (rule P-0010)
2026-12-30 · size · `proposal.md`, `design.md` and `tasks.md` exceed the MEDIUM note of 22,528 bytes (rule P-0018), kept · 18 tasks with their files, kept behaviour and the changed tests named, and an error matrix of 16 states; cutting them would return the breaks the attack found

## Delivery decisions

Numbered `DD-n`, because `design.md` uses `D-n`. The coordinator set the conditions of stage 1: old
repositories keep working, no gate entry, approval or override is lost, and no lost or unreadable
settings file reads silently as defaults ("the three conditions" below).

- 2026-12-30 · DD-1 · stage 1 · one task per builder (rule P-0011, not the bundles of the stage loop), in parallel in this one worktree on separate files; builders on Opus or Sonnet, reviewer and verifier on Opus · undo: none needed
- 2026-12-30 · DD-2 · 1.2, D-8 · a move stopped between the two deletes leaves one old file beside the new one; the proof then compares only the parts that file holds. As designed, the re-run would have refused for ever · undo: remove that case from `differing`
- 2026-12-30 · DD-3 · 1.8, D-6 · the guard also compares a changed `development-style.toml` when no other settings file carries the comparison: with no tier written, its style alone sets the tier, and a change from Standard to Script passed unseen. Also taken: an added old profile is compared; a link, an unknown style or an unknown tier is exit 2; a deleted registry gives only its own finding · the spec delta asks for it · undo: remove the branch in `compared_settings`
- 2026-12-30 · DD-4 · fix pass, D-8 · found by the tester and the reviewer, taken as Critical because each could lose an approval or an override: `move` reads an old file again before it deletes it; refuses a new file that is a link; refuses any table or top-level key it would leave out · undo: none, a loss would return
- 2026-12-30 · DD-5 · fix pass, D-3 · a `style`, `tier` or `archetype` written inside a `[[gate]]` or `[[override]]` table, and absent at the top level, stops the reader: `tier = "critical"` at the end of the file read silently as Standard. Not the schema that RISK-5 refuses: only a misplaced setting is caught · undo: remove the check in `parse`
- 2026-12-30 · DD-6 · fix pass, scaffold · until task 2.2, a scaffold run on a repository that has `skillery-conf.toml` exits 2 and writes nothing; before, it wrote two old files with default values beside it · tasks 2.2 and 2.3 replace this stop · undo: they do it
- 2026-12-30 · DD-7 · fix pass, scaffold · `--force` keeps an existing `quality-profile.toml`; it deleted the overrides. The fault is older than this change, but breaks the second condition; task 2.3 would have fixed it one stage later · undo: the `render` line
- 2026-12-30 · DD-8 · fix pass, tests · three tests that this stage had weakened prove again what they proved (the larger exit code, the doc-only key, the guard on a file the real `move` wrote) · "existing tests keep their assertions" (`tasks.md`) · undo: none needed
- 2026-12-30 · DD-9 · 1.9 · a `development-style.toml` with no `style` line reads as `engineered` in the status script, where it was an error · D-2: absent means the default · undo: none
- 2026-12-30 · DD-10 · RISK-3 · it also holds for the style: a low-code or prototype-first repository whose own `AGENTS.md` names no style gets one new finding when it takes the new scripts · DEC-7 asks for the line; task 2.7 names it in the changelog and the upgrade steps · undo: none
- 2026-12-30 · DD-11 · stage 1, the floor · the findings that are not Critical are in the change's one follow-up issue, #1191; later stages add to it · Warnings were fixed only where they touch one of the three conditions, a weakened test, or lines the fix pass changed anyway · undo: none
- 2026-12-30 · DD-12 · stage 1, merge · merged on the local gates with `--admin`, CI advisory; the grant is rule P-0009 (`merge-on: local-gates; ci-lanes: partial`) and overrides "merge only on green CI" (#415) · undo: withdraw the rule
- 2026-12-30 · DD-13 · after the checker, scaffold, D-7 · where `AGENTS.md` names a style or a tier, no settings file records it and no flag gives it, the scaffold exits 2 and writes nothing. With `--force` it wrote defaults and rewrote `AGENTS.md`, the only sign that the file was lost. The fault is older than this change, but breaks the third condition, and D-7 as planned kept it · tasks 2.2 and 2.3 keep the stop for the new file. `test_deleted_profile_is_rewritten_with_warning` expected the silent default and now gives `--assurance standard` · undo: remove the stop
- 2026-12-30 · DD-14 · stage 2 · one task per builder, as DD-1: 2.1, 2.5, 2.6 and 2.7 in parallel, then 2.2 with 2.8 and 2.9, then 2.3, then 2.4 (they share files); the lead runs the generators. No separate tester: `move` was attacked in stage 1 and does not change; the re-run part of INV-1 is a builder's test. The verifier runs DD-13 on throwaway repositories for both generations, because nobody checked that fix after stage 1 · undo: brief a tester
- 2026-12-30 · DD-15 · 2.1, D-7, DEC-3 · `init` writes the `setup` entry also for `engineered` when a decision id is given (`--style engineered:DEC-1`); as planned it dropped the id without a message. The reason of DEC-3 is an entry with no approval, and `move` keeps this one already · undo: write the entry for a lighter style only
