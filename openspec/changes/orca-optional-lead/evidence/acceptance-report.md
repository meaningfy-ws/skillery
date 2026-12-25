# Acceptance report: orca-optional-lead

## 1. In short

The unattended roadmap lead (the bot that delivers one stage of an EPIC per session) could be started
only by Orca automations. A person without Orca had no way to run it, and four sentences in skills and
specs named Orca as the rule. Now `lead-automation.py` can print a cron line (cron is the Linux and
macOS timer) that runs the same precheck each hour and starts one headless session (nobody at the
screen) only when an item may start. A new page, `lead-without-orca.adoc`, takes a user from nothing to
a running lead. The Orca form and its output are unchanged, and the Orca pages now say Orca is optional.

## 2. What was done

- **Stage 1**, PR #1024: ran the headless card once on Claude Code (the proof the PLAN asked for first).
  A session waited for its background helper (822 seconds, exit 0, nothing cut). Unlisted calls were
  refused. 4 checks of 4 passed.
- **Stage 2**, PR #1028: `--form cron` prints a start script that carries its cron line; it is refused
  without its settings (`--harness-cmd`, `--scripts-dir`); the lead's loop names GitHub as the channel
  for a blocked EPIC; the sentences that stated Orca as the rule now name it as one way.
- **Stage 3**, PR #1031: the page `lead-without-orca.adoc` (set-up, starting allow-list, checks, switching
  off, releasing a dead claim, starting by hand on Windows), the three Orca pages and two README rows
  labelled optional, the changelog.

## 3. How it was done

The renderer kept its Orca output and gained a second form, so the same precheck, limits and prompt run
under both triggers. The harness's headless command is a setting with no default, so no harness is written
into the line. Permissions stay the user's: the page gives a starting allow-list to read and install.
Every stage passed `make validate` on its head commit; CI was advisory.

## 4. Decisions to vet

- **D-7**: a merge written as `sha=$(git rev-parse HEAD) && git merge ...` was refused under `Bash(git *)`
  and no working rule is known. The page says so and tells the reader to add a rule for the stage loop's
  merge command or run it by hand. Consequence: an unattended stage may stop at its merge. Recommendation:
  accept, then find the rule in a follow-up.
- **D-8**: the page's cold read failed; its three blocking gaps were fixed in one pass and the page was
  not read cold again. Recommendation: accept; the demo below is the second read.

## 5. Demo and assessment

**Not run.** The PLAN's demo (cron on a scratch repository, a one-task EPIC, no prompt typed, plan merged at
one hour, stage 1 delivered at the next) is a `@manual` scenario for the owner (tests/features/roadmap-lead.feature,
"cron delivers a one-task EPIC with no prompt typed"). Expect it to stop at the merge of stage 1 on the page's
starting allow-list (D-7). The second scenario, "A blocked EPIC reaches the owner through GitHub", is also
`@manual`. Verdict: **pending**, so the standing accept-all does not apply.

## 6. Measurements

Target: no activity that needs Orca and no sentence naming it as the rule (baseline: one and four).
Stage 2 removed the sentences and added the trigger; the one activity that stays Orca-only by design is
"fix failed CI on a stage PR" (DEC-7), named on the page. Not re-counted by an independent run at close.
The stage 1 headless proof holds for Claude Code only; no other harness is proven.

## 7. Left open

- W4: the third daily start of the cron form probably does no work (existing defect of `lead-precheck.py`).
- W5: reword the Purpose of `openspec/specs/stage-automation/spec.md` at the archive.
- The page reads "`<id> live: pr`" where it should read "`<id> live: delivering, pr`".
- A dead session under another harness holds its claim until a person releases it.
- macOS untried; Windows is by hand.

## 8. Your answer

Run the two `@manual` scenarios once, then reply `accept orca-optional-lead` or
`reject orca-optional-lead: <what is wrong>`.
