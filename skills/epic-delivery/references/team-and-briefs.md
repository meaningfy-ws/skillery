# The team and its briefs

Who plays each role and the brief each member gets. The brief and report mechanics (fresh not a
copy, inputs as paths, the base report, the four-eyes rule) are owned by `guardrails` §5; this page
adds only what delivery puts into them.

## Who plays each role, and when

The developer and the domain expert are people (`SKILL.md`, *The team*).

| Role | Played by | Model | Used when |
|---|---|---|---|
| Lead | main session or `team-lead` agent | Declared (sonnet); per appetite, `guardrails` §5 | Every epic session. Never a subagent: it is the only one that talks to the developer |
| Architect | `system-architect` agent | Declared (sonnet) | Shaping session |
| Planner | `epic-planner` agent | Declared (fable) | Shaping only (an `epic-planner` session) |
| Builder | `implementer` agent | Declared (sonnet) | Every task (or a bundle of small-marked tasks), every accepted fix, every spike |
| Reviewer | `code-reviewer` agent, one per run of the appetite's review set (a lens or a lens group) | A single-lens run is `reviewer-single`, the agent's declared model; a run with `design` or a group is `reviewer-merged`, so the lead passes that role's model when it spawns it; `correctness` or `security` alone is `reviewer-single` (`guardrails/assets/role-inventory.json`) | Every stage, scaled by appetite |
| Checker | `verifier` agent | Declared (from the inventory) | Once per stage, where the appetite's set has one ([`epic-delivery.workflow.json`](../assets/workflows/epic-delivery.workflow.json)) |
| Adversarial tester | `implementer` with the tester brief | Declared (sonnet) | Opt-in, on its condition ([`stage-loop.md`](stage-loop.md), Prepare); from LARGE up right after the riskiest task |
| UX designer | A general-purpose subagent with `product-discovery`, its prototype loop only, on an approved seed; a gap or a new screen goes to the lead as a question | `reviewer-merged` (inventory) | Screens in scope, any size (the UX review lens runs where the appetite's review set has `ux`, when screens changed) |

The UX designer is the one general-purpose role; its model is the inventory's `reviewer-merged`
(judgement work). Every model comes from `guardrails/assets/role-inventory.json` (`guardrails` §5).

The tester tries to break the behaviour and leaves tests in the suite. The checker reads the stage
against the briefs and the decisions and leaves only a verdict; it never wrote the tests it judges
and never built or tested the stage.

## A fault that stops delegation

When a fault stops every delegation, such as an expired login, the lead stops the run. It tells the
person once what failed and what they must do, and does not repeat the same report in later turns.
Example: two spawns in a row fail because the login has expired; the lead stops, names the fault and
the command that renews the login, and spawns nothing until the person answers.

## What every brief names

1. The change id and the task (or the stage, for reviewer and checker).
2. The files in scope, as paths.
3. The decisions already made: `DEC-n`, the ADR, the spec scenario, the use case.
4. What is out of scope.
5. **Standing rules**: rules reach a subagent whose role has an activity at its start (`rules-first`);
   for other agents, and for a task of another activity or context, the lead pastes `rules.py load --brief`;
   subagents never run `load`; the project's own list and its narrow checks, task gate, full gates, docs
   gate and code-intelligence tools, all from the *Checks* block in its `AGENTS.md` (no GitNexus
   tool for a builder or reviewer: the lead pastes at most ten impact lines per task); the testing
   checklist (`cosmic-python` `references/testing-checklist.md`); and the dependency rule
   ([`dependencies.md`](dependencies.md)): never work around our library. A project that names no
   task gate or full gates leaves this item unwritable: the lead takes the project's evident checks
   (its test runner plus lint) as a `D-n`, without asking, and the developer may name others in the
   project's `AGENTS.md` later.
6. **Tools**, for every role: code is read with Read (a range), Grep and Serena, not `sed -n`,
   `cat` or `grep -A | head` chains through Bash; the card's *Edits* line, word for word; Bash
   runs tests, checks and git, one purpose per call. A sandbox bypass names the commands it covers
   (`uv run pytest <file>`, `git commit`), never "commands need the sandbox disabled".
7. **The report expected**, the last line of every brief: the base report, its purpose extension
   (for a builder the *implementing* fields of `guardrails` `references/subagent-reports.md`, plus
   **Upstream findings**: every bug, gap or awkwardness met in any library, each marked *ours* or
   *external*, with a reproduction, or "none"; the lead routes them per the dependency rule), and
   the line cap, `subagent_report_max_lines` of `session-thresholds.json`. A builder's gate runs
   through `quiet-gate.sh <log> <cmd>`; its report holds the verdict line
   (`PASS|FAIL <cmd> @<sha7> log:<log>`) in place of the gate's command, exit code and counts, never
   pasted output.
   For the tester, a reviewer and the checker, the report ends in **the result line** (its one
   definition), written with `accepted=-`:

   ```text
   result: stage=<s> role=tester tests=<n> failed-first=<n> findings=<n> accepted=<n|->
   result: stage=<s> role=reviewer lens=<correctness|design|security> findings=<n> accepted=<n|-> [critical=<n>]
   result: stage=<s> role=checker verdict=<pass|fail> findings=<n> accepted=<n|->
   result: stage=<s> role=late source=<checker|tester|ci|after-merge> lens=<correctness|design|security> findings=<n> accepted=<n>
   ```

   A grouped run writes one reviewer line per lens id. The lead writes each line again with
   `accepted=<n>` under `Results` in the PR body. A report
   without it is incomplete: the lead returns it and re-runs nothing. `critical=<n>` is the
   accepted Criticals; when it is absent, `accepted` is read as Criticals, and the lead writes it
   when the developer chose to fix every finding. Only the lead writes `role=late`, for a Critical
   accepted from anything but a reviewer run of its stage, its lens named from the region the
   finding belongs to. The lines may also stand, outside code fences, in a change's
   `evidence/review-cost.md` or `evidence/acceptance.md`.

   **The mark** (its one definition) says which change, phase and stage the session is in:

   ```text
   mark: change=<id> phase=<shape|plan|deliver> stage=<n|-> [risk=recorded]
   ```

   The optional ` risk=recorded` (one space, lowercase) closes the line; the lead writes it when a
   PLAN `RISK-` row names the stage or its files, or a `D-n` from Prepare records a risk, and it
   holds for that stage only.

   The lead writes it as a whole line in its own message (not in a fence, not in a tool input) at the
   start of each stage and, in a session carried on from a hand-over note, before its first brief. It
   repeats the line in the turn's last message when that turn dispatches a worker, because the
   navigator reads only the last message. Archive and release write none.

Tools for each activity, and their fallbacks: the table in `guardrails` (`references/activity-tools.md`).

## Builder

> Built from [the builder card](../assets/templates/builder-brief.md). **Scratch:**
> `<scratchpad>/<task-id>/`.

The card owns the goal, reads, decisions, scope, gate, worktree path, rules, impact, edits, tools,
principles, the fixer line and the report line; this page does not repeat them. The brief carries the
card's *Edits* line word for word, and never a blanket "commands need the sandbox disabled": that
sends every step, file writes included, through Bash.

**Bundle.** A brief may carry a list of consecutive tasks marked `· small <n>` in `tasks.md`, while
the sum of `n` stays within `small_stage.max_added_lines` of the workflow file; the riskiest task and
any unmarked task keep their own brief. The builder works the tasks in order, test-first, and its
report has one section per task (the base report fields each); the lead commits one commit per task.

**Scenarios.** The brief names the scenarios the PLAN lists for the task. The builder adds them to the
`.feature` file, with their step definitions, and never changes an existing scenario: one that no
longer fits is a spec divergence in its report, for the lead to settle.

**Worktrees.** The lead makes each parallel builder's task branch and child worktree (outside the
sandbox) where and as `meaningfy-git-workflow` says (`references/branch-lifecycle.md`, *Location
and names*, *Task branches and their PR*), in a folder its session can edit, or a folder the
session was started with (`--add-dir`, `permissions.additionalDirectories`). A worktree outside the
session's folders refuses `Edit`, and the builder falls back to shell edits. Never the Agent tool's
`isolation: worktree`, which bases on the remote default branch. The brief names the task branch,
the worktree's path, the base commit and the PR into the EPIC's branch that the lead merges. The builder runs
`git rev-parse HEAD` there first and, if it is not the named commit, stops and reports. Builder and
lead use the sandbox bypass only for commands that write `.git` or the environment (`git commit`,
`uv sync`). Parallel sessions each started in their own worktree need none of this; the lead of a
long session with parallel builders works in its own worktree from the start, so another session
cannot take its checkout. While other sessions share the repository, nobody reads, edits or runs
in the main checkout. The brief gives the worktree's absolute path for every read and edit, and
for Serena too (its project activated on that path): a relative path or a Serena project rooted
elsewhere edits the main checkout or another worktree.

**Edits.** Beyond the card's line: Makefiles one recipe at a time, never `sed -i`, an inline
`python`/`node` write, a `cat`/`tee` heredoc or a `git checkout`/`git restore` of a file; the
`no-shell-edits` mod denies them. If `Edit` is refused, the builder stops and reports. For the same mechanical
edit at many sites, the builder may write a script that only prints the edits
(`file:line old → new`); the lead reviews that list before the builder applies it, and the builder
reads every changed site back.

**Parallel builders** (spawned in one message, per [`stage-loop.md`](stage-loop.md), step 3) each get a scratch directory, `<scratchpad>/<task-id>/`, and never run a
script from another builder's directory. They never kill processes by pattern, never use
`git stash` (the stack is shared by all worktrees) and never start a second background run.
In a shared worktree a red check on a file outside the builder's scope is reported, not fixed, and
does not block its report.

A **fixer** is a builder whose task is a set of accepted findings, named by their `design.md`
decision; every accepted finding goes to a fixer brief, however small. Its brief is the card,
whose *Fixer only* line is the bound and the one pass.

A **spike** is a builder whose task is one question; it ends with yes or no and the
evidence in `evidence/spike-<topic>.md`, and its code is not kept.

## Adversarial tester

> **Goal:** break stage `<s>` of `<id>` as the adversary of `test-strategy` (`ROB`, `RSK`): edge
> cases, bad input, failures, limits. Tests only, never production code. **Method:** one property
> per invariant in the PLAN's `## Invariants`, or per error-matrix row if none;
> name the test and assert that already proves it, else write one (checklist rules 10 and
> 22), run with `--hypothesis-profile=tester`, and report it per invariant: a row with the `INV-` id and its proving test, existing or
> new. Nothing is sorted or deleted afterwards: every test written stays. Where a second
> implementation exists, compare the two on small generated inputs and reduce each disagreement
> (`test-strategy` `references/check-scope.md`). No Python changed: say so and report edge cases tried by hand. **Read:** the stage's tasks, scenarios
> and diff range (run right after the riskiest task: that task's diff only). **Standing rules:** as
> for the builder. **On a security surface:** the security checklist of the `security` lens's
> region in `meaningfy-code-review`, and the attacks written as tests. **Report:** base report + a row per invariant (`INV-` id, proving test existing or new) and per property and test added: what it attacks
> (or "none" and why), the test (new or existing), the method, failed on its first run (docstring
> "found <defect id>" or "probe of <decision id>") + each failing test with what it shows +
> Upstream findings, the result line, at most `<subagent_report_max_lines>` lines.
> **Mutation** (`test-suite-care` `references/measuring.md`): only `tier = "critical"` (no profile = Standard), `mutation` not `off`, after the riskiest task (MEDIUM: if a `D-n` asks):
> `make mutate-changed BASE=<base> HEAD=<head>` (brief's range ends). Report the stderr line as printed or `mutation: no, <reason>` (a condition or `make` fails); if undecided, untested, or
> 0 killed and 0 survived, say why. A row per survivor: `<file:line> <mutant>: killed <test>`|`equivalent: <reason>`|`open`; over cap: lead's `.gates/<stage>-mutation.txt`: path, 3 counts, open rows.
> **Optional, Critical tier only:** `make beartype-tests` (runtime types). A violation becomes a test; a tool error is one report line; it never blocks.

A failing test is a finding: the lead decides it in step 4, under the floor. A failure in our library becomes an
upstream issue, not a fix here. A report on a Python stage without its property rows is incomplete: the lead returns it and re-runs nothing. For mutation, the lead reads the rows file and returns a report with a missing row, ending or reason.

## Reviewer

> **Goal:** review stage `<s>` of `<id>` through lens `<correctness|design|security>`, or the
> group the brief names. Read-only. **Read:** the diff range,
> `design.md`, the ADRs the stage touches, the stage's gate report. Do not re-run the suite: a
> missing or red gate run is a finding. **Skip list:** what the project's static checks already
> enforce (lint, types, formatting, architecture), taken from its *Checks* block; the reviewer
> does not report it. **Report:** findings by priority per
> `meaningfy-code-review`, any workaround of our library as a finding, and the result line, at
> most `<subagent_report_max_lines>` lines.

The brief names the appetite and the lenses each reviewer covers, as the workflow file's set says
(`SKILL.md`, *Review sets*), and a recorded risk as a focus. A run with `design` or a group is
the `reviewer-merged` role: the lead passes the model the inventory names for it
(`guardrails/assets/role-inventory.json`); `correctness` or `security` alone is `reviewer-single`,
the agent's declared model. For the epic-end set the brief lists the input of the stage loop
(Challenge). Under the option **fix every finding** the brief says the report cap is lifted. The
lenses are owned by `meaningfy-code-review`.

## Checker

> **Goal:** check stage `<s>` of `<id>`. Read-only. You did not build, test or review it. **Read:**
> the briefs of the stage, `design.md` (decisions incl. accepted findings), the spec scenarios, the
> diff range. **Check:** per `stage-check`. **Report:** base report + the verdict per item and the
> result line, at most `<subagent_report_max_lines>` lines.

The agent is `verifier`; the role token, the result line `role=checker` and the matrix key stay `checker`.
Read `stage-check` when you brief the checker: it adds what the checker verifies and how it reports.
The checker is the stage's four-eyes pass, and the cold reader too when the stage changed no how-to
or tutorial page; when it did, the lead also dispatches a cold reader per `technical-writing`, a
separate fresh agent given only the page.
