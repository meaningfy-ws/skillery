# The scheduled weekly report (optional)

A scheduler entry on the owner's own workstation starts the CLI at the vault root once a week and
types `/meaningfy-core:rule-steward report`. It is the owner invoking the skill: it runs under the
vault's permission settings and nothing leaves the workstation. The machine must be on at that time;
otherwise the owner runs the skill by hand, as the load nudge reminds them.

**The run applies nothing.** `report` mode runs steps 1 to 6 of the weekly procedure and stops. It
changes no rule note and applies no proposal; the owner reads the note and answers in a session
(steps 7 and 8). Step 6 stamps `rules.py reported`, so the nudge stays quiet for a week.

## What the run writes

One run note, `04 Daily/rule-steward/<YYYY-MM-DD>.md`, in the vault, following the run-note
convention of `vault-conventions` (a deployed agent's notes go in `04 Daily/<agent>/`). The note
carries the report table of step 6, one row per flag, candidates last. Its properties:

| Property | Value |
|---|---|
| `kind` | `assessment` (no run-note kind exists yet) |
| `date` | the run date |
| `subject` | `rule review` |
| `verdict` | one line: the number of flags, or `no flags` |
| `private` | `true` |
| `project` | the project that builds the agent, as a wikilink, when the owner has one; empty otherwise |

When Langfuse is not reachable, the note says so in one line and lists only the lint, golden and
candidate rows, with no usage flag; it never guesses usage.

## Linux (cron)

A headless run cannot answer a permission prompt, so any tool that would ask is refused. Allow the
rulebook script in the vault's settings (the permission settings are `vault-setup`'s).
`--permission-mode acceptEdits` accepts the run's own file edit (the run note); the command line
denies `mv` and `rm`, so an unattended run never moves or deletes a note. The three `LANGFUSE_*`
variables must be set in the environment cron gives the run.

`crontab -e`. cron starts with a minimal `PATH`, so set it first to include where `claude` lives
(`command -v claude` shows it); then one line (Mondays, 08:00):

```
PATH=<folder of claude>:/usr/local/bin:/usr/bin:/bin
0 8 * * 1 cd "<vault path>" && claude -p "/meaningfy-core:rule-steward report" --permission-mode acceptEdits --disallowedTools "Bash(mv:*)" "Bash(rm:*)" >> "<owner folder>/rule-steward.log" 2>&1
```

## Windows (Task Scheduler)

Put the command in `rule-steward.cmd` in the owner folder (outside the vault), so the task line stays
short and free of nested quotes:

```
@echo off
cd /d "<vault path>"
claude -p "/meaningfy-core:rule-steward report" --permission-mode acceptEdits --disallowedTools "Bash(mv:*)" "Bash(rm:*)" >> "<owner folder>\rule-steward.log" 2>&1
```

Then, in `cmd`:

```
schtasks /create /tn "rule-steward" /sc weekly /d MON /st 08:00 /tr "\"<owner folder>\rule-steward.cmd\""
```

## Enable, check, switch off

- **Enable.** The owner adds the entry above; nothing installs it, and no skill or hook does.
- **Check.** Run the command by hand once: `04 Daily/rule-steward/<date>.md` appears, the log shows no
  permission prompt left waiting, and `git status` of the vault shows no rule note changed.
- **Switch off.** Linux: `crontab -e` and delete the two lines. Windows:
  `schtasks /delete /tn "rule-steward" /f`. The owner can still start the review by typing
  `/meaningfy-core:rule-steward`.
