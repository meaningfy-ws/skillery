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
