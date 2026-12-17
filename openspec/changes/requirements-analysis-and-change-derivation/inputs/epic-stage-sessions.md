# EPIC: stage-sessions

Dec 14, 2026 · @Eugeniu Costetchi

The minimal change set that makes Skillery's delivery economical: one short session per stage, a lean team, and local gates. Written in the `meaningfy` schema's `proposal.md` shape, ready to become `openspec/changes/stage-sessions/proposal.md`.

**Starts after:** none. Coordinates with the open change `context-economy` (evidence stage), which owns start-up levers (connectors, plugins, instruction files, `omitClaudeMd`); this EPIC owns session span and team shape. Golden-thread parents: `delivery-economy` (archived 2026-12-13), `lead-economy` (archived 2026-12-14), the `context-economy` evidence, and the Skillery token economy handbook.

## Appetite

`LARGE`: several related capabilities (delivery sessions, the lead, the team, the merge policy, navigator's session advice) move together; existing agents and the stage loop migrate. Delivered in stages.

## Why

Delivery with Skillery spends most of its tokens re-reading long sessions: for 10–14 Dec 2026, about 301M input-equivalent tokens, 77 % in main threads, 43 % on re-reading the growing context; cold cache re-writes come 47 % from idle gaps and 30 % from compaction (`context-economy` evidence). The cause is the method's shape: one session runs a whole EPIC, the lead reads code and gate logs, and each task starts a fresh subagent. Development of Skillery itself and of client projects cannot continue at this cost.

## Solution outline

The method keeps every step; only who runs it, for how long and what they read changes. Outcome: a delivery stage costs one short lead session plus a few lean workers, and no session carries the previous stage.

1. **One session per stage.** A stage ends at its merge; the session ends with it. The next stage starts fresh from the committed `handover.md`. Navigator advises the fresh session instead of withholding it.
2. **The lead routes, it does not read.** It reads each worker's report and `git diff --stat`; reviewers and the verifier read code. Gate output goes to a file; only the verdict line enters the lead's context.
3. **Local gates are the merge gate.** The full gates run locally and must be green on the head commit; CI is advisory. Full gates run once per stage before the PR, and once more only if the fix pass changed code.
4. **Fewer fresh contexts.** Small tasks of a stage go to one builder in sequence; one fixer per stage; the checker folds into the review, with a narrow verifier after fixes; the tester writes only missing tests.
5. **Lean, named agents.** Opponents (plan attack, gate run, verifier) get agents of their own instead of general-purpose subagents; workers keep only the tools they use; lead agents are scoped to one stage or one planning iteration.

## Key decisions

- **DEC-1 One session per stage.** `epic-delivery` *Sessions* and `guardrails` §6: a stage merge ends the session; the next starts from `handover.md`. Reason: growth re-read is 43 % of cost and idle gaps cause 47 % of cold re-writes. Rejected: compaction at each merge (it re-reads the whole context and loses detail).
- **DEC-2 Navigator advises the fresh session.** At a stage merge inside an open EPIC and at a phase exit, navigator offers a fresh session from the note. Rejected: today's rule that offers none inside an open EPIC.
- **DEC-3 The lead reads reports and `diff --stat` only.** No spot-check, no light chores; gate and test output go to a file, the verdict line to the PR body. Rejected: the lead reading code, which puts the most expensive context to the most expensive use.
- **DEC-4 Local gates are the merge gate (owner, 2026-12-14).** Default merge policy becomes `merge-on: local-gates`: the full gates must be green locally on the head commit, and that pasted result earns the merge. CI is advisory: a red, missing or pending CI run does not block the merge; its state is reported in the PR body and a red run becomes a follow-up. Full gates run once before the PR and once after the fix pass only if it changed code. Reason: CI servers are unreliable. Rejected: CI as the merge gate.
- **DEC-5 One builder per small stage.** A stage's tasks marked small at planning go to one builder in sequence, one report section each; the riskiest task and a large task keep their own builder. Rejected: one builder per task (about 20k setup each).
- **DEC-6 Impact analysis once, at planning.** `epic-planning` pastes each task's impact lines into `tasks.md`; delivery runs no `impact` at stage start or before the commit. Rejected: three runs of the same analysis.
- **DEC-7 Opponents are named agents.** Plan attack, gate run 1 and the verifier get agents with a declared model (Sonnet) and minimal tools. Rejected: general-purpose subagents (about 39k setup each).
- **DEC-8 The checker folds into the review.** From MEDIUM up, the correctness lens checks traceability to briefs, decisions and scenarios; after the fix pass a narrow verifier reads only the fix diff and the accepted findings. Rejected: a third full read of the stage diff.
- **DEC-9 The tester writes only missing tests.** For each invariant it names the proving test or writes one, in the feature file; the post-hoc sort is removed. Rejected: write freely, then delete.
- **DEC-10 Agents scoped to one iteration; workers keep only their tools.** `team-lead`'s goal is one stage merged and it loads `epic-delivery` only; `epic-planner` runs shaping and planning as two sessions; `implementer`, `code-reviewer` and `team-lead` drop MCP tools they do not use. Rejected: leads that live until the change is archived.

* **DEC-11 Quiet commands, results only (owner, 2026-12-14).** Every test, gate and CLI an agent runs is non-verbose: the full output goes to a log file, and the context receives one verdict line plus the exact failures (test id, assertion, first error line, log path). A wrapper per project target (`make check-all`, the task gate, `make validate`) prints that shape; the builder card, the `quiet-tools` mod and the navigator check for it. No subagent is spawned to read logs: a spawn costs more than the summary. Rejected: raw test output in any context.

## Rabbit-holes

- **Merging without CI.** `merge-ready.sh local-gates` already refuses when a file other than the note changed since the gated commit; keep that guard, and do not build a new merge path. The `--admin` merge it uses must be allowed by branch protection.
- **Bundled builders and context growth.** A bundled builder is one context across a few small tasks; the bundle stays within the small-stage limit (150 added lines outside tests and docs), or the stage is split at planning.
- **Navigator scope.** Change only its session advice and the gate's acceptance of a local result; its phase model, plan drift and gates stay as they are.
- **Overlap with `context-economy`.** Start-up levers (connectors, plugins, instruction files, `omitClaudeMd`) stay there; if it adopts `omitClaudeMd`, the new opponent agents follow it.
- **Parallel builders in one worktree.** Unchanged; only small-stage bundling is new.

## No-gos

- No Orca binding, triggers or runtime field; that is a later EPIC.
- No skill type field, linter extension, workflow schema change or test scenarios.
- No change to shaping's question rounds, the clarity gate's scoring or the review lenses' content.
- No changes to the sales, legal, devops, consulting, architecture or vault-assistant bundles.
- No token or money budgets in skills or agents.
- No removal of CI workflows; they keep running as advisory.

---

## What Changes

- `epic-delivery` `SKILL.md`: *Sessions* (DEC-1), *The team* (DEC-3), *Authority* default merge policy (DEC-4). **BREAKING** for repositories relying on the CI default: they now merge on local gates unless their `AGENTS.md` says `merge-on: ci`.
- `epic-delivery` `references/stage-loop.md`: Prepare without `impact` (DEC-6); Build with bundled builders (DEC-5); Challenge and Decide-and-fix with local full gates once, quiet output, one fixer (DEC-4, DEC-11); Check with the narrow verifier (DEC-8); tester sort removed (DEC-9); Merge ends the session (DEC-1); check ledger updated.
- `epic-delivery` `references/team-and-briefs.md`: builder brief for a task list; tester brief writes only missing tests; reviewer brief adds traceability; verifier brief replaces the checker's.
- `epic-delivery` `assets/workflows/epic-delivery.workflow.json`: `checker` replaced by the verifier from MEDIUM up; the three identical LARGE-and-up review entries collapsed into one.
- `epic-planning`: step 6 pastes impact lines into `tasks.md` and marks small tasks for bundling; steps 7–8 use the new opponent agents (DEC-7).
- `guardrails`: §6 stage merge is a task boundary; end the turn instead of waiting (DEC-1); §5 quiet commands (DEC-11); `assets/role-inventory.json` gains the opponent roles' agents.
- `meaningfy-code-review`: correctness lens owns traceability (DEC-8). `stage-check`: becomes the verifier's procedure.
- Agents: `team-lead`, `epic-planner` re-scoped; `implementer` takes a task list and drops unused MCP tools; `checker` becomes the verifier; new agents for plan attack and gate run.
- Navigator: fresh-session advice at a stage merge and a phase exit (DEC-2); accepts the local gate result as the merge evidence (DEC-4); flags verbose command output (DEC-11).
- `merge-ready.sh`: `local-gates` becomes the default path; CI state reported, not required.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `epic-delivery`: sessions, team, stage loop and check ledger.
- `merge-policy`: local gates as the default; CI advisory.
- `session-navigation`: fresh-session advice at stage and phase boundaries; quiet-output check.
- `role-inventory`: opponent agents and their models.
- `epic-shape`: impact lines and small-task marks in `tasks.md`.

## Impact

Every repository delivered with `meaningfy-building`, Skillery included. Affected bundles: building, core, navigator. No external dependency changes.

**Success measure (proposed).** Re-run `token_anatomy.py` from `context-economy` over a window comparable to 10–14 Dec 2026 after this EPIC ships: the growth re-read share falls from 43 % toward 25 %, no delivery session exceeds the 100k compaction window, and fresh contexts per stage fall by at least a third. The figures are targets to confirm in the closing round, not limits given to any session.

## Open questions for the closing round

Each has a recommendation; an unanswered one takes it.

1. **Stages.** Recommended order: stage 1 DEC-1, DEC-2, DEC-3, DEC-4, DEC-11 (session span, lead, gates; most of the saving); stage 2 DEC-5, DEC-6, DEC-8, DEC-9 (fewer contexts); stage 3 DEC-7, DEC-10 (agents).
2. **CI after a local-green merge.** Recommended: a red CI run on `develop` opens a follow-up issue, nothing more.
3. **Branch protection.** Recommended: allow the owner's `--admin` merge on Skillery and client repositories that adopt local gates.
4. **Success targets.** Recommended: keep the three proposed figures and re-measure one week after stage 1 merges.
5. **Delivering this EPIC itself.** Recommended: deliver it under its own new rules from stage 2 on (stage 1 is delivered the old way, with a fresh session forced by hand at each merge).
