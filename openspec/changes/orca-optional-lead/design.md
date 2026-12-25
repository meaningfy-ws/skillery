> Derives from: EPIC orca-optional-lead (`proposal.md`)

## Records touched

Specs `stage-automation` and `roadmap-lead` (deltas in `specs/`).

## Context

- cron cuts a command at 998 characters and turns `%` into a newline (`man 5 crontab`). Precheck and
  prompt take 719; the harness command, `PATH` and log can pass the limit.
- Claude Code's headless run waits for background subagents, but by default stops them 10 minutes after
  the last turn (code.claude.com/docs/en/headless.md). Builders may run longer.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-9. **Non-Goals:** the EPIC's No-gos.

## Decisions

### D-1 One real headless run decides whether anything is built
Stage 1 runs the card `evidence/headless-spike.md` once on Claude Code, with the wait raised to two
hours. On a fail nothing else is built: the result goes under `## Open` of the hand-over note and the
EPIC returns to shaping. Because: RISK-1.

### D-2 The cron form prints a start script that carries its own cron line
`--form cron` prints a shell script. The owner saves it and installs the cron line from its comment.
Because: the cron limits above; a file can be run by hand (RISK-2). `--form orca` is the default (DEC-6).

### D-3 Three settings have no default in the cron form
| Setting | Value |
|---|---|
| `--harness-cmd` | the headless command, shell text put in as given; the prompt follows as one last argument |
| `--scripts-dir` | the folder holding `meaningfy-building/<version>/` and `meaningfy-core/<version>/`; each run takes the newest, as today |
| `--save-as` | absolute path of the saved script; the log is that path plus `.log` |

Because: DEC-9. So: both forms call `precheck()` with a folder; the Orca form passes today's.

### D-4 The script keeps the `PATH` of the terminal that printed it
Because: cron's own `PATH` may lack the harness and `gh` (RISK-2). So: print it again if a tool moves.

### D-5 Permissions are a settings file that the harness command names
The page gives `inputs/allow-list.json` as the starting list, and the headless card's command. Its
`--permission-mode dontAsk` refuses every call not allowed. Because: DEC-4. So: the list names
commands, not the whole shell. It is no sandbox: `make` and `python3` run any code, and allow rules in
the user's own settings also count. The page says both.

### D-6 The lead reports to GitHub only where the runtime has no decision channel
It comments on the EPIC's open pull request; without one, on the open issue titled `<id> is blocked`,
created when none is open. It posts nothing when its last text there is the same, and names a worktree
by folder name only. Because: DEC-5; a `dirty` EPIC comes up daily, and the repository may be public.

## Algorithm / approach

`--form cron --repo-path /w/app --harness-cmd 'my-harness --run' --scripts-dir /p --save-as /w/lead.sh`:

```sh
#!/bin/sh
# Save as /w/lead.sh, then add this line with crontab -e:
# 0 * * * * /bin/sh /w/lead.sh >>/w/lead.sh.log 2>&1
PATH='<PATH when printed>'; export PATH
cd /w/app || exit 2
<precheck, as in the Orca form> || exit $?
my-harness --run '<prompt>'
```

Paths are shell-quoted; `%` in the cron line becomes `\%`. Safe to repeat: printing changes nothing.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| `exec` before the harness command | run it plainly | `exec` refuses a leading `NAME=value` |

## Invariants

| Id | Invariant | Kind | Holds; breaks | Write paths | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 (I-1) | The cron form needs no Orca | state | runs with no `orca`; calls it | create: `render_cron`; update, replace, delete, bulk, internal: none | `lead-automation.py` | `test_cron_script_starts_the_harness_once` |
| INV-2 (I-2) | Same arguments give both forms the same precheck, limits and prompt, scripts folder aside | state | 2 a day in both; in one | create: `render`, `render_cron`; update, replace, delete, bulk, internal: none | `precheck()`, `PROMPT` | `test_both_forms_share_precheck_and_prompt` |
| INV-3 (I-3) | One session per EPIC | history | the second ends; both push | create, replace: `take`; delete: `release`; update, bulk, internal: none | `worktree_claim.py` | `test_two_processes_take_at_once_exactly_one_wins`, `test_dead_claim_over_clean_tree_is_taken`, `test_release_by_non_holder_is_refused_naming_holder` |

## Error matrix

| Failure mode | How detected | Expected handling |
|---|---|---|
| A D-3 setting missing, a path not absolute | arguments | exit 2, one stderr line, no output |
| `--bot`, `--model` with the cron form | not detected | ignored; `--help` says so |
| Nothing to start; precheck fails | its exit 1; 2 | same exit code, reason in the log |
| Harness command not found | exit 127 | in the log; one of the day's starts is used |
| `gh` or `git push` not signed in under cron | the page's check | fix before installing |
| Call not on the list | harness refuses | *A stop for the owner* in `roadmap-lead.md` |

## Risks / Trade-offs

RISK-1: D-1. RISK-2: D-2, D-4. RISK-3: D-5. macOS is untried; the page says so.

## Open Questions

None.
