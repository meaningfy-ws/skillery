# PLAN tables: role-rules

Reference tables of [`design.md`](design.md), part of the PLAN. The decisions are in `design.md`;
this file holds only their rows.

## T-1: Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Shipped inventory missing or broken | `shipped` not `ok` (D-2) | Built-in kill entry only; `denied-commands` puts the note in its own deny text, `inventory-notes` warns it otherwise (Example 2) |
| Repository file broken, unknown key or role, `modes` set | `repo` not `ok`, or merge | Ignored, note warned on each call (Example 4); the audit's switch line does not count it (D-14) |
| A rule throws | `askRoleRules` | A note; the other rules count; task 1.10 shows notes to the model, joined to the deny reason or as context |
| The reading of a command is not complete (nesting past `shell.ts`'s depth or work bound) | `readCommand(...).complete` false | For a subagent, `denied-commands` also matches every entry against the raw text split on blanks and operators (D-5), so a nested kill is still denied |
| The engine throws or passes its deadline | `hook.mjs` | Built-in kill patterns deny in a spine repository; spawn and bypass rules pass (accepted while they warn) |
| Outside a git repository | no session | Nothing runs; documented (DEC-9, RISK-3) |
| Loose mode, or `NAVIGATOR_DISABLE=1` | the engine | Every deny of these rules, the builder denials of stage 2 included, becomes a warn; disabled stops all; documented |
| `Agent` input without `subagent_type`, or `model: inherit` | field | `general-purpose`; no model (`agent-runtime` T-6) |
| A builder needs a heavy lane for real | its report | The lead runs it; a repository may replace the list (D-2) |
| Kill in an unknown form (`pgrep … \| xargs kill`) | not detected | Accepted, documented in `navigator.md` |
| Queue package or tag missing | `gh api` in task 2.9 | Stop the task, hand over (RISK-6) |
| Hook does not load in the headless run | no marker in the transcript | D-12's recorded inputs; model run due after release |

## T-2: Risks

| Risk | Likelihood, impact | Handling |
|---|---|---|
| RISK-1 a builder denial blocks real work | low, medium | the lead runs it; the repository file replaces the list; the message names the task gate |
| RISK-2 a sibling edits the same files | high, low | D-13 at each stage start; the second to land rebases |
| RISK-3 rules do not run outside git | medium, low | accepted by the owner (DEC-9); documented |
| RISK-4 warnings never fall under 5 % | medium, low | the rule stays `warn`; the audit names the agents to fix (`agent-runtime` RISK-14) |
| RISK-5 the builder card has no room | medium, low | shorter sample values; the byte test fails before a merge |
| RISK-6 the queue package is not reachable | low, medium | task 2.9 checks first; the stage stops and hands over |
| RISK-7 two more file reads per call push the hook over 300 ms | low, medium | `hook-perf.test.ts` runs with the inventory and a repository file in its fixture (task 1.10) |
| RISK-8 in loose mode a subagent writes `docs/navigator/role-inventory.json` and empties its own list | low, low | accepted: in loose mode the denials are warnings anyway; strict mode protects the folder (engine D-8) |

## T-3: Task size

Each task's files besides generated ones (`make bundles`, `make skill-inventory` output):

| Task | Files | Task | Files |
|---|---|---|---|
| 1.2 to 1.6 | `role-rules.ts`, `role-rules.test.ts` | 2.2 | `no-poll-loops.mjs`, its test, `hooks.yaml` |
| 1.7 | replay `.mjs`, `.md`, `role-inventory.json` | 2.3 | `role-inventory.json`, `role-rules.test.ts` |
| 1.8 | `gen.py`, `tests/test_bundle_gen.py` | 2.4 | `software.md` |
| 1.9 | `hook-io.ts`, `hook.test.ts` | 2.5 | `stage-loop.md` |
| 1.10 | `hook.ts`, `hook-spawns.test.ts`, `hook-perf.test.ts` | 2.6 | `builder-brief.md` |
| 1.11 | `guard.ts`, `hook-io.ts`, `boundary.test.ts` | 2.7 | `Makefile.tmpl`, `dot-gitignore`, templates test |
| 1.12 | `strict.ts`, `hooks.yaml` | 2.8 | `scaffold.sh`, templates test |
| 1.13 | `guardrails/SKILL.md` | 2.9 | `test-control.mk`, `scaffold.sh`, templates test |
| 1.14 | `agent_audit.py`, `test_session_retrospective.py` | 2.10 | lane-check template, `scaffold.sh`, templates test |
| 1.15 | `navigator.md`, `mods.md` | 2.11 | `testing-setup.md`, CHANGELOG |
| 1.16 | `hooks.md`, CHANGELOG | 2.12 | `evidence/acceptance.md`, `../review-restructure/tasks.md` |
| 1.17, 1.18 | `evidence/` files | 3.1 | the archive move, `handover.md` |

## T-4: Delivery decisions

| Id | Decision | Who | Undo |
|---|---|---|---|
| D-15 | Task 1.13 also changes the guardrails sentence "no budget or stop rule is added" to allow the builder card's stop line, so it agrees with DEC-7 | lead (P-0010) | restore the old sentence in `skills/guardrails/SKILL.md` §5 |
| D-16 | Merges run by P-0009: `merge-ready.sh local-gates`, then an admin merge pinned to the gated head; this overrides "merge only on green CI" (#415), as the owner's brief grants for this EPIC | owner's grant, recorded by the lead | merge on green CI only |
| D-17 | Delivery decisions live here, not in `design.md`, which had 605 bytes left of its budget | lead | move the rows back under `design.md` *Delivery decisions* |
| D-18 | In `hooks.yaml` the deny rule `navigator-role-denied-commands` is on phase `phase-gate`, the two warnings on `quality` | lead (P-0010) | change the `phase` of the three entries |
| D-19 | `denied-commands` adds the built-in `kill-by-pattern` entry when the readable shipped file lacks it, so no inventory removes the kill rule (INV-3) | lead (P-0010), raised by the 1.4 builder | drop the append in `deniedCommands` |
| D-20 | When the reading is incomplete, the raw-text match also splits on quotes, backslash and `{}<>$`, and a pattern may start at any word; wider than "blanks and operators", and only in the direction of denying | lead (P-0010), raised by the 1.4 builder | split on blanks and operators only |
| D-21 | `spawn-model` treats a spawn as a fork when `subagent_type` is `fork` (agent-runtime plan-tables); whether the CLI's real fork carries it is checked in the 1.18 acceptance run | lead (P-0010), raised by the 1.5 builder | change the fork test in `spawnModel` |
| D-22 | `sandbox-bypass` also warns (denies in mode `deny`) when `shell.ts` cannot read the command whole, since an unread part cannot be checked against the families | lead (P-0010), raised by the 1.6 builder | judge only the commands read |
| D-23 | Replay corrections: a first word counts as recurring at 3 warnings; `git log` and `git diff` join `git-write`, beside `git status`, rather than a new read family; the replay evidence names git subcommands (two words), which carry no user text | lead (P-0010), raised by the 1.7 builder | remove the two entries; split `git-write` into read and write |
| D-24 | D-4 changes: a quoted word whose unquoted text equals the wanted word exactly matches, since the shell strips the quotes (`pkill "-f" x` runs `pkill -f x`); a quoted word holding a blank still never matches; a quoted cluster (`-"9f"`) matches like an unquoted one (review L2 C-1). The raw fallback reads at most 200,000 characters; past that an incomplete reading by a subagent is denied with the kill text | lead (P-0010) | match unquoted words only |
| D-25 | The unbounded raw-text match (L1 W1, L4 W1: an 80 KB nested command took 33 s, past the 25 s deadline) is raised to Critical under RISK-7 and fixed in stage 1 | lead (P-0010) | leave it a Warning for a follow-up |
| D-26 | The checker's two unmet items (no record of the 1.11 boundary trial; acceptance run before the review fixes) are evidence gaps, not code defects: the lead records the trial and re-runs the kill scenarios at HEAD (`evidence/acceptance.md` §2a, §2b) and adds the cap and the quoted-word line to `navigator.md`, instead of taking them to the owner | lead (P-0010) | bring the two items to the owner |
| D-27 | Task 2.7 routed the lanes through `$(PYTEST)` and `$(PARALLEL)` but left `test-changed` unguarded; the `ifndef TEST_CONTROL` guard of delivery-economy D-11 is added in task 2.9, beside the `test-control.mk` that defines `TEST_CONTROL`. An empty `$(PARALLEL)` leaves extra blanks, so INV-4 compares `make -n` output with runs of blanks collapsed | lead (P-0010), raised by the 2.7 builder | guard in 2.7's template; compare byte for byte |
| D-28 | The 2.12 acceptance found an opted-in scaffold that cannot resolve: the template's `linkml==1.10.0` needs `click<8.2`, `rdf-persistence==0.41.0` pins `linkml-runtime==1.12.1` (`click>=8.2`). The template's `linkml` pin moves to 1.12.1, rdf-persistence's own; a test pins it beside the queue's deps. Also: the stage's full gates exposed two test faults, fixed as light chores (INV-4 kept an outer make's `MAKEFLAGS`; the single-home trap test counted the recipe that applies `--testmon-forceselect`) | lead (P-0010), raised by the acceptance run | drop `rdf-persistence` from test-control's dependencies upstream (our library: an issue, on the owner's yes); leave the profile unresolvable |
| D-29 | Task 2.12 puts the `delivery-baseline.feature` todo in `../review-restructure/tasks.md`, but that change was archived on `develop` (#514) during this stage. The todo becomes a header line of `tests/features/delivery-baseline.feature`, on `develop` beside the scenario | lead (P-0010) | a line in the archived change (an archive is not edited); a new issue (needs the owner's yes) |
| D-30 | Stage 2 review: accepted L1 C-1 (options after `uv run`/`poetry run`, and `uv run python -m`, defeat the builder denials) and L1 C-2 (`timeout` around `sh -c 'tail -f …'` escapes the tail rule); promoted L1 W-4 = L4 W-1 = L5 S-2 to Critical, because the lane check passes `-m "unit and not quarantine or feature"`, a lane that selects quarantined tests, so the spec scenario fails; L2 W-4 (four stale hook descriptions) folded into the C-2 fix. Lead verified C-1 and C-2 by recorded input before accepting | lead (P-0010), raised by the reviewers | fix all warnings; leave the lane check as a substring test |

Under the floor (stage 1 review, recorded and not fixed in this EPIC):

- L5 W1, L3 W3: three file reads on every call; within the perf budget (p95 4 ms).
- L5 W2: `BUILTIN_KILL`, `roleOf` and the role types repeat the engine's; drift tests are a follow-up.
- L5 S1–S4: `readCommand` parsed more than once, a `Command` literal in `rawMatches`, INV-3 implemented twice, the engine role types to move into `role-rules.ts`.
- L3 W1, W2: a cast in `hook.ts` that hides type drift; no test that `role-rules.ts` imports only `shell.ts`.
- L3 W4, S1–S3: the module mixes jobs; `roleOf` shares a name with `dispatch.ts`; `readJsonFile` beside `readText`; the `answer()` null check.
- L4 W2–W4 and suggestions: `mergeRepo` nesting, magic strings, function sizes, a typed normalisation, a cache note, a `commandOfWords` constructor.
- L2 W-3, S-1, S-3, S-4: no end-to-end test of bypass or deny mode through the hook; the `ROLE_RULES` order not asserted; perf measured on `Read` only; more unknown kill forms (`ssh`, `find -exec`, `watch`, `busybox`, `$(echo pkill)`) for the docs.
- L1 W2, S3, S4: a `__proto__` key in the repository file (fix: `Object.hasOwn`); a repository may silently empty a role's deny list; no size cap on the repository file.

Under the floor (stage 2 acceptance):

- The navigator treats a repository with no commit as outside git (`rootAt`), so no role rule runs there.
- The scaffolded `tests/unit/test_lanes.py` errors when `test-control.mk` is removed (`make -n` runs a `$(MAKE)` recipe).
- A fresh scaffold's `make test` fails its coverage floor (no code yet), with or without the profile.
- test-control depends on all of `rdf-persistence`, so a project pulls the library to get the queue (D-28's other option).

Under the floor (stage 2 review, D-30):

- L1 W-1, W-2: `stdbuf`, `setsid`, `xargs`, `script` around a tail wait, and `egrep`/`rg`/`head -1` as the stopping filter, pass the tail rule (outside INV-1's wrapper list).
- L1 W-3: `make -n test`, `make help test`, `make -C test lint` are denied to a builder (the word match does not know targets).
- L1 W-5: `--test-queue --minimal` exits 0 and writes nothing, silently.
- L1 S-1–S-4: a tag source instead of a commit `rev`; `uv add`, `uv pip install`, `pip install` not in `env-sync`; `uvx`, `gmake`, `uv tool run`, `make $(echo test)` as known forms; two over-denials of `tail` options.
- L2 W-1–W-3, W-5, S-1–S-3: test gaps for wrapper forms, now closed for the accepted forms; acceptance ran at `5234e130`, before the lane-check commit; the builder card's Fixer line lost its pointer.
- L3 W-1, W-2, S-1, S-2: the `$(NOT_QUARANTINE)` shape (reworked by the promoted fix); the drop note in `test-control.mk`; a comment at the `ifndef TEST_CONTROL` guard; two `[[ … ]] &&` lines in `scaffold.sh`.
- L4 W-2, S-1, S-3: `scan()` length in `no-poll-loops.mjs`; the inline regexes and the duplicated `|` branches; the catch-all `*)` placeholder case in `scaffold.sh`.
- L5 W-1: `test-seed` and `test-changed` call raw testmon where rdf-persistence-test-control ships `selection_data seed` and `changed_tests` (with the seed cache and classifier fallbacks); a follow-up to route through them.
- After the fixes: an unknown value-taking option after `uv run` (`--index x`) is read as a flag; the lane check passes `(a) or b and not quarantine`, which starts with `(` but is not one group.
- L5 W-2, W-3, S-1, S-3: the stop rule twice in the builder card (Stop and Fixer); "seed only where used" in three places; the tag four times in the templates; the Guards line restates the inventory's list.
