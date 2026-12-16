<!-- STATUS 2026-12-16: RE-SHAPED (group B merged, DEC-18 to DEC-25; the PLAN re-derived and attacked,
     not re-gated by the owner's word, evidence/clarity-gate.md). Before: AMENDED (stall sweep, DEC-14 to DEC-17), LARGE, gate 9.0.
     2026-12-15: SHAPED, gate run 1 9.1/10 (inline, MEDIUM). Owner away; decisions by
     recommendation, to validate (tasks.md, Open todos). Roadmap: docs/development/roadmap.md.
     Q&A: inputs/qa.md (re-shape record: inputs/reshape-2026-12-16.md). Seeds: ../economy-rules/inputs/. -->

# EPIC: orca-binding — stages start and wait on events, not on a person or a live session

**Starts after:** `agent-contract` archived (DEC-23; was also `workflow-contract`)

In the MVP by owner decision (slicing Q-1), against the handbook's "skills first, bots second"
recommendation; it reads the agents' Goal and Stop lines (agent-contract D-4). It builds on the
delivered `hook-driven-sessions` (archived 2026-12-16): the `skillery-lead` bot, its
`github.pr_merged` starter and its two hooks are fact, not options (DEC-18). Shares
`skills/epic-delivery/` with `workflow-contract` and `docs/environment/orca-bot.md` with the deferred
`acceptance-report`: both start, the second to land rebases.

Golden-thread parents: the handbook's "Role of Orca", "End-to-end workflow", "Hooks" and C5
(`../economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md`); re-audit item 2.1
(`../economy-rules/inputs/reaudit-2026-12-15.md`, decided in DEC-8); cross-cutting decisions X-6,
X-7, X-8, X-9, X-10; the `epic-delivery`, `merge-policy` and `stage-automation` specs (one session
per stage; the unattended escalation; Orca starts stage sessions, one hand-over check).

## Appetite

**LARGE** (DEC-17; MEDIUM under DEC-3 until the stall sweep, DEC-14 to DEC-16, took `design.md` past
the MEDIUM byte budget). One new capability, the Orca binding of the delivery methodology, with its
scripts, tests and docs, and the stall sweep; `epic-delivery` is touched lightly. Preceded by a
spike on the developer's machine, since Orca's orchestration is a moving target (inputs/qa.md A-1).
LARGE adds the mandatory acceptance demo (task 3.6) and the LARGE review set of `epic-delivery`.

## Why

Short sessions save tokens only if nobody keeps a session alive to start the next one. Since
`hook-driven-sessions`, the `skillery-lead` bot starts the next stage when a stage PR merges, and
its SOUL.md already tells the coordinator to start Orca workers and end its turn; but the method
behind that line is nowhere in `epic-delivery`, nothing proves it runs, and nothing guards a start.
An EPIC can also stall: the merge happened while Orca was closed (the gap `hook-driven-sessions`
DEC-5 accepted for version 1), or the session died; its next task is open, nothing touches it, and
nothing wakes it. A scheduled precheck that costs no model call can find it (inputs/qa.md F-2, F-6).

## Solution outline

Outcome: inside a stage the lead starts each worker and ends its turn until the worker reports;
after a stage merges, the bot starts the next lead from the committed hand-over note, and a stage
the event missed or a dead session left starts within one sweep tick of its stale period; each
named task starts once; a developer's question blocks only its task while the rest goes on.

1. Spike: one delivery stage of a scratch change run under Orca, gated on an owner approval; it
   decides go or no-go, and whether the sweep can be a bot automation (DEC-11, DEC-13, DEC-19).
2. In the stage: workers play the catalogue's agents from a spec, one at a time in the stage
   worktree, read-only ones together; the lead ends its turn and is woken (DEC-9). This is the
   method behind the bot's SOUL.md line, written into `epic-delivery`.
3. Between stages: the bot's delivered `github.pr_merged` rule stays the starter (DEC-18). A
   scheduled sweep with a deterministic precheck starts only an eligible EPIC that nothing is
   writing on, within a daily and a concurrent cap (DEC-15, DEC-16, DEC-19); every starter claims
   the named task first (DEC-20); all read `## Next` through the one hand-over check (DEC-21).
4. Escalations: the unattended rule as today, plus a decision gate on the task (DEC-10).

The design, examples, error matrix and anti-patterns are in `design.md`; the tasks in `tasks.md`.

## Key decisions

DEC-1 and DEC-2 come from slicing and the handbook; DEC-3 to DEC-13 are by recommendation (owner
away, 2026-12-15), to validate; DEC-14 to DEC-16 are by recommendation (2026-12-16), to validate;
DEC-17 is the owner's; DEC-18 to DEC-24 are the logged re-shape of 2026-12-16 (group B merged into
this EPIC by the owner's instruction), by recommendation, to validate (R-0027);
the reasoning is in `inputs/qa.md` and `inputs/reshape-2026-12-16.md`.

- **DEC-1** Orca is in the MVP (owner, slicing Q-1).
- **DEC-2** Continuity lives in the repository and `handover.md`, never in a bot's or Orca's memory (handbook).
- **DEC-3** (by recommendation) MEDIUM, not the provisional LARGE: one methodology, one machine, no
  bot; rejected: every bundle with a methodology and a remote server now. Superseded by DEC-17.
- **DEC-4** (by recommendation) The binding lives in `epic-delivery` (`references/orca-runtime.md`,
  `scripts/orca/`); rejected: a mod (mods are Claude Code hooks), a new runtime bundle (a boundary move).
- **DEC-5** (superseded by DEC-18 and DEC-19) The next stage starts from a scheduled **project** automation with a
  deterministic precheck, run by the local Orca; rejected: a bot rule on `github.pr_merged`, which
  needs Orca Cloud, a GitHub connector and posts on the pull request (X-9, the owner's).
- **DEC-6** (by recommendation) The next stage is the `task n.m` that `## Next` of `handover.md`
  names on the base branch, still open in `tasks.md` there; no new hand-over field, no workflow
  schema change; only the `merge` trigger is bound; rejected: a `next-stage:` field.
- **DEC-7** (by recommendation) No failed-check fixer automation: under `merge-on: local-gates` CI is
  advisory and the nightly run files an issue; the precheck refuses to start a stage on a red base
  head; rejected: an event-started fixer (a new session type).
- **DEC-8** (by recommendation) The lead commits, as today; re-audit 2.1 stays open for a later
  EPIC; rejected: workers commit on the stage branch.
- **DEC-9** (by recommendation) A worker's spec is its agent's body plus the brief, at the agent's
  model; builders one at a time in the stage worktree, read-only workers in one batch; rejected: a
  relay worker spawning the subagent, a tester in a child worktree.
- **DEC-10** (by recommendation) A developer's question in an unattended stage is written under
  *Open* as today and also opens a decision gate on its task; independent tasks go on; nothing merges
  while a gate is open; rejected: the gate alone.
- **DEC-11** (by recommendation) The spike and the acceptance demo each wait for a dated owner row
  in `inputs/approvals.md` (X-7); stages that start no Orca session need none.
- **DEC-12** (by recommendation) The automation is additive: the session-end line with the Prompt
  stays, so a missed run costs only today's manual start.
- **DEC-13** (by recommendation) The spike's go criteria are fixed before it runs (`design.md#d-1`);
  a no-go is a logged re-shape that drops stages 2 and 3.
- **DEC-14** (superseded by DEC-18) DEC-5 stands as the end state.
  The `skillery-lead` bot's "Next stage after merge" rule (`github.pr_merged`, `contains=openspec/changes/`)
  is an interim bridge: it stays until acceptance task 3.6 passes and is disabled before the
  automation is installed; rejected: both from day one, since the bot does not use the claim and
  would start a stage twice.
- **DEC-15** (by recommendation) A stalled EPIC is *eligible* and not *live*, as `design.md#d-9`
  defines both; a dirty worktree is live and never reconciled automatically (a dead session's
  uncommitted work waits for a person); the session reuses the `feature/<id>` worktree; its own
  re-check is the go or no-go; rejected: committing a dead session's work unseen, a separate
  reviewer agent.
- **DEC-16** (by recommendation) Cost caps in the precheck, `design.md#d-5`: the approvals row gains
  `Max per day` (default 3), live claims are capped at 2; rejected: the schedule as the only limit.
- **DEC-17** (owner, 2026-12-16) The appetite is LARGE, the sweep staying in this EPIC; the scope
  stays one methodology and one machine (DEC-3's reasoning); rejected: the sweep as its own EPIC
  after this one, which would have kept this one MEDIUM.

**Re-shape of 2026-12-16 (logged; by recommendation, 2026-12-16, to validate).** Why: the EPIC was
shaped on 2026-12-15 without citing `hook-driven-sessions`, which the owner had started on
2026-12-14 and accepted on 2026-12-16. DEC-5 and DEC-14 rejected, then retired, a bot rule that the
owner had already built and an accepted EPIC now depends on, and DEC-15's sweep is the catch-up that
EPIC's DEC-5 rejected for its version 1. The bet holds (the next session starts without a waiting
lead); the starter changes. Record: `inputs/reshape-2026-12-16.md`.

- **DEC-18** (reconciles `hook-driven-sessions` DEC-1, DEC-9; supersedes DEC-5 as the starter and
  DEC-14) The `skillery-lead` bot is the one coordinator runtime and its "Next stage after merge"
  rule the primary starter; it stays installed and is never disabled by this EPIC. DEC-5's reasons
  no longer hold: the owner installed the GitHub connector and the rule on 2026-12-14
  (`docs/environment/orca-bot.md`), and the rule reports with `--results-to chat`, not on the PR.
  Rejected: disabling an accepted EPIC's starter (DEC-14); a second coordinator runtime.
- **DEC-19** (lifts `hook-driven-sessions` DEC-5 under the owner's DEC-17) The stall sweep is the
  only scheduled starter and a catch-up, not a second path for a normal merge: it starts no stage
  while the change is live, and a fresh note commit keeps it live for `--stale-hours`. It is a
  second automation of the bot where a bot automation takes `--trigger` and `--precheck` (spike
  S-9), so its sessions get the bot's `SOUL.md` and hooks (DEC-25 drops the project-automation
  fallback). It starts no stage 1: the bot's archive and plan rules do. Rejected: a
  project automation by default (its sessions miss the stop gate).
- **DEC-20** Every starter claims: the bot's event session, the sweep's session and a manual
  Prompt each run `next-stage.py --claim <id>` first and end when it prints nothing. The line in
  the bot's prompt and `SOUL.md` is an owner step of the install (`docs/environment/orca-bot.md`);
  this EPIC changes no bot setting itself. Rejected: a guard per starter.
- **DEC-21** One reader of what comes next: `## Next` of `handover.md`, read through
  `check-handover.py` (`section`, the `task n.m` form), which the precheck imports by path as
  `stop-gate.py` does; the precheck is therefore Python, standard library. DEC-6 stands:
  `workflow-contract`'s per-phase `next` field (its DEC-4) declares which trigger leads to which
  phase, and nothing in this EPIC reads it. Rejected: a shell precheck with its own parser (a
  second definition of the note); reading `next` at run time.
- **DEC-22** One binding page: `docs/environment/orca-bot.md` gains the sweep, the claim line and a
  pointer to `references/orca-runtime.md`; no `docs/environment/orca.md`. Rejected: a second page.
- **DEC-23** Starts after `agent-contract` archived only (it is): the `workflow-contract`
  dependency was nominal, since no task reads a workflow file (DEC-6, DEC-21). Both edit
  `skills/epic-delivery/`; the second to land rebases. Rejected: waiting for `workflow-contract`.
- **DEC-24** Group B is one EPIC, this one. `next-session-note` and `acceptance-report` are
  deferred, not absorbed (R-0021, R-0022; `design.md` sits at its LARGE byte budget):
  `next-session-note` is a navigator change (X-10, a no-go here) and, when it comes, reads the note
  of DEC-21; `acceptance-report` is close-of-EPIC method, not Orca binding; it shares only
  `orca-bot.md` with this EPIC, so the second to land rebases. Rejected: absorbing either (VERY LARGE).
- **DEC-25** (after the plan attack; narrows DEC-19, R-0021) The sweep is a bot automation only:
  a project automation's session lacks the bot's `SOUL.md` guards, hooks, connector and branch and
  PR-body rules, so S-9 or S-6 refuted cuts the sweep by a logged re-shape while the claim, the
  stage under Orca and the docs still ship. The sweep is installed only after the owner has added
  the claim line to the bot (DEC-20), so a replayed merge event cannot start a second lead.
  Rejected: a project-kind fallback (it would rebuild the bot's rules in a prompt).

## Rabbit-holes

- Building around an experimental feature: the spike decides before any binding is written.
- Parallel builders on shared files: one builder at a time in the stage worktree (DEC-9).
- Making the precheck clever: it reads git, a few `gh` and `orca` reads and the roadmap; the session
  re-checks with a claim. No heartbeat, no daemon: liveness is read, never reported.
- Rebuilding what `hook-driven-sessions` delivered: the starter, `check-handover.py`, `stage-feed.py`,
  `stop-gate.py` and `orca-bot.md` are reused, never copied (DEC-18, DEC-21, DEC-22).
- Order: after `agent-contract` (DEC-23); before any EPIC binds another methodology.

## No-gos

- No hosted agent service, no Remote Orca Server, no Codex engine, no Slack, mobile, Telegram,
  WhatsApp or Discord channel (X-9); no new event rule or connector: the bot's are reused (DEC-18).
- No change to the method's steps: who starts and wakes sessions changes, not what they do (DEC-8).
- No navigator change (X-10) and no workflow or agent schema change; no next-session note (DEC-24).
- No change to the bot's rules, hooks or settings by an agent: the claim line is the owner's
  install step (DEC-20); no acceptance-report rule moved (DEC-24).
- No Orca run without a dated owner approval (X-7).

---

## What Changes

- `skills/epic-delivery/references/orca-runtime.md` (new); `skills/epic-delivery/scripts/orca/`
  (`worker-spec.sh`, `next-stage.py`, `automation.sh`, new) and their tests.
- `skills/epic-delivery/SKILL.md` and `references/stage-loop.md`: one pointer each to the Orca binding.
- `tests/features/orca-runtime.feature` (`@manual`); `docs/environment/orca-bot.md` (extended,
  DEC-22); `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `orca-runtime`: how a delivery stage runs as Orca workers, the claim, and the stall sweep.

### Modified Capabilities

- `epic-delivery`: the lead waits by ending its turn under Orca; an unattended question opens a gate.
- `stage-automation`: the sweep joins the bot's automations as a starter; every starter claims.

## Impact

The building bundle and the developer's local Orca installation; nothing outside the machine but
the `git fetch` and `gh` reads the method already makes.
