# EPIC: Agents do the right thing (agent runtime)

> **Golden thread.** Parents: the living specs `activity-tools`, `subagent-dispatch`,
> `rules-first-routing`, `catalogue-governance`, `distribution`, `catalogue-architecture` and
> `epic-delivery`, `session-navigation`, `workflow-definitions` and `drift-detection` (all modified;
> the three navigator specs were to be removed until the re-shape of 2026-12-11). Sources: issues #445, #447, #448, #327, #446, #449 and #441. Shaped from the owner's
> answers of 2026-12-11 in [`inputs/qa.md`](inputs/qa.md) (seeds in [`inputs/seed.md`](inputs/seed.md)).
> Sibling: `delivery-economy` (parallel shaping), which reads the inventory this EPIC produces.

## Re-shape log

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
lead pasted them, and guard hooks missed `bash -c` and `timeout` wrappers. Meanwhile the
navigator engine warns and, by default, never blocks, and its display is unseen in the owner's client
(re-shape 2026-12-11). Now, because `delivery-economy`
needs a role inventory for its builder briefs and hooks, and the owner ordered the highest impact first.

## Solution outline

Four stages. The outcome of each, not its design.

1. *Moved to the EPIC `workflow-engine` (second re-shape, 2026-12-11); the text below is kept for
   the record.* **Workflow engine: keep, enforce, harden** (re-shaped 2026-12-11, DEC-19 to DEC-26). The navigator
   engine (state, gates, the 11 workflow files, drift, the review sets, the 3 specs) stays, its status
   line and band go, and a small progress report is shown after important phases, steps and gates:
   an inline HTML card in Orca, a text line elsewhere (DEC-20). Strict mode is the default (DEC-21).
   The stage opens with a proof that the engine runs in Orca and a comparison with similar engines
   (DEC-22); it hardens ours from the confirmed gaps, or recommends a named replacement, and ends in
   that decision. The core is kept free of skillery names so it can be extracted later, which is not
   now (DEC-24). A MAJOR version closes the stage (DEC-23). It still merges first (DEC-1).

   ~~**Retire the navigator.** The `meaningfy-navigator` bundle and its mod, the 11 workflow files, the
   lint and bundle-generation code that reads them, their tests, feature and docs, and the three
   navigator specs go. The navigator text in the skills is re-homed or dropped (DEC-3), including
   `epic-delivery` `stage-loop.md` lines 112-113. Its spawn and archive guards live on as plain
   hooks in stage 4 (DEC-2). Released as a MAJOR version (DEC-4); this stage merges first (DEC-1).~~
   *Superseded 2026-12-11; kept for the record.*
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

| Stage | Closes | Partly |
|---|---|---|
| 1 | none (the stage is the owner's decision; no issue exists for it; CHK-137, CHK-141 and CHK-142 stay with the engine) | |
| 2 | #445, #447, #448 | |
| 3 | #449, #446 (model and effort columns, effort in agents) | #327 items 1, 2, 7 |
| 4 | #441 (its per-repository lane list goes to `delivery-economy`, DEC-17) | #327 items 3, 4, 6; #446 items 1, 4, 5 (spawn rule, cost report) |

#327 closes when stages 3 and 4 are delivered. #367 and #360 stay with `delivery-economy`.

## Key decisions

- **DEC-1**: Order. Stage 1 merges first. Stages 1 and 2 are independent and may overlap. Stage 3
  precedes stage 4. `delivery-economy` runs alongside stages 2 to 4 and starts on a draft schema
  (owner, round 2, 2026-12-11). Reason: stage 4 needs stage 3, and `delivery-economy` needs the roles. Rejected:
  building the inventory before the bundle goes. *(Read with the re-shape log and
  `delivery-economy` DEC-3, 2026-12-11: its stages 1 and 2 run alongside; its stage 3 waits until
  stages 2 to 4 here have merged.)*
- **DEC-2** *(SUPERSEDED 2026-12-11 by DEC-19, DEC-25)*: The navigator's spawn guard and archive check (CHK-137) move into stage 4 as plain
  hooks; the commit guard, reminder, band, phase-gate warnings, workflow files, CHK-141 and CHK-142
  are dropped. Reason: the spawn rule is #446's rule and the archive check protects the spine; the
  rest duplicates `epic-delivery` and needs the workflow files. Rejected: moving all four; moving
  only spawn.
- **DEC-3** *(PARTLY SUPERSEDED 2026-12-11: the band, warning text, re-homing of navigator text and
  the move of the review sets into `stage-loop.md` (round 2) are superseded by DEC-19 and DEC-20: the
  review sets stay in the `reviews` block of `epic-delivery.workflow.json`; the `mark:` and
  `fixer_max_red_runs` part stands; the text of `stage-loop.md` lines 112-113 is re-written for the
  engine and the progress report, not removed)*:
  The `mark:` line stays as a plain convention (the retrospective reads it);
  `fixer_max_red_runs` stays as a rule the lead states in the brief; the band and warning text go.
  This EPIC owns re-homing the navigator text in `epic-delivery`, including the review sets of
  `epic-delivery.workflow.json`'s `reviews` block, which move unchanged into `epic-delivery`'s own
  text (`stage-loop.md`), where `code-reviewer` reads them (owner, round 2, 2026-12-11);
  `delivery-economy` then changes the sets there. Rejected: deleting the mark too; a separate data
  file for the review sets.
- **DEC-4** *(SUPERSEDED 2026-12-11 by DEC-23)*: A MAJOR version at the end of stage 1, with a CHANGELOG note telling installers to
  uninstall `meaningfy-navigator`; no deprecation cycle (safe: the owner is its only installer, round
  2, 2026-12-11). Reason: removing a bundle breaks installers,
  and an early MAJOR keeps the removal apart from the enforcement work. Rejected: a stub and a later
  removal; one release for the whole EPIC.
- **DEC-5** *(SUPERSEDED 2026-12-11 by DEC-19)*: All 11 workflow files, the code that reads them and the requirements of
  `session-navigation`, `workflow-definitions` and `drift-detection` are removed (REMOVED deltas).
  Reason: the phases already live in each skill's method text and a second copy drifts. Rejected:
  keeping them as documentation.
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

*Added by the re-shape of 2026-12-11 (owner's words: `inputs/qa.md`, round 3):*

- **DEC-19**: Keep the engine: `mods/navigator` state, workflow and gate logic, the 11 workflow
  files, the review sets where they are (the `reviews` block of `epic-delivery.workflow.json`), and
  the three living specs `session-navigation`, `workflow-definitions` and `drift-detection`, which
  are MODIFIED, not removed. The `meaningfy-navigator` bundle stays. Reason: the owner senses the
  agents follow the workflow and wants it kept. Rejected: retiring it (DEC-2, DEC-4, DEC-5).
- **DEC-20**: Drop the status line and the band. Replace them by a progress report shown only after
  an important point: a phase transition, a gate passed or failed, a stage end. Form: in Orca (set
  `ORCA_CHAT_SCRATCH_DIR`; skill `orca-native-chat:orca-chat-visuals`) one self-contained inline HTML
  card, a file under 512 KB with a new name each time; elsewhere one compact text line. Content, kept
  small: the change, the phase, stage n of m, tasks done of total, gates passed, failed and open,
  the next step. The engine produces the data; a renderer per client draws it. Rejected: a
  continuous display; a rich dashboard.
- **DEC-21**: Strict mode is the default everywhere. The opt-out is a repository's own workflow
  file naming `"mode": "loose"` and a person's session command; the model is not told the way out
  (Q-28, proposed, owner to confirm). Rejected: no opt-out; loose by a command only.
- **DEC-22**: The stage's first task proves the engine's state and strict checks run in an Orca
  session, then completes `workflow-engine/inputs/research-engines.md` (bergant-workflow, Correctless, Exarchos,
  Contentful skill-kit, forge-editor patterns, pi-workflows) and confirms each gap in our engine.
  Hardening follows the confirmed gaps: state outside the model, explicit transitions, guard
  conditions, fail closed, anti-bypass, per-phase tool limits. The stage ends in a DEC: harden ours,
  or replace it with a named engine, with evidence. Prior: harden ours, unless one is clearly more
  mature.
- **DEC-23**: A MAJOR version (4.0.0) closes stage 1: strict by default can refuse commits and
  archives where the bundle ran loose, and the display is removed. CHANGELOG names both and the
  opt-out. Rejected: a MINOR with a warn-only release first (Q-29, owner to confirm).
- **DEC-24**: The engine core is kept free of skillery-specific names, so it can be extracted
  later. No separate package, repository or bundle now.
- **DEC-25**: Stages 3 and 4 build on the engine: the spawn-model rule, the sandbox-bypass gate, the
  archive guard (CHK-137), wrapper-matching, `pkill`/`killall` and subagent-rule injection are strict
  rules of the engine, reading the inventory, not new plain hooks (this revises the plain-hook
  wording of DEC-2, DEC-14, DEC-16 and DEC-17; their decisions otherwise stand, DEC-14's warn first
  included). If the stage 1 DEC is "replace", stages 3 and 4 move to the replacement.
- **DEC-26** *(SUPERSEDED 2026-12-12 by DEC-27; it had moved with stage 1 to `workflow-engine`
  as its DEC-10 on 2026-12-11)*: Appetite stays VERY LARGE. The deleted retirement work is gone from
  the plan; the hardening is net-new. Cut rule: the hardening takes the confirmed gaps from the
  comparison; a list of more than six confirmed items goes to the owner as a logged re-shape,
  proposing a split into `workflow-engine` and this EPIC (Q-30, owner to confirm). The split
  happened instead (Q-30 answer (b)), so the cut rule no longer applies here.
- **DEC-27** *(owner, 2026-12-12)*: Appetite is LARGE, no longer VERY LARGE, because stage 1 (the
  navigator and workflow engine work) moved to the EPIC `workflow-engine` and the three stages left
  no longer cut across the method. No scope, stage or other decision changes. Consequences, read
  from `epic-planning` and `epic-delivery`: none to the question-round cap (four at LARGE and
  above), the PLAN attack and gate run 1 by subagent, the mandatory acceptance demo or the review
  set (LARGE and VERY LARGE share them). Rejected: staying VERY LARGE (DEC-26).

## Risks

- **RISK-1**: The listing budget is not what the issue assumes. Mitigate: the spike (DEC-7).
- **RISK-2**: A deny hook blocks legitimate work. Mitigate: warn first (DEC-14).
- **RISK-3** *(SUPERSEDED 2026-12-11 by RISK-8; the bundle is no longer removed)*: Removing the
  bundle breaks installers' plugin updates. Mitigate: MAJOR, CHANGELOG
  (DEC-4). The owner is its only installer.
- **RISK-4**: `SubagentStart` cannot inject text. Mitigate: the spike and the fallback check (DEC-16).
- **RISK-5**: Licence or version drift of the superpowers wrappers. Accept; cite the upstream version.
- **RISK-6**: `evaluate-catalogue` and `orchestrate-external-skills` change the same descriptions.
  Mitigate: DEC-6, DEC-11.
- **RISK-7**: One data file drives every guard; a broken file disables them. Mitigate: a lint on the
  file and a test that the hooks fail closed.

*Added 2026-12-11:*

- **RISK-8**: Strict by default refuses a commit or an archive in a repository that ran loose,
  stopping legitimate work. Likelihood medium, impact medium. Mitigate: the opt-out (DEC-21), a
  refusal that names its reason, MAJOR and CHANGELOG (DEC-23); the owner is the only installer.
- **RISK-9**: The engine does not run in the owner's Orca client as assumed (its state and strict
  checks are unverified there), so the owner's sense that the workflow is followed comes from the
  skill text. Likelihood unknown, impact high. Mitigate: the stage's first task proves it (DEC-22);
  if it does not run, the stage says what carries the checks there before hardening anything.
- **RISK-10**: The comparison finds a clearly better engine, so hardening ours is wasted work.
  Likelihood low (none read is more mature). Mitigate: the comparison comes first and the stage ends
  in a harden-or-replace DEC (DEC-22, DEC-25).
- **RISK-11**: A hook cannot draw into an Orca chat reply, so the progress card depends on the model
  rendering it from engine data and may be skipped. Mitigate: prove it in the stage's spike; the
  fallback is the text line. Accept that the report is advisory.

## Rabbit-holes

- The listing budget and `SubagentStart` are unknown until their spikes; no design depends on a
  guess. If a spike answers "no", take the stated fallback, do not invent a workaround.
- Rewriting descriptions for quality is `evaluate-catalogue`'s; here only the cap and the type.
- Tuning the model per role from cost data; the first report only exposes it.
- ~~The hook framework: plain hooks read the file; do not rebuild the navigator's mod machinery.~~
  *Superseded 2026-12-11 (DEC-25): the engine hosts the strict rules.*
- Making the engine reusable: keep the core free of skillery names (DEC-24) and stop there; no
  package, no generic configuration language, no plug-in API.
- A rich display: the progress report is a small card or one line, not a dashboard (DEC-20).
- Chasing every gap other engines show: only gaps confirmed in our engine count (DEC-26).
- Checking tool names against the installed Serena (a local-only check; declined).

## No-gos

- No tuning of models beyond the matrix's values.
- No edit of the global routing file (`~/.claude/CLAUDE.md`); the EPIC lists the lines the owner changes.
- No work on test control, review economy, CI or merge policy: #360, #363, #366, #367, #391, #392,
  #395, #407, #411, #412, #424, #434, #385, #451 are `delivery-economy`'s.
- No lint of project agents; no new bundle.
- No separate package, repository or bundle for the engine; no extraction work now (DEC-24).
- No status line and no band; no continuous display (DEC-20).
- No removal of the engine, the workflow files or the review sets (DEC-19).
- No deny hook switched on without a measured warn period.
- No description rewrite beyond the cap.

## What the EPIC must prove

1. ~~After the navigator is gone `make validate`, the bundle build and a clean install pass and no
   text names it.~~ *Superseded 2026-12-11.* New 1: in an Orca session the engine's state is read and
   a strict check refuses a commit with a missing gate, and the progress report appears after a phase
   transition, a gate result and a stage end, as a card in Orca and a line elsewhere; a strict repo
   cannot be loosened by the model; a broken strict rule denies; the comparison ends in a recorded
   harden-or-replace DEC; `make validate` passes with the display removed. 2. Entry skills keep their description in the listing, measured before and after.
3. A due `rule-steward` produces the nudge or the schedule fires. 4. An agent whose tools break its
role's row fails `make lint`. 5. A wrapped poll loop and `pkill -f` are stopped in a builder.
6. A subagent starts with its activity's rules without the lead pasting them, or a brief without
them fails the check. 7. The cost-by-model report shows no Opus subagent outside roles that name
Opus. Edges: upgrade of a machine with the navigator installed; a project agent with no role; an
unattended run with no lead. Gherkin for `implementer` and `code-reviewer`, one scenario each for
the lint, the hooks and the nudge.

## Open (assumptions for the PLAN)

- The type of `vault-planning` and `rule-learner` (decided by the stage 2 spike).
- Round 4 questions of the re-shape, if unanswered, stand as these assumptions for the developer:
  the opt-out of strict is a repository's own workflow file naming loose plus a person's session
  command, and the model is not told it (Q-28, DEC-21); MAJOR (Q-29, DEC-23); VERY LARGE with the
  six-item cut rule (Q-30, DEC-26; superseded, the appetite is LARGE, DEC-27); the progress report's trigger and content as in DEC-20, rendered by
  the model from engine data (Q-31); stage 3 may start on a draft inventory while the comparison
  runs, stage 4 waits for the engine decision (Q-32).

- From `evidence-scope` (2026-12-12), for the PLAN to take or refuse: the "verification before
  completion" wrapper (DEC-10) cites `test-strategy`'s `check-scope.md` and does not restate it; the
  audit (DEC-18) may count `Substituted:` lines. A fault that stops delegation, such as an expired
  login, stops the run and goes to the person once: in the source paper it was reported in every turn
  for twelve days. A fact about the environment goes to the standing instruction file at its first use.

Settled in round 2 (owner, 2026-12-11): the draft schema (DEC-1), the only installer (DEC-4), the
review sets' home (DEC-3, superseded by DEC-19), the warn-to-deny threshold (DEC-14).

---

## What Changes

- ~~**BREAKING**: the `meaningfy-navigator` bundle and mod are removed; installers uninstall it.~~
  ~~11 workflow files, their lint and bundle code, tests, feature and docs removed; navigator text
  re-homed in `epic-delivery`, `guardrails`, `spec-stewardship` and `test-strategy`.~~
  *Superseded 2026-12-11 by the three lines below.*
- **BREAKING**: strict mode is the default and the status line and band are removed (a MAJOR
  version); the engine, the bundle and the 11 workflow files stay.
- A progress report after phases, gates and stage ends (an Orca card or a text line) replaces the
  display; the engine is hardened from a recorded comparison with similar engines, with
  `workflow-engine/inputs/research-engines.md` as the seed; the navigator text in `epic-delivery` `stage-loop.md`,
  `guardrails`, `spec-stewardship` and `test-strategy` is updated for strict by default and the report.
- Skill `type` metadata and a listing-budget lint; procedure skills hidden from model invocation.
- A schedule definition and nudges for `rule-steward` and `session-retrospective`.
- Thin TDD, debugging and verification wrappers in meaningfy-core; recommended install updated.
- One role inventory replacing `model-matrix.json`; rendered tables; agent lint; effort per agent.
- Hooks: spawn-model rule, sandbox-bypass gate, wrapper-matching and `pkill`/`killall` guards,
  archive guard; rules injected into subagents; one audit script.
- `project-setup` scaffolds `[tool.pyright]`.

## Capabilities

### New Capabilities
- `role-inventory`: one data file per role of tools, models, effort and guard patterns, its lint and
  its rendered tables.
- `skill-listing-budget`: skill types, description caps and the lint that keeps entry skills visible.

### Modified Capabilities
- `activity-tools`, `subagent-dispatch`, `rules-first-routing`, `catalogue-governance`,
  `distribution`, `catalogue-architecture`, `epic-delivery`, and (re-shape 2026-12-11)
  `session-navigation`, `workflow-definitions` and `drift-detection`, which are modified (display
  removed, strict default, progress report, hardening), no longer removed.

## Impact

`mods/navigator` (display removed, strict default, hardened), `mods/no-poll-loops`,
`mods/rules-first`; the `meaningfy-navigator` bundle stays; `bundles.yaml`,
`hooks.yaml`, `tools/repo_lint`, `tools/bundle_gen`, `tools/skill_inventory.py`; about 12 skills;
17 agents' frontmatter; `skills/guardrails/assets`; `skills/project-setup`; tests and
`tests/features/`; `CHANGELOG.md`, `VERSION`, README and docs under `docs/environment` and
`docs/development`.
