# EPIC: Run the unattended roadmap lead without Orca

**Parents:** seeds `inputs/seeds/2026-12-25-owner-words.md`, `inputs/seeds/2026-12-25-harness-dependence-report.md`, `inputs/seeds/2026-12-25-harness-spike-report.md`; `roadmap-lead` DEC-6, D-7
**Starts after:** none

## Why

The owner's rule: skillery "must not be" dependent on or tied to Orca. One activity breaks it. The
unattended roadmap lead can be started only by Orca automations: `lead-automation.py` prints nothing
else. Four sentences in skills and specs also state Orca as the rule instead of as one way to do it.
Shaping, planning, attended delivery, closing and releasing already run without Orca.

## Appetite

SMALL: one capability, in a few places. The precheck, the claim and the lead's loop are reused as is.

## Kind

development: a second output of one script, with wording and one page around it.

## Solution outline

- The command that prints the Orca automations can also print a cron line. Each hour the line runs
  the same precheck and, only when an item may start, one headless session (nobody at the screen)
  with the same prompt.
- The user says which harness (the agent program, such as Claude Code) runs that session, by giving
  its headless command. **Proven at acceptance: Claude Code. Not proven: any other harness.**
- A blocked EPIC reaches its owner through GitHub when there is no Orca.
- Texts that name Orca as the only way name it as one way.
- One page takes a user without Orca from nothing to a running lead. The Orca pages are labelled optional.

## Success measure

- **Measured:** the activities of the report's table 1.3 that cannot run without Orca, and the
  sentences that state Orca as the rule.
- **Inputs:** the seed report and the acceptance run on a scratch repository.
- **Baseline:** one activity and four sentences, at `eea9af15`.
- **Target:** none of either.
- **Not allowed to reach it:** removing or weakening the Orca form, or turning off permission checks.

## Demo

On an account with no Orca, the owner prints the cron line with Claude Code's headless command,
installs it for a scratch repository with a one-task EPIC, and types no prompt. At one full
hour the lead merges the plan marked ready; at the next it delivers stage 1.

## Key decisions

- **DEC-1** Without Orca, cron on the user's own machine starts the lead, hourly. Because: the lead's
  worktrees, claims and daily count live on that machine's disk, and `rule-steward` is already
  scheduled this way. So: the renderer prints a cron line; a stage may wait up to an hour after a
  merge. Not: GitHub Actions, whose hosted runner starts empty, so claims and the count need a new
  home, and which needs a model provider's key in the repository's secrets.
- **DEC-2** `stage-feed.py` does not change. Because: cron carries no merged pull request, and the
  lead already reads the hand-over note itself. So: the report's second change is dropped.
- **DEC-3** The plain form is for Linux and macOS. Because: no record was found of an unattended lead
  on Windows. So: a Windows user without Orca starts the lead by hand, and the page says how.
- **DEC-4** The headless session may do only what an allow-list permits; any other call is refused.
  Because: it commits, pushes and merges with nobody there to approve. So: the page gives a starting
  list for Claude Code that the user reads and installs. Permissions belong to the command the user
  gives (DEC-9); the script adds nothing that turns them off, and the page shows no such command.
- **DEC-5** Without Orca, the lead reports a blocked EPIC as a comment on its open pull request, or
  as a new GitHub issue when it has none. Because: GitHub is already required and notifies the owner.
  So: `roadmap-lead.md` names this channel. The owner still answers with `answer <id>: <text>` in a
  session; the lead takes no instruction from a GitHub comment.
- **DEC-6** Orca stays supported as an option, and its output does not change. Because: the rule is
  against dependence, not against Orca. So: with no form named, the command prints what it prints today.
- **DEC-7** "Fix failed CI on a stage PR" gets no plain counterpart. Because: local gates decide the
  merge and CI is advisory (P-0009). So: the page says that this automation exists only with Orca.
- **DEC-8** Acceptance runs on a scratch repository. Because: a failed first run then costs nothing.
  So: the scenario is `@manual` and the owner runs it once.
- **DEC-9** The plain trigger names no harness: the harness's headless command is a setting. Because:
  the owner wants it "harness-neutral, not Claude Code only". So: the script that prints the cron line
  requires that command and has no default for it. No harness name or harness folder is written into
  the cron line, its precheck or the prompt by the script; today's precheck looks for the scripts in
  `~/.claude`, so in the plain form that place is a setting too. The page documents one value, Claude
  Code's. The Orca form keeps its output (DEC-6). Not: a list of known harnesses in the script, which
  would promise more than is proven.

## Must stay true

| Id | Fact | Holds | Breaks |
|---|---|---|---|
| I-1 | With no Orca on the machine, every skillery script gives the same result as with it, wording aside | the precheck prints the same item | a script stops because `orca` is missing |
| I-2 | For the same arguments, both forms run the same precheck script with the same limits and carry the same prompt, whatever harness command is given; only the place where the scripts are found may differ | a limit of 2 a day is in both | the limit is in one only, or the prompt changes with the harness |
| I-3 | At most one session works on an EPIC, even with both triggers installed | the second finds the claim and ends | two sessions push to one branch |

## Rabbit-holes

- **RISK-1** A harness's headless session may end while its subagents still work; this is untested on
  every harness. Likelihood medium, impact high. The PLAN tries it first, on Claude Code, before any
  other task; if it fails there, the EPIC is re-shaped. For another harness it stays open.
- **RISK-2** cron starts with a minimal `PATH`, so the harness command or `gh` may not be found and the
  run fails unseen. Likelihood medium, impact medium. Mitigate: a log file, and a run by hand as a page step.
- **RISK-3** An unattended session does something unwanted. Likelihood low, impact high. Mitigate:
  DEC-4 and the precheck's limits (three starts a day, two live EPICs).
- The allow-list has to let a stage build and test. How wide that makes it is the PLAN's question.
- Why other harnesses are unproven: the spike found that skillery 5.3.0 installs in Codex and
  Antigravity, but the named agents the lead uses are not available there as they are, and no model run
  was made. The trigger would start such a session; nothing says the lead would then finish a stage.
- `worktree_claim.py` recognises only a `claude` process as the holder. Under another harness a claim
  stays live until released, so I-3 holds, but a session that dies holds its EPIC until a person
  releases the claim. The page says so; this EPIC does not change the script.

## No-gos

- No support for other harnesses (Codex, Gemini CLI, Antigravity), section 2 of the report: no agent,
  hook or skill is ported, and no promise is made that the lead works on them. DEC-9 only keeps the
  trigger from being a new tie to Claude Code.
- No GitHub Actions trigger and no Windows Task Scheduler form.
- No removal of the Orca bot, its pages or its hooks.
- No change to the navigator: it already works outside Orca.
- No lint check against new mentions of Orca.
- No instructions to the lead through GitHub comments.

---

## What Changes

- `skills/epic-delivery/scripts/lead-automation.py`: also prints a cron line, with the harness command as a setting (DEC-1, DEC-6, DEC-9)
- `skills/epic-delivery/references/roadmap-lead.md`: names the GitHub channel (DEC-5)
- `skills/epic-planning/SKILL.md`, step 4: the lead or the owner merges the plan pull request
- `skills/guardrails/assets/requirements.yaml`, C5: a trigger binding, not an Orca one
- a new page on running the lead without Orca; the three bot pages and their README rows labelled optional

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `stage-automation`: stage sessions may be started by a trigger other than Orca's; the renderer prints two forms

## Impact

The files above, `tests/test_lead_automation.py`, one `@manual` scenario, `hooks.yaml` only if its
wording states Orca as the rule, and the CHANGELOG. No dependency is added. Not breaking.
