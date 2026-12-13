# EPIC: Agents do the right thing (agent runtime)

> **Golden thread.** Parents: the living specs `activity-tools`, `subagent-dispatch`,
> `rules-first-routing`, `catalogue-governance`, `distribution`, `catalogue-architecture`,
> `epic-delivery` and `drift-detection` (all modified). Sources: issues #445, #447, #448, #327,
> #446, #449 and #441. Shaped from the owner's answers of 2026-12-11 in
> [`inputs/qa.md`](inputs/qa.md) (seeds in [`inputs/seed.md`](inputs/seed.md)).
> Siblings: `workflow-engine`, whose engine stage 4 builds on; `delivery-economy`, which reads the
> inventory this EPIC produces.

## Re-shape log

- **2026-12-13, re-plan (owner: "yes, re-plan AR and DE now").** Stages may not wait for another
  EPIC's stages (`flow-delivery`). This EPIC closes after task 4.4; the spawn, bypass and kill rules
  in the engine (tasks 4.5 to 4.10, the deny switch) move to the EPIC `role-rules`, which starts
  after `workflow-engine` is archived. `delivery-economy`'s test control (now `test-control`) waits
  for `role-rules`, not for this EPIC.

### 2026-12-12: the text of stage 1 is removed

The owner approved the clean-up. Everything the second re-shape below had moved or superseded is cut
from this file; its full text is in git at `a2373a3`. No decision changes. Every id keeps its number,
and a removed one keeps a line that says where it went. Where an entry below says "kept below", read
"kept until 2026-12-12".

### 2026-12-11 (second): stage 1 moves out to the EPIC `workflow-engine`

A deliberate, logged re-shape. The owner answered Q-30 with option (b), split now: "better to move
out into a new epic refactoring of the navigator into a solid workflow system" (verbatim in
`../workflow-engine/inputs/seed.md`).

- **Moved, superseded here by `workflow-engine`:** stage 1 of the Solution outline, DEC-19 to DEC-24
  and DEC-26 (re-numbered there DEC-1 to DEC-6 and DEC-10), RISK-8 to RISK-11 (there RISK-1 to
  RISK-4), Q-28, Q-29 and Q-31, the first proof assertion and the first two lines of What Changes.
  They are kept below as written; where they and `workflow-engine` differ, `workflow-engine` wins.
- **Stays here:** stages 2 to 4 (numbers kept so the citations hold), DEC-1 to DEC-18, DEC-25.
- **Changed:** DEC-1's "stage 1 merges first" now reads: `workflow-engine` lands before stage 4,
  which builds on it (DEC-25); stages 2 and 3 do not wait for it (Q-32, confirmed by the owner
  2026-12-11). The appetite is re-sized to LARGE by the owner on 2026-12-12 (DEC-27, below).

### 2026-12-11: stage 1 changes from "retire the navigator" to "workflow engine: keep, enforce, harden"

A deliberate, logged re-shape (epic-planning, "When the bet itself is wrong"), not a silent edit. The
owner's words are in [`inputs/qa.md`](inputs/qa.md), round 3; the engine comparison seed is
[`research-engines.md`](../workflow-engine/inputs/research-engines.md) (moved to `workflow-engine`).

- **What changed.** The bet "the navigator observes and does not help, retire it" is wrong in part:
  the owner does not use the display (it is not visible in Orca) but senses the agents follow the
  workflow, and wants that kept, enforced and hardened. The display goes; the engine, the 11 workflow
  files, the 3 specs and the review sets stay.
- **Superseded, kept below as written and marked:** DEC-2, DEC-3 (the band and warning part; its
  `mark:` and `fixer_max_red_runs` part stands), DEC-4, DEC-5, RISK-3, the stage 1 text of the Solution
  outline, the first proof assertion and the stage 1 line of What Changes. The round-2 answer that
  the review sets move into `stage-loop.md` is superseded: they stay in the workflow file
  (DEC-19).
- **Added:** DEC-19 to DEC-25, RISK-8 to RISK-11, and the re-written stage 1 below.
- **Unchanged:** stages 2 to 4, DEC-1, DEC-6 to DEC-13, DEC-15; DEC-14, DEC-16 and DEC-17 stand, but
  their hooks are built on the engine, not as plain hooks (DEC-25).

## Appetite

**LARGE** (owner, 2026-12-12, DEC-27; it was VERY LARGE until stage 1 moved to the EPIC
`workflow-engine`, see DEC-26 and the second re-shape). Three stages remain (2 to 4, numbers kept).
They are several related capabilities (triggers, one role inventory, enforcement for subagents)
with existing artifacts migrating: many skills, agents, mods and tests, but no bundle removed and
no engine rework. Tuning, test economy and CI policy are out (No-gos). If the answers to the open
points below grow it, split it into two EPICs (triggers; inventory and enforcement) rather than let
it grow.

## Why

The catalogue's agents often do not do what the method says. In one week of use: half the skills
never ran and many showed in the listing by name only; the superpowers start-up hook pushed skill
loading on plain questions; the Opus main thread carried 70 % of the cost and 36 % of subagent
calls ran on Opus; builders edited files through shell scripts; subagents got rules only when the
lead pasted them, and guard hooks missed `bash -c` and `timeout` wrappers. Now, because `delivery-economy`
needs a role inventory for its builder briefs and hooks, and the owner ordered the highest impact first.

## Solution outline

Three stages, numbered 2 to 4 so that earlier citations hold. The outcome of each, not its design.

1. Moved to the EPIC `workflow-engine`.
2. **Triggers.** Every skill meant to fire keeps its description in the listing, `rule-steward` runs
   without anyone remembering it, and the superpowers start-up hook is gone. A spike measures the
   listing budget first (DEC-7); skills get a type and a size cap from that number (DEC-8); procedure
   skills stop competing in the listing; a schedule and a nudge reach `rule-steward` (DEC-9); the three
   superpowers disciplines are replaced by thin Meaningfy wrappers (DEC-10).
3. **One inventory per role.** One data file says, per role, the tools allowed and denied, the
   fallback, the model and the effort, the command patterns to deny and the commands that may use the
   sandbox bypass. It replaces `model-matrix.json`; the tool and model tables are rendered from it;
   a lint holds each skillery agent to its row; the routing names Serena, not the LSP (DEC-12, DEC-13,
   DEC-15).
4. **Enforcement for subagents.** The engine's strict rules read the inventory (DEC-25). A spawn without a named agent or model,
   and a sandbox bypass outside a row's command families, warn first and deny after a measured
   period (DEC-14). Wrapper-matching and `pkill`/`killall` guards protect builders (DEC-17). Rules
   reach a subagent without the lead pasting them, if Claude Code allows it (DEC-16). One audit
   script measures it (DEC-18).

### Issues closed per stage

| Stage | Closes | Partly | Delivered by |
|---|---|---|---|
| 2 | #445, #447, #448 | | PR #458 |
| 3 | #449, #446 (model and effort columns, effort in agents) | #327 items 1, 2, 7 | PR #462 |
| 4 | #441 (its per-repository lane list goes to `delivery-economy`, DEC-17) | #327 items 3, 4, 6; #446 items 1, 4, 5 (spawn rule, cost report) | PR #472 (tasks 4.1 to 4.4) |

#327 closes when stages 3 and 4 are delivered. #367 and #360 stay with `delivery-economy`.

**As delivered (close, 2026-12-13).** #447, #448 and #449 are met. #445 is not: proof 2 fails with
superpowers on (`evidence/acceptance.md`); the owner moved the further cut to a follow-up EPIC. #441
is met for wrapped polls and rules at a subagent's start; its `pkill -f` guard, the spawn rule of
#446 and #327 items 3 and 4 go to the EPIC `role-rules`, so #441, #446 and #327 stay open. Every issue
stays open until the owner closes it; `role-rules` task 4.9 drafts the closing notes.

## Key decisions

- **DEC-1** *(as changed by the re-shapes)*: Order. `workflow-engine` merges before stage 4; stages 2
  and 3 do not wait for it (Q-32). Stage 3 precedes stage 4. `delivery-economy`'s stages 1 and 2 run
  alongside; its stage 3 waits until stages 2 to 4 here have merged (its DEC-3). Reason: stage 4 needs
  the engine and the inventory, and `delivery-economy` needs the roles.
- **DEC-2** *(superseded by DEC-25)*: the navigator's guards as plain hooks.
- **DEC-3** *(what stands)*: The `mark:` line stays as a plain convention (the retrospective reads
  it); `fixer_max_red_runs` stays as a rule the lead states in the brief. The rest went with stage 1;
  the review sets stay in the `reviews` block of `epic-delivery.workflow.json`.
- **DEC-4**, **DEC-5** *(superseded; `workflow-engine` DEC-1 and DEC-5)*: removing the navigator.
- **DEC-6**: #445 moves here from `evaluate-catalogue` (logged there on 2026-12-11). Batch A there
  then covers only what stays over its cap, and measures. Reason: invisible skills are a run-time
  defect, and measuring before this fix wastes spend. Rejected: keeping #445 in batch A.
- **DEC-7**: The first task of stage 2 is a spike measuring the listing budget (the issue only
  assumes it); the description caps are set from the measured number. Rejected: setting 250
  characters from the issue.
- **DEC-8**: Skill type (`entry`, `reference`, `procedure`) is a linted entry in the `metadata`
  facets; procedure skills (`rule-steward`, `vault-daily`, `session-retrospective`) carry
  `disable-model-invocation: true`. Rejected: a new top-level frontmatter field.
- **DEC-9**: `rule-steward` is reached by a documented schedule definition the owner enables plus a
  one-line nudge from `rulebook load` when the last report is over 7 days old; `session-retrospective`
  gets the same nudge after an archive. Rejected: schedule only; nudge only.
- **DEC-10**: The superpowers disciplines used (TDD, systematic debugging, verification before
  completion) become thin Meaningfy wrappers in meaningfy-core, after a licence check; superpowers
  leaves the recommended install; `brainstorming` is replaced by `epic-planning`'s elicitation.
  Rejected: keeping superpowers and documenting the override.
- **DEC-11**: This EPIC and `orchestrate-external-skills` reconcile at delivery: the second to land
  reconciles the dependency register and the listing-budget count. Rejected: one waiting for the other.
- **DEC-12**: One data file, keyed on role, replaces `model-matrix.json`; each agent names its role;
  spawns outside our agents (`general-purpose`, `Explore`, forks) get rows; a lint holds skillery's
  own agents to their rows. Rejected: a second file beside the matrix; linting project agents.
- **DEC-13**: The matrix's models stay as the starting values and effort is added per role; models
  are not tuned here. Rejected: re-tuning now.
- **DEC-14**: The spawn-model rule (a spawn names a skillery agent or passes `model`; a fork only with
  a stated reason) and the sandbox-bypass gate warn first and switch to deny after one delivered
  EPIC in which their warnings stayed below 5 % of spawns (owner, round 2, 2026-12-11). Reason: a wrong deny stops a builder mid-stage. Rejected: deny at once.
  *Scope, 2026-12-12:* warn first covers only these new rules. The existing spawn rule (over-spawn,
  an explicit model above the caller's) moves to the command hook as a denial in `workflow-engine`
  (its DEC-13); stage 4 extends that hook and adds no second spawn hook.
- **DEC-15**: `implementer` and `code-reviewer` get Serena diagnostics; `project-setup` scaffolds
  `[tool.pyright]`; the routing names Serena; `serena_repl` is fixed or marked unverified. The global
  routing file is the owner's to edit. Rejected: checking Serena names against the installed server.
- **DEC-16**: A spike decides whether a `SubagentStart` hook can inject the activity's rules into a
  subagent. If yes, it lives in the `rules-first` mod; if not, a check fails a brief that lacks them.
  Rejected: subagents running `rules.py load` themselves.
- **DEC-17**: This EPIC owns the mechanism and the generic guards (wrapper-matching in
  `no-poll-loops`, `pkill -f`, `killall`). `delivery-economy` owns the per-repository lane lists and
  the test queue (#360, #367) and adds rows to the same file without changing its schema except by a
  logged change here.
- **DEC-18**: One transcript audit script (writes by Bash against Edit or Serena, bypasses, model,
  rules in the brief per agent type) lives in `session-retrospective`; `rule-steward` calls it.

- **DEC-19** to **DEC-24** *(moved)*: `workflow-engine` DEC-1 to DEC-6, in the same order.
- **DEC-25**: Stages 3 and 4 build on the engine: the spawn-model rule, the sandbox-bypass gate, the
  archive guard (CHK-137), wrapper-matching, `pkill`/`killall` and subagent-rule injection are strict
  rules of the engine, reading the inventory, not new plain hooks (this revises the plain-hook
  wording of DEC-2, DEC-14, DEC-16 and DEC-17; their decisions otherwise stand, DEC-14's warn first
  included). If `workflow-engine` ends in "replace" (its DEC-4), stages 3 and 4 move to the replacement.
- **DEC-26** *(superseded by DEC-27; its cut rule is `workflow-engine` DEC-10)*: appetite VERY LARGE.
- **DEC-27** *(owner, 2026-12-12)*: Appetite is LARGE, no longer VERY LARGE, because stage 1 (the
  navigator and workflow engine work) moved to the EPIC `workflow-engine` and the three stages left
  no longer cut across the method. No scope, stage or other decision changes. Consequences, read
  from `epic-planning` and `epic-delivery`: none to the question-round cap (four at LARGE and
  above), the PLAN attack and gate run 1 by subagent, the mandatory acceptance demo or the review
  set (LARGE and VERY LARGE share them). Rejected: staying VERY LARGE (DEC-26).

## Risks

- **RISK-1**: The listing budget is not what the issue assumes. Mitigate: the spike (DEC-7).
- **RISK-2**: A deny hook blocks legitimate work. Mitigate: warn first (DEC-14).
- **RISK-3** *(superseded)*: removing the bundle; it stays.
- **RISK-4**: `SubagentStart` cannot inject text. Mitigate: the spike and the fallback check (DEC-16).
- **RISK-5**: Licence or version drift of the superpowers wrappers. Accept; cite the upstream version.
- **RISK-6**: `evaluate-catalogue` and `orchestrate-external-skills` change the same descriptions.
  Mitigate: DEC-6, DEC-11.
- **RISK-7**: One data file drives every guard; a broken file disables them. Mitigate: a lint on the
  file and a test that the hooks fail closed.
- **RISK-8** to **RISK-11** *(moved)*: `workflow-engine` RISK-1 to RISK-4.

## Rabbit-holes

- The listing budget and `SubagentStart` are unknown until their spikes; no design depends on a
  guess. If a spike answers "no", take the stated fallback, do not invent a workaround.
- Rewriting descriptions for quality is `evaluate-catalogue`'s; here only the cap and the type.
- Tuning the model per role from cost data; the first report only exposes it.
- Changing the engine itself: it hosts the strict rules (DEC-25); a change it needs goes to
  `workflow-engine`.
- Checking tool names against the installed Serena (a local-only check; declined).

## No-gos

- No tuning of models beyond the matrix's values.
- No edit of the global routing file (`~/.claude/CLAUDE.md`); the EPIC lists the lines the owner changes.
- No work on test control, review economy, CI or merge policy: #360, #363, #366, #367, #391, #392,
  #395, #407, #411, #412, #424, #434, #385, #451 are `delivery-economy`'s.
- No lint of project agents; no new bundle.
- No removal of the engine, the workflow files or the review sets (`workflow-engine` DEC-1).
- No deny hook switched on without a measured warn period.
- No description rewrite beyond the cap.

## What the EPIC must prove

1. Moved to `workflow-engine`.
2. Entry skills keep their description in the listing, measured before and after.
3. A due `rule-steward` produces the nudge or the schedule fires.
4. An agent whose tools break its role's row fails `make lint`.
5. A wrapped poll loop and `pkill -f` are stopped in a builder.
6. A subagent starts with its activity's rules without the lead pasting them, or a brief without
   them fails the check.
7. The cost-by-model report shows no Opus subagent outside roles that name Opus.

Edges: a project agent with no role; an unattended run with no lead. Gherkin for `implementer` and `code-reviewer`, one scenario each for
the lint, the hooks and the nudge.

## Open (assumptions for the PLAN)

- The type of `vault-planning` and `rule-learner` (decided by the stage 2 spike).
- From `evidence-scope` (2026-12-12), for the PLAN to take or refuse: the "verification before
  completion" wrapper (DEC-10) cites `test-strategy`'s `check-scope.md` and does not restate it; the
  audit (DEC-18) may count `Substituted:` lines. A fault that stops delegation, such as an expired
  login, stops the run and goes to the person once: in the source paper it was reported in every turn
  for twelve days. A fact about the environment goes to the standing instruction file at its first use.

Settled in round 2 (owner, 2026-12-11): the warn-to-deny threshold (DEC-14).

---

## What Changes

- Skill `type` metadata and a listing-budget lint; procedure skills hidden from model invocation.
- A schedule definition and nudges for `rule-steward` and `session-retrospective`.
- Thin TDD, debugging and verification wrappers in meaningfy-core; recommended install updated.
- One role inventory replacing `model-matrix.json`; rendered tables; agent lint; effort per agent.
- Hooks: wrapper-matching in `no-poll-loops`; rules given to subagents at `SubagentStart` by
  `rules-first`; one audit script (`agent_audit.py listing` and `agents`).
- `project-setup` scaffolds `[tool.pyright]`.
- **Not delivered here** (re-plan of 2026-12-13): the spawn-model rule, the sandbox-bypass gate, the
  `pkill`/`killall` guard and the repository's inventory file, with the `fork-reason:` line, go to
  the EPIC `role-rules` with their spec deltas; the further cut of descriptions (proof 2 with
  superpowers on) goes to a follow-up EPIC. No archive guard was built: stage 1 moved to
  `workflow-engine`.

## Capabilities

### New Capabilities
- `role-inventory`: one data file per role of tools, models, effort and guard patterns, its lint,
  its rendered tables, the role lookup and the audit.
- `skill-listing-budget`: skill types, description caps and the lint that keeps entry skills visible.

### Modified Capabilities
- `activity-tools`, `subagent-dispatch`, `rules-first-routing`, `catalogue-governance`,
  `distribution`, `epic-delivery` and `vault-planning`. `catalogue-architecture` and
  `drift-detection` were not changed: the strict rules of stage 4 went to `role-rules`.

## Impact

`mods/no-poll-loops`, `mods/rules-first` (`mods/navigator`: one comment, task 3.6); `bundles.yaml`,
`hooks.yaml`, `tools/repo_lint`, `tools/bundle_gen`, `tools/skill_inventory.py`; about 12 skills;
17 agents' frontmatter; `skills/guardrails/assets`; `skills/project-setup`; tests and
`tests/features/`; `CHANGELOG.md`, `VERSION`, README and docs under `docs/environment` and
`docs/development`.
