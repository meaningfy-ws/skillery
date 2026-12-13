# The scheduled weekly report (optional)

A scheduler entry on the owner's own workstation starts the CLI at the vault root once a week and
types `/meaningfy-core:rule-steward report`. It is the owner invoking the skill, and nothing leaves
the workstation. The machine must be on at that time; otherwise the owner runs the skill by hand, as
the load nudge reminds them.

**The run applies nothing, and the command line enforces it.** `report` mode runs steps 1 to 6 of
the weekly procedure and stops; the owner reads the note and answers in a session (steps 7 and 8).
A headless run cannot answer a permission prompt, so `--permission-mode default --permission-prompts
none` refuses every tool call that is not on the `--allowedTools` list. The list holds only the
read-only `rules.py` subcommands the report runs and an edit under the run-note folder. Anything
else, such as `retire`, `update`, `approve`, `mv` or an edit of a rule note, is refused, so the run
cannot change a rule note. Reading files in the vault needs no approval.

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

The stamp (`rules.py reported`) is written only after the note is written. When Langfuse is not
reachable the run follows step 1 of `SKILL.md`: a partial note, and no stamp.

## What the command line allows

Four `Bash` rules, each the exact call from `SKILL.md`, one edit rule and one read rule:

- `python3 <home>/.claude/plugins/cache/meaningfy-skillery/meaningfy-core/*/skills/rulebook/scripts/rules.py stats`
  and the same path with `lint --store vault`, `check --golden` and `reported`. `<home>` is the home
  folder written out, the middle `*` is the installed version (on Windows, `python` and the Windows
  path). A rule does not cover a compound command, and no write subcommand is on the list.
- `Edit(./04 Daily/rule-steward/**)`, relative to the vault root where the command starts; it covers
  the Write tool too.
- `Read(/<home>/.claude/plugins/cache/meaningfy-skillery/meaningfy-core/**)`: the run reads this
  page for the note's format, and the plugin folder is outside the vault. `<home>` starts with `/`,
  so the rule starts with `//`, which marks an absolute path.

## Linux (cron)

The three `LANGFUSE_*` variables go in a file readable only by the owner (`chmod 600`), one
`export LANGFUSE_...=...` line each, and the cron line sources it; never write them into the
crontab.

`crontab -e`. cron starts with a minimal `PATH`, so set it first to include where `claude` lives
(`command -v claude` shows it); then one line (Mondays, 08:00; cron has no line continuation, so it
stays on one line):

```
PATH=<folder of claude>:/usr/local/bin:/usr/bin:/bin
0 8 * * 1 . "<owner folder>/rule-steward.env" && cd "<vault path>" && claude -p "/meaningfy-core:rule-steward report" --permission-mode default --permission-prompts none --allowedTools "Bash(python3 <home>/.claude/plugins/cache/meaningfy-skillery/meaningfy-core/*/skills/rulebook/scripts/rules.py stats)" "Bash(python3 <home>/.claude/plugins/cache/meaningfy-skillery/meaningfy-core/*/skills/rulebook/scripts/rules.py lint --store vault)" "Bash(python3 <home>/.claude/plugins/cache/meaningfy-skillery/meaningfy-core/*/skills/rulebook/scripts/rules.py check --golden)" "Bash(python3 <home>/.claude/plugins/cache/meaningfy-skillery/meaningfy-core/*/skills/rulebook/scripts/rules.py reported)" "Edit(./04 Daily/rule-steward/**)" "Read(/<home>/.claude/plugins/cache/meaningfy-skillery/meaningfy-core/**)" >> "<owner folder>/rule-steward.log" 2>&1
```

## Windows (Task Scheduler)

Set the three `LANGFUSE_*` variables as user environment variables. Put the command in
`rule-steward.cmd` in the owner folder (outside the vault), so the task line stays short and free of
nested quotes. Write the four `Bash` rules and the read rule as above, with `python` and the Windows
path (the Windows form of the read rule is not tested yet):

```
@echo off
cd /d "<vault path>"
claude -p "/meaningfy-core:rule-steward report" --permission-mode default --permission-prompts none --allowedTools "Bash(python <home>\.claude\plugins\cache\meaningfy-skillery\meaningfy-core\*\skills\rulebook\scripts\rules.py stats)" <the other three Bash rules> "Edit(./04 Daily/rule-steward/**)" <the read rule> >> "<owner folder>\rule-steward.log" 2>&1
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
