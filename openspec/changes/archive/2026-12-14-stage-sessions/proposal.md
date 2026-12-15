# EPIC: stage-sessions

**Starts after:** none

Coordinates with the open change `context-economy` (evidence stage), which owns the start-up levers
(connectors, plugins, instruction files, `omitClaudeMd`); this EPIC owns session span and team
shape. The two edit different files and both start; if `context-economy` adopts `omitClaudeMd`, the
new opponent agents follow it.

Golden-thread parents: `delivery-economy` (archived 2026-12-13), `lead-economy` (archived
2026-12-14), the `context-economy` evidence (`token-anatomy`, `cold-rewrites`), and the Skillery
token economy handbook. The seed and the shaping record are in `inputs/`.

## Appetite

LARGE. Several related capabilities (delivery sessions, the lead, the team, the merge policy,
navigator's session advice) move together; existing agents and the stage loop migrate. Delivered in
three stages.

## Why

Delivery spends most of its tokens re-reading long sessions: for 10–14 Dec 2026 about 301M
input-equivalent tokens, 77 % in main threads, 43 % on re-reading the growing context; cold cache
re-writes come 47 % from idle gaps and 30 % from compaction. The cause is the method's shape: one
session runs a whole EPIC, the lead reads code and gate logs, and each task starts a fresh subagent.
Developing Skillery and client projects cannot continue at this cost.

## Solution outline

The method keeps every step; only who runs it, for how long and what they read changes. Outcome: a
delivery stage costs one short lead session plus a few lean workers, and no session carries the
previous stage.

1. **One session per stage.** A stage ends at its merge, and the session ends with it. The next
   stage starts fresh from the committed `handover.md`. Navigator advises the fresh session instead
   of withholding it.
2. **The lead routes, it does not read.** It reads each worker's report and `git diff --stat`;
   reviewers and the verifier read code. Gate output goes to a file; only the verdict line enters
   the lead's context.
3. **Local gates are the merge gate.** The full gates run locally and must be green on the head
   commit; CI is advisory, and a nightly clean run on `develop` catches environment drift. Full
   gates run once per stage before the PR, and once more only if the fix pass changed code.
4. **Fewer fresh contexts.** Small tasks of a stage go to one builder in sequence; one fixer per
   stage; the checker folds into the review, with a narrow verifier after fixes; the tester writes
   only missing tests.
5. **Lean, named agents.** Opponents (plan attack, gate run, verifier) get agents of their own
   instead of general-purpose subagents; workers keep only the tools they use; lead agents are scoped
   to one stage or one planning iteration.

## Key decisions

- **DEC-1** One session per stage. `epic-delivery` *Sessions* and `guardrails` §6: a stage merge ends
  the session; the next starts from `handover.md`. This reverses DD-44 (a stage merge is a
  compaction). Reason: growth re-read is 43 % of cost and idle gaps cause 47 % of cold re-writes;
  rejected: compaction at each merge (it re-reads the whole context and loses detail).
- **DEC-2** Navigator advises the fresh session. At a stage merge inside an open EPIC and at a phase
  exit it offers a fresh session from the note; rejected: today's rule that offers none inside an
  open EPIC.
- **DEC-3** The lead reads reports and `diff --stat` only. No spot-check, no light chores; gate and
  test output go to a file, the verdict line to the PR body; rejected: the lead reading code, which
  puts the most expensive context to the most expensive use.
- **DEC-4** Local gates are the merge gate, and CI is fully advisory (owner, 2026-12-14). Default
  merge policy becomes `merge-on: local-gates`: the full gates must be green locally on the head
  commit, and that pasted result earns the merge. No CI state blocks it: a red, missing or pending run
  is reported in the PR body, and a red run becomes a follow-up. `merge-ready.sh` and the
  `merge-policy` spec no longer refuse on a failed check; any check that must protect the merge (such
  as a secret scan) lives in the local gates. Full gates run once before the PR and once after the
  fix pass only if it changed code. Reason: CI servers are unreliable; rejected: CI as the merge
  gate, and advisory-except-named-checks (a new key).
- **DEC-5** One builder per small stage. A stage's tasks marked small at planning go to one builder in
  sequence, one report section each; the riskiest task and a large task keep their own builder;
  rejected: one builder per task (about 20k setup each).
- **DEC-6** Impact analysis once, at planning. `epic-planning` pastes each task's impact lines into
  `tasks.md`; delivery runs no impact at stage start or before the commit; rejected: three runs of
  the same analysis.
- **DEC-7** Opponents are named agents. Plan attack, gate run 1 and the verifier get agents with a
  declared model (Sonnet) and minimal tools; rejected: general-purpose subagents (about 39k setup
  each).
- **DEC-8** The checker folds into the review. From MEDIUM up the correctness lens checks traceability
  to briefs, decisions and scenarios; after the fix pass a narrow verifier reads only the fix diff
  and the accepted findings; rejected: a third full read of the stage diff.
- **DEC-9** The tester writes only missing tests. For each invariant it names the proving test or
  writes one, in the feature file; the post-hoc sort is removed; rejected: write freely, then delete.
- **DEC-10** Agents are scoped to one iteration; workers keep only their tools. `team-lead`'s goal is
  one stage merged and it loads `epic-delivery` only; `epic-planner` runs shaping and planning as two
  sessions; `implementer`, `code-reviewer` and `team-lead` drop MCP tools they do not use; rejected:
  leads that live until the change is archived.
- **DEC-11** Quiet commands, results only (owner, 2026-12-14). Every test, gate and CLI an agent runs
  is non-verbose: the full output goes to a log file, and the context receives one verdict line plus
  the exact failures (test id, assertion, first error line, log path). A wrapper per project target
  (`make check-all`, the task gate, `make validate`) prints that shape; the builder card, the
  quiet-tools mod and the navigator check for it. No subagent is spawned to read logs; rejected: raw
  test output in any context.
- **DEC-12** A nightly clean run on `develop` (owner, round 2). A scheduled workflow runs the full
  gates in a clean environment and opens a follow-up issue on red. It is advisory and replaces "a red
  CI run opens an issue" as the only way drift is found. Reason: with CI advisory, environment drift
  would otherwise surface late; rejected: accept with no run (the drift cost lands on the next
  developer), and owner-repos-only scope (less saving).
- **DEC-13** Stage size is set at planning. `epic-planning` merges adjacent small stages that fit one
  session, so no EPIC pays the start-up cost (about 47k tokens) for a tiny stage; the re-measure
  after stage 1 checks it. Rejected: accept and measure only, and a navigator warning (a new check).
- **DEC-14** Each changed agent keeps its normal Gherkin scenario under `tests/features/`, as
  `AGENTS.md` requires; no new scenario kind is added.

## Rabbit-holes

- Merging without CI. `merge-ready.sh local-gates` already refuses when a file other than the note
  changed since the gated commit; keep that guard and build no new merge path. The `--admin` merge it
  uses must be allowed by branch protection (the owner's, on Skillery and client repositories that
  adopt local gates).
- A secret scan or other protective check that lives only in CI must be in the local gates before a
  repository adopts DEC-4. Skillery has none (checked at planning); client repositories check theirs.
- Bundled builders and context growth. A bundled builder is one context across a few small tasks; the
  bundle stays within the existing small-stage limit (150 added lines outside tests and docs,
  `small_stage.max_added_lines` in the workflow JSON), or the stage is split at planning.
- Navigator scope. Change only its session advice, the quiet-output check and the gate's acceptance
  of a local result; its phase model, plan drift and gates stay as they are.
- Start-up levers stay in `context-economy`.
- Parallel builders in one worktree: unchanged; only small-stage bundling is new.
- The nightly run (DEC-12) is one workflow file, not a CI redesign.

## No-gos

- No Orca binding, triggers or runtime field; that is a later EPIC.
- No skill type field, linter extension or workflow schema change, and no new kind of test scenario
  (DEC-14).
- No change to shaping's question rounds, the clarity gate's scoring or the review lenses' content
  beyond the traceability check of DEC-8.
- No changes to the sales, legal, devops, consulting, architecture or vault-assistant bundles.
- No token or money budgets in skills or agents.
- No removal of CI workflows; they keep running as advisory.

---

## What Changes

- `epic-delivery` `SKILL.md`: *Sessions* (DEC-1), *The team* (DEC-3), *Authority* default merge policy
  (DEC-4). **BREAKING** for repositories relying on the CI default: they now merge on local gates
  unless their `AGENTS.md` says `merge-on: ci`.
- `epic-delivery` `references/stage-loop.md`: Prepare without impact (DEC-6); Build with bundled
  builders (DEC-5); Challenge and Decide-and-fix with local full gates once, quiet output, one fixer
  (DEC-4, DEC-11); Check with the narrow verifier (DEC-8); tester sort removed (DEC-9); Merge ends the
  session (DEC-1); check ledger updated.
- `epic-delivery` `references/team-and-briefs.md`: builder brief for a task list; tester brief writes
  only missing tests; reviewer brief adds traceability; verifier brief replaces the checker's.
- `epic-delivery` `assets/workflows/epic-delivery.workflow.json`: checker replaced by the verifier
  from MEDIUM up; the three identical LARGE-and-up review entries collapsed into one (content only,
  no schema change).
- `epic-planning`: step 6 pastes impact lines into `tasks.md`, marks small tasks for bundling and sizes
  stages (DEC-6, DEC-5, DEC-13); steps 7–8 use the new opponent agents (DEC-7).
- `guardrails`: §6 a stage merge is a task boundary and the turn ends instead of waiting (DEC-1);
  §5 quiet commands (DEC-11); `assets/role-inventory.json` gains the opponent roles' agents;
  `assets/session-thresholds.json` gains the `fresh_offer_at` key (D-3).
- `meaningfy-code-review`: the correctness lens owns traceability (DEC-8). `stage-check` becomes the
  verifier's procedure.
- Agents: `team-lead` and `epic-planner` re-scoped; `implementer` takes a task list and drops unused
  MCP tools; `checker` becomes the verifier; new agents for plan attack and gate run; a Gherkin
  scenario for each (DEC-14).
- Navigator: fresh-session advice at a stage merge and a phase exit (DEC-2); accepts the local gate
  result as the merge evidence (DEC-4). The verbose-output check of DEC-11 is carried by the
  `quiet-tools` mod, not the navigator (planning round, OQ-1).
- `merge-ready.sh`: `local-gates` becomes the default path; CI state is reported, never required
  (DEC-4); `merge-policy` spec scenarios on failed checks rewritten.
- One scheduled workflow: the nightly clean run on `develop` (DEC-12).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `epic-delivery`: sessions, team, stage loop and check ledger.
- `merge-policy`: local gates as the default; CI advisory; no refusal on a failed check.
- `session-navigation`: fresh-session advice at stage and phase boundaries; quiet-output check.
- `role-inventory`: opponent agents and their models.
- `epic-shape`: impact lines, small-task marks and stage sizing in `tasks.md`.

- `subagent-dispatch`: the `checker` role becomes `verifier`; the opponent roles join the list
  (takes effect in stage 3). `workflow-definitions` needs no delta (checked at planning).

## Impact

Every repository delivered with `meaningfy-building`, Skillery included. Affected bundles: building,
core, navigator. No external dependency changes.

**Success measure.** Re-run `token_anatomy.py` from `context-economy` over a window comparable to
10–14 Dec 2026, one week after stage 1 merges and again after the EPIC ships: the growth re-read
share falls from 43 % toward 25 %, no delivery session exceeds the 100k compaction window, and fresh
contexts per stage fall by at least a third. The figures are targets, not limits given to any
session.

**Stages.** 1: DEC-1, 2, 3, 4, 11, 12 (session span, lead, gates; most of the saving). 2: DEC-5, 6, 8,
9, 13 (fewer contexts). 3: DEC-7, 10 (agents). Stage 1 is delivered under the current rules with a
fresh session forced by hand at each merge; this EPIC runs under its own new rules from stage 2.
