# EPIC: Run the unattended roadmap lead without Orca

**Parents:** seeds `inputs/seeds/2026-12-25-owner-words.md`, `inputs/seeds/2026-12-25-harness-dependence-report.md`; `roadmap-lead` DEC-6, D-7
**Starts after:** none

> **Assumed, not yet confirmed by the owner.** The owner gave the rule and the go-ahead to shape. The
> question round (`inputs/qa.md`) got no answer, so DEC-1 to DEC-8 and the invariants are the
> planner's recommendations. The owner confirms or corrects them before the PLAN is derived.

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
  the same precheck and, only when an item may start, one headless Claude Code session (nobody at the
  screen) with the same prompt.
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

On an account with no Orca, the owner installs the printed cron line for a scratch repository with a
one-task EPIC and types no prompt. At one full hour the lead merges the plan marked ready; at the
next it delivers stage 1.

## Key decisions

- **DEC-1** Without Orca, cron on the user's own machine starts the lead, hourly. Because: the lead's
  worktrees, claims and daily count live on that machine's disk, and `rule-steward` is already
  scheduled this way. So: the renderer prints a cron line; a stage may wait up to an hour after a
  merge. Not: GitHub Actions, whose hosted runner starts empty, so claims and the count need a new
  home, and which needs a Claude key in the repository's secrets.
- **DEC-2** `stage-feed.py` does not change. Because: cron carries no merged pull request, and the
  lead already reads the hand-over note itself. So: the report's second change is dropped.
- **DEC-3** The plain form is for Linux and macOS. Because: no record was found of an unattended lead
  on Windows. So: a Windows user without Orca starts the lead by hand, and the page says how.
- **DEC-4** The headless session may do only what an allow-list permits; any other call is refused.
  Because: it commits, pushes and merges with nobody there to approve. So: the page gives a starting
  list that the user reads and installs, and the printed line never turns permission checks off.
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

## Must stay true

| Id | Fact | Holds | Breaks |
|---|---|---|---|
| I-1 | With no Orca on the machine, every skillery script gives the same result as with it, wording aside | the precheck prints the same item | a script stops because `orca` is missing |
| I-2 | For the same arguments, both forms carry the same precheck and the same prompt | a limit of 2 a day is in both | the limit is in one only |
| I-3 | At most one session works on an EPIC, even with both triggers installed | the second finds the claim and ends | two sessions push to one branch |

## Rabbit-holes

- **RISK-1** A headless session may end while its subagents still work; this is untested. Likelihood
  medium, impact high. The PLAN tries it first, before any other task; if it fails, the EPIC is re-shaped.
- **RISK-2** cron starts with a minimal `PATH`, so `claude` or `gh` may not be found and the run fails
  unseen. Likelihood medium, impact medium. Mitigate: a log file, and a run by hand as a page step.
- **RISK-3** An unattended session does something unwanted. Likelihood low, impact high. Mitigate:
  DEC-4 and the precheck's limits (three starts a day, two live EPICs).
- The allow-list has to let a stage build and test. How wide that makes it is the PLAN's question.
- The open pull request 1012 (`plan-once-gate-gaps`) also edits `epic-planning/SKILL.md` and
  `orca-bot.adoc`. The second to land rebases.

## No-gos

- No support for other harnesses (Codex, Gemini CLI, Antigravity): section 2 of the report.
- No GitHub Actions trigger and no Windows Task Scheduler form.
- No removal of the Orca bot, its pages or its hooks.
- No change to the navigator: it already works outside Orca.
- No lint check against new mentions of Orca.
- No instructions to the lead through GitHub comments.

---

## What Changes

- `skills/epic-delivery/scripts/lead-automation.py`: also prints a cron line (DEC-1, DEC-6)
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
