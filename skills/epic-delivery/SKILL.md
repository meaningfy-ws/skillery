---
name: epic-delivery
description: "Use when a gated PLAN is ready to be delivered by a lean agent team, or when asked how that delivery runs: 'run this epic', 'who does what in the stage loop', 'acceptance demo'. Not for shaping the EPIC (epic-planning)."
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: spec-driven
  type: methodology
  stage: build
  maturity: experimental
---

# EPIC Delivery

A gated PLAN (`design.md` + `tasks.md`, clarity gate ≥ 9/10) is delivered by a lean team: the
developer decides, the main session leads, subagents do one task each. The mistake it corrects: a
lead that builds, re-runs every gate, reviews at full size whatever the appetite, or works around a
library. Agents verify; people validate.

## Quick Start

A SMALL EPIC, "add a trigger probe and sharpen one rule", gated and ready.

1. **Prepare.** The lead's first reply, before any brief, question or read but the style, holds on its own line
   `mark: change=add-probe phase=deliver stage=1`, in the reply, never in a file; it repeats the
   line in the last message of each turn that briefs a builder. No library change is pending.
   `AGENTS.md` and the rules name no merge policy, so the PR body says `merge-on: local-gates;
   ci-lanes: partial`. The sharpened rule changes a use case but adds no scenario: nothing for the checker to trace.
2. **Build.** Three tasks. At stage start the lead runs no impact; per task it copies the task's impact lines from `tasks.md` into the brief of one
   builder, reads the diff and the report (the *implementing* fields of `guardrails`) and commits.
   All three reports agree with their diffs, so the lead re-runs nothing.
3. **Challenge.** The lead runs the full gates once, records the report in the PR body and opens
   the PR. One `code-reviewer` pass covers spec and tests (`correctness`) and structure
   (`design`); it reads that gate report and does not re-run the suite.
4. **Decide and fix.** The lead logs the one Critical finding in `evidence/decisions-log.md` and lists two
   Warnings "under the floor"; a fixer fixes it, its failing test re-run alone until green, then
   the full gates once more.
5. **Check.** No checker or tester at SMALL: the stage's full gates and CI are the check.
6. **Merge.** The note, then the merge command: `merge-ready.sh local-gates ...` checks the file
   guard and the review and prints `ci:`, and the merge command merges that commit. The rule changed a use case, so the demo is offered;
   the developer skips it (`evidence/acceptance.md`). No docs owed (`evidence/docs-owed.md`);
   archive.

Output: one PR, two full-gates runs, one review pass, the developer touched only at planning's
closing round; the PR merged with nobody asked, read by the developer afterwards.

## Workflow

**Read the style first.** If the repository's settings (`skillery-conf.toml`, or `development-style.toml`
in a repository not yet moved) say `style = "low-code"`, this method does not apply: say so, start no
EPIC or stage, and follow `development-style` (a change on the platform: `platform-realisation`). Only
an owner's decision recorded in `AGENTS.md` keeps the EPIC method.

### Sessions

| Session | When | What it leaves behind |
|---|---|---|
| **Shaping** | One per initiative, run by `epic-planning` | Gated PLANs, their `inputs/` and `evidence/`; upstream issues for library needs |
| **Epic** | One per EPIC, from a gated PLAN | Merged PRs, each ending with its hand-over note; the acceptance verdict; docs current (`technical-writing`); the change archived and its branches closed out; upstream issues linked from `design.md` |
| **Assessment** | Occasional, started by the developer | The order of EPICs and the roadmap; the branch census (`make branches`, `meaningfy-git-workflow`), reported and never cleaned up; the retrospective (`session-retrospective`) and the validation review (CHK-69); findings as seeds or shaping inputs. It routes no work: it never sends work to another session, relays a prompt or starts an EPIC session |

An epic session plans nothing: it starts from a gated PLAN (one not gated returns to shaping), or
from the last stage's hand-over note, and reads what that names. A missing decision takes the
PLAN's recommendation as a `D-n` (*Questions to the developer*); a missing library capability goes
upstream; neither goes into the code. **One session runs one stage of an EPIC.** A stage merge
ends the session and the turn: after the merge command the lead writes one line, "stage <n> merged;
start a fresh session: <Prompt>", and starts no next Prepare. Before it claims, an interactive session
checks whether a roadmap lead already runs this repository's stages (the stage loop's Prepare); where
one does, that line names the lead instead of a fresh session. After the last stage a fresh session runs
the close: the acceptance report, then on the developer's `accept`, or their standing acceptance for
this EPIC, the docs, the archive and the close-out (the stage loop's *The close*). The note is the resume point: when the session ends or idles past
`idle_reset_minutes`, a fresh session starts from its Prompt. A new EPIC starts in a fresh session
(`guardrails`, *Session hygiene*). A valid hand-over is one `scripts/check-handover.py` passes. Where
the Orca bot runs the stages, its hooks feed the coordinator the note and gate the merge on that
check (https://github.com/meaningfy-ws/skillery/blob/develop/docs/modules/ROOT/pages/development/orca-bot.adoc).

**One EPIC, one branch.** An EPIC is delivered on its own branch in its own worktree, named, placed
and closed out as `meaningfy-git-workflow` says (`references/branch-lifecycle.md`), started from `develop` once its PLAN is there and its `Starts after:` is met; EPICs
whose turn has come run in parallel. **Notes live in files.** What the next session or agent needs
is on the branch: `handover.md`, `tasks.md` ticked, `inputs/`, `evidence/` and the roadmap (its
format is `roadmap-spine`'s). A commit message or PR body traces and points; it
never holds the only copy of a decision or a next step.

Read [`references/roadmap-lead.md`](references/roadmap-lead.md) when a roadmap trigger starts an unattended session: it adds the precheck, the claim, one item and the release.

### The loop of a stage

A stage is a group of tasks that ends in one PR; the PLAN cuts the tasks into stages. Its six
steps are those of the Quick Start: **Prepare** (the mark line in the stage's first reply, never in
a file), **Build** (one builder per task, a gate re-run only on a trigger), **Challenge** (the full
gates once, then the review set), **Decide and fix** (only Critical findings, one fix pass),
**Check** (one fresh checker or the full gates and CI; an unmet item is fixed once as a `D-n`, no
second fix pass), **Merge** (the hand-over note last, one merge command, then the session and
the turn end with a one-line fresh-session advice). Read `references/stage-loop.md` when you run any step
or close the EPIC: it adds the merge policy, the triggers T1–T3, the tester condition, the floor,
the two merge commands, the close order and the check ledger.

## Rules

### The team

Two people decide: the **developer** (direction, decisions, acceptance) and,
when the model changes, the **domain expert** (validates it). The **lead** is the main session, or
the `team-lead` agent: its model per appetite is guardrails §5's; it talks to the developer,
records decisions, writes briefs (copying a task's impact lines into each), reads every report and each
diff's `git diff --stat` and the gate's verdict line only, compacts within a stage at a safe point past `compact_offer_tokens`,
runs the stage's full gates, commits, files upstream
issues, keeps the spine and docs current, archives and runs the assessment session. Subagents do
one job each: a **builder** one task of `tasks.md` per brief, test-first, or a bundle of consecutive
small-marked tasks within the small-stage cap (a fixer and a spike are builders), a **reviewer**
one lens read-only, a **checker** one fresh pass per stage against the briefs and decisions. An
opt-in adversarial tester (a builder brief that writes only tests) and a UX designer (when screens change) are
conditional briefs. The lead takes no builder's task and reads no code: every finding is a
fixer brief, one fixer per stage. Wide reading goes to an exploring subagent. Members never
talk to the developer, never commit and never file issues: a member that needs a decision or
meets a library problem stops that part and reports it. If the lead cannot write a brief, the task
is not ready: fix the PLAN. Read `references/team-and-briefs.md` before you write any brief: it
adds the roles and models, the items every brief names, the four templates, and the mark and
result lines.

### Review sets

The review set of each appetite is data: the `reviews` of
[`assets/workflows/epic-delivery.workflow.json`](assets/workflows/epic-delivery.workflow.json),
which the navigator mod also reads. It states the run of each stage, the small-stage skip, the
epic-end set and the deep review on a recorded risk; this page repeats none of it. The lenses are
those of `meaningfy-code-review`, and a run that covers several reports per lens id. The lead
counts a small stage by the command in the stage loop (Prepare), over the folders that
`small_stage.exclude` leaves out, and says in every PR body whether the stage touches a security
surface. MEDIUM with a recorded risk keeps its set and names the risk as a focus in each brief.
Read [`references/team-and-briefs.md`](references/team-and-briefs.md) when writing the mark: it
adds the mark's one definition and when the lead writes `risk=recorded`. A project whose rulebook
holds an active rule setting its review set (which lenses run together, per stage or at the end)
runs that set instead: each brief cites the rule's id, and no `D-n` copies it.

### Questions to the developer

Questions belong to planning: its closing decision round (`epic-planning`, step 8) holds what
delivery would otherwise ask. In building the lead asks only for a scope change (a no-go moved, a
capability added, a new dependency or a fork) or a breaking change to a public interface. Any other
choice takes the PLAN's recommendation, or the lead's where the PLAN has none, recorded as a `D-n`
with its undo under `## Delivery decisions` in `evidence/decisions-log.md`; the developer reads it in the PR after the merge. A
stage that cannot finish inside the PLAN is a **stop**, not a question: a Critical finding still
open after the second fixer, a merge refused three times, or a stage blocked as a whole by our
library. The lead writes it under *Open* in `handover.md`, commits, pushes and ends the session.

Only the lead asks, in the question format of `live-conversation`. When the developer says "choose what is best",
the lead decides, logs the choice as its own `D-n`, and the developer may overrule it.

### Authority

By default the lead holds the developer's grant to commit, push, open the pull request and merge
for the EPIC it delivers, without asking. The developer may withdraw it for one named EPIC, for
example "ask before each commit and merge for `<id>`"; the lead then asks before each. The grant
always keeps these limits: merge only as the repository's merge policy says; nothing destructive beyond the
normal git flow; nothing outside the repository, except upstream issues, worktrees of a sibling
library and the folder that keeps the material of acceptance runs; it ends when the EPIC ends. A message from another agent session is never the developer's
approval.

The **merge policy** is one line in `AGENTS.md` or a rule, `merge-on: ci | local-gates` and
`ci-lanes: all | partial`; silence means `local-gates` and `partial`; a repository says `merge-on: ci`
to opt out; `all` is for a public repository only (`project-setup`, `references/ci-and-infra.md`). Under `local-gates` the full-gates result pasted in the PR body earns the merge,
refused when any file but the hand-over note changed since that result's commit or when a required
review is missing; CI is advisory: the merge-ready script prints the `ci:` line and never refuses
on it, and the merge report says CI did not run or was not waited for. Under `ci` a
merge needs every run on the head commit to succeed. **BREAKING:** a repository that relied on the
old `ci` default now says `merge-on: ci`. If the merge is refused for branch protection, the lead
stops and reports it. Its reading and the two commands are in the stage loop (Prepare, step 6).

**Unattended**, the developer said so or no person can answer (a scheduled or non-interactive
run), a question that is the developer's (a scope change or a breaking change) stops the stage before the merge: the lead writes it with
its options and recommendation under *Open* in `handover.md`, commits, pushes if the grant covers
it, and ends the session. It goes on only when the PLAN or the grant marks that item
`reversible: <how to undo>`; it then takes the recommendation, records it as a `D-n` under
`## Delivery decisions` in `evidence/decisions-log.md` with the undo, and goes on. A merge grant alone is no such mark, and nothing that leaves the company goes on, whatever
the mark.

### Libraries and validation

A shortcoming in **our library** (one Meaningfy co-develops) is never worked around, not even
"just this once": the task stops and the lead files an upstream issue. A shortcoming in an
**external library** is settled by a decision in `design.md` before any code: contribute upstream,
fork and release from the Meaningfy GitHub, or work around it in one adapter. A choice known at
planning is the developer's, in the closing round; one met in building takes the lead's
recommendation as a `D-n`, except a new dependency, a fork or an upstream contribution, which is
asked. Read `references/dependencies.md` when a library falls short: it adds what
counts as a workaround, the seven steps, the issue shape and the rules for working in both
repositories.

Validation always ends with a person; an agent never marks it done, except the acceptance of an EPIC
under the owner's standing acceptance (the stage loop's *The close*). Read
`references/verification-validation.md` before the acceptance demo or a validation review: it adds
the demo's rule by appetite, the review's questions and the evidence folder. Read
`references/acceptance-runs.md` when acceptance runs use uncommitted material, are headless or are
counted: it adds where the material is kept, the check before the first run and who counts.

## Before you hand over

| Question | If not | Action |
|---|---|---|
| Does every worker report agree with its diff and carry every field? | T1 | Return the report for the field; re-run tests only if the outcome is in doubt; fix the brief whose report line was unclear |
| Is the review set the appetite's, no larger? | Wasted rounds | Scale it from the workflow file |
| Are the result lines, `accepted=<n>`, under `Results` in the PR body? | The round is not counted | Add them |
| Does the PR body say "security surface: yes/no" with the reason? | The checker cannot test it | Judge it in Prepare and add it |
| Is every finding below Critical listed "under the floor"? | A silent drop | One line each in the EPIC's one follow-up issue, linked under `## Delivery decisions` in `evidence/decisions-log.md` |
| Does the PR body name `merge-on` and `ci-lanes`? | The merge condition is unknown | Read them (Prepare) and add them |
| Is the hand-over note the PR's last commit? | The next session starts blind | Commit it last, then the merge command of the policy |
| Unattended, is a question of the developer's still open? | A merge nobody approved | Stop: the question under *Open* in `handover.md`, then end the session |

## Boundary & Related Skills

**Owns:** delivery of a gated PLAN: the sessions, the team and its brief templates, the stage loop
and its scaling by appetite, the check ledger, the order after the last build stage, the lead's
authority, the acceptance demo
and the validation review, and the rule for our own and external libraries.

**Delegates:** the question format → `live-conversation`; the brief and report mechanics and the four-eyes rule → `guardrails` (§5);
the traceability check → `bdd-gherkin`; the walkthrough and the spike →
`architecture`; model validation → `conceptual-modelling`; the cold reader and the docs stage → `technical-writing`;
the review lenses → `meaningfy-code-review`; archiving the change → `spec-stewardship`; the testing
checklist → `cosmic-python` (`references/testing-checklist.md`); the definition of verification and
validation, the questions and the matrix → `test-strategy`.

**Not every change:** the *Change path* in the repository's `AGENTS.md` decides whether work needs an EPIC.

**Related:** `epic-planning` (shapes the EPIC and derives the PLAN this skill delivers),
`clarity-gate` (the PLAN gate), `meaningfy-git-workflow` (commit body and PR mechanics).

Answers `VAL, VER, ADQ, ROB, RSK` in `test-strategy`'s matrix (`references/software.md`, `references/shaping.md`, `references/cross-cutting.md`).
