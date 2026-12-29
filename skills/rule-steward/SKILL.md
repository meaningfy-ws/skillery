---
name: rule-steward
description: "Use this skill when the weekly review of a Meaningfy vault reaches its rules step, or when the owner asks how their rules are doing: read the window's rule usage from Langfuse, run the lint and the golden examples, review the staged rule candidates, flag rules never loaded, never cited, overridden, violated or stale, propose retire, revise, merge, split, confirm or promote for each, and apply only what the owner approves. Stops when Langfuse is not reachable. Drafting rules from the owner's words is rule-learner; the weekly review as a whole is vault-planning."
license: Apache 2.0
disable-model-invocation: true
metadata:
  purpose: knowledge
  area: personal
  subject: obsidian
  type: methodology
  stage: any
  maturity: experimental
---

# Rule Steward

Rules rot: one stops matching how the owner works, another is never loaded, two start to disagree.
Once a week this skill reads how each rule was actually used, from the session traces in Langfuse,
and proposes retire, revise or confirm. It forgets nothing on its own: every change is the owner's
decision, and a retired rule stays readable. The rule model and the script are `rulebook`'s.

## Quick Start

**Input:** the rules step of the owner's weekly review.

1. `rules.py stats` prints the past 30 days:

   ```
   window 2026-09-29..2026-10-29: 412 observations, 57 rules.py events
   rules written: 6
   memory writes denied: 2
   id      loaded cited overridden violated
   R-0012  9 3 2 0
   FLAG R-0012 overridden 2: propose revise, supersede or retire; reasons: "US client prefers a surname"; "internal memo"
   FLAG R-0031 never-loaded: propose retire
   -- end --
   ```

2. `rules.py lint` and `rules.py check --golden` add their findings; two candidates wait in
   `00 Inbox/proposed/`.
3. The report to the owner, one row per flag:

   | Rule | Flag | Proposal |
   |---|---|---|
   | R-0012 greet by first name | overridden twice ("US client prefers a surname"; "internal memo") | narrow it to `audience:internal`, or retire it |
   | R-0031 price at a fixed cost | never loaded in 30 days | retire |
   | R-0050 prefer the active voice (candidate) | waiting since 2026-10-28 | approve, edit, reject or leave |

4. The owner answers "narrow R-0012, keep R-0031, approve R-0050". Apply:
   `rules.py update R-0012 --scope activity:writing --scope audience:internal`, then
   `rules.py approve R-0050`. R-0031 stays.

## Workflow: the weekly procedure

Every read and write goes through the rulebook script. The rulebook skill ships in the same bundle,
so its folder is a sibling of this one: take the parent of this skill's base directory
and add `rulebook/scripts/rules.py`. Run it by that full path, written out with no `..` and
unquoted, the way the rulebook skill says, so your permission settings match it. If no file
is there, stop and say in one line: "The rulebook skill is not installed; the rules cannot be reviewed."

1. **Usage.** Run `stats` (default window 30 days). Exit 3 has two causes, and its message names
   which. **Langfuse** not configured or not reachable: **stop**, tell the owner "rule monitoring is
   unavailable:" followed by the message, and never guess usage from memory or from the vault. In
   report mode do not stop: go on to steps 3 to 5, write the run note with one line saying usage is
   missing and no usage flag, and do not run `reported`, so the nudge keeps asking.
   **The vault** not found (`MEANINGFY_VAULT` unset outside the vault root): say so and ask the owner
   to start the review at the vault root or set the variable. The owner may ask to go on with
   the lint, the golden examples and the candidates without usage. Read `references/langfuse.md`
   when `stats` cannot reach Langfuse or its counts look wrong: it adds the settings, how events are
   found and counted.
2. **Format check.** If `stats` warns that it found no `rules.py` events, the trace format may have
   changed; if it warns of no usage data, no session was traced in the window. Report either, and
   raise no usage flag this week. If it reports truncated outputs, say how
   many: those loads counted without ids.
3. **Lint.** Run `lint --store vault`. Every error and warning is a flag.
4. **Golden examples.** Run `check --golden`. A failing example is a flag.
5. **Candidates.** List the `kind: rule` notes in `00 Inbox/proposed/` (`status: idea`), or
   `Inbox/proposed/` in a vault without folder numbers.
6. **Report.** One table: rule, flag, proposal (below). Candidates last. Keep it to what needs a
   decision; a rule with no flag is not listed. To see whether subagents got their rules, ask the
   person to type `agent_audit.py agents --inventory <path>` (a `meaningfy-building` script); a high
   `rules: none` count means rules did not reach those agents, so say so in the report and do not
   run the script yourself. When the report is complete, run `rules.py reported`:
   it stamps today's date, and the load nudge stays quiet. In report mode, run it only after the
   run note is written; if the note could not be written, do not run it.
7. **Decide.** The owner answers each row. Nothing is applied without an answer; an unanswered row
   waits for next week.
8. **Apply** in the same session, through the script: `retire R-NNNN --reason "..."`, `update`,
   `confirm`, `approve`, `add --supersedes`. Then run `lint` once more and report what changed.

**Report mode.** Started as `/meaningfy-core:rule-steward report`, run steps 1 to 6, write the table
as a run note and apply nothing. Read `references/schedule.md` when started in report mode or asked to
schedule the review: it adds the run note's properties and the weekly cron and Windows forms.

## Rules

**Flags and proposals.** Fixed conventions over the window; `stats` computes the first five.

| Flag | Threshold | Proposal |
|---|---|---|
| Never loaded | `active`, added 30 or more days ago, never loaded in the window | retire (forget) |
| Loaded, never cited | loaded 5 times or more, cited 0 | revise or narrow its scope; never retire on this alone |
| Overridden | 2 times or more | revise, supersede or retire, quoting the owner's reasons |
| Violated | 3 times or more | strengthen the procedure, or ask whether the rule still holds |
| Stale | not confirmed for more than 90 days | confirm or retire |
| Lint | any error or warning | the fix the finding names: merge duplicates, resolve a conflict with the owner, split an oversized activity |
| Golden | a golden example fails `check` | fix the rule, or update the example |
| Promote | the owner marks a rule as relevant to the company | draft a `kind: skill-change` note in `00 Inbox/proposed/` naming the skill it belongs in (when `vault-conventions` is not among your available skills, give the owner the note's text to file by hand) |

"Cited" is self-reported by the agent, so it is weaker than "loaded" and "overridden".

**Proposals the owner can choose.**

- **Retire:** `retire` with the owner's reason. Never delete a rule note.
- **Revise:** `update` the wording, scope, strength or check pattern; the id stays.
- **Merge:** keep one rule, `retire` the others with "merged into R-NNNN".
- **Split:** `add` the narrower rules, then `retire` the old one with "split into ...".
- **Confirm:** `confirm`, when the owner says the rule still holds.
- **Promote:** a `skill-change` note; a person opens the skillery change. Never edit a skill, and
  never set `memory: common` on a rule.

**Common mistakes**

| Mistake | Why it fails | Do instead |
|---|---|---|
| Guessing usage when Langfuse is down | a rule that looks unused may be used every day | stop at step 1; in report mode, note usage as missing and skip `reported` |
| Flagging a rule younger than 30 days as unused | it has not had a full window | never flag it as unused |
| Applying a proposal the owner did not answer | silence is "leave it" | carry the row to next week |

## Boundary & Related Skills

**Owns:** rule usage monitoring from Langfuse, the steward's flags and thresholds, the weekly
grooming and forgetting procedure, and the promotion proposal.

**Repository rules belong to that repository's team: never groomed, retired or reported here.**

**Delegates:** the rule model and every read and write → `rulebook`; drafting new rules →
`rule-learner`.

**Related:** `rulebook`, `rule-learner`, `vault-planning` (the weekly review that calls this step)
and `vault-conventions`.

If `vault-planning` is not among your available skills, it is not installed: it ships in the plugin
`vaultsmith`, which needs `meaningfy-core` from the marketplace `meaningfy-ws/skillery#releases`.
Offer its install (`/plugin marketplace add meaningfy-ws/vaultsmith#main`, then
`/plugin install vaultsmith@vaultsmith`); if the person declines or cannot reach the plugin, go on
without it and say what is lost: the weekly review that calls this step.

Answers `VAL, ADQ` in `test-strategy`'s matrix (`references/cross-cutting.md`).
