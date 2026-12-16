<!-- STATUS 2026-12-16: AMENDED (stall sweep, DEC-14 to DEC-17), LARGE, gate run 2 9.0/10 pass. 2026-12-15: SHAPED, PLAN derived, gate run 1 9.1/10 pass (inline, MEDIUM). Owner away; decisions by
     recommendation, to validate (tasks.md, Open todos). Roadmap: docs/development/roadmap.md.
     Q&A: inputs/qa.md. Seeds: ../economy-rules/inputs/. -->

# EPIC: orca-binding — stages start and wait on events, not on a person or a live session

**Starts after:** `workflow-contract` archived and `agent-contract` archived

In the MVP by owner decision (slicing Q-1), against the handbook's "skills first, bots second"
recommendation; it reads the `apply` phase's `merge` trigger (workflow-contract DEC-4) and the
agents' Goal and Stop lines (agent-contract D-4). Shares `skills/epic-delivery/` with any sibling
that edits it: both start, the second to land rebases.

Golden-thread parents: the handbook's "Role of Orca", "End-to-end workflow", "Hooks" and C5
(`../economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md`); re-audit item 2.1
(`../economy-rules/inputs/reaudit-2026-12-15.md`, decided in DEC-8); cross-cutting decisions X-6,
X-7, X-8, X-9, X-10; the `epic-delivery` and `merge-policy` specs (one session per stage; the
unattended escalation).

## Appetite

**LARGE** (DEC-17; MEDIUM under DEC-3 until the stall sweep, DEC-14 to DEC-16, took `design.md` past
the MEDIUM byte budget). One new capability, the Orca binding of the delivery methodology, with its
scripts, tests and docs, and the stall sweep; `epic-delivery` is touched lightly. Preceded by a
spike on the developer's machine, since Orca's orchestration is a moving target (inputs/qa.md A-1).
LARGE adds the mandatory acceptance demo (task 3.6) and the LARGE review set of `epic-delivery`.

## Why

Short sessions save tokens only if nobody keeps a session alive to start the next one. Today a lead
waits while each subagent runs, and after a merge the next stage starts only when the developer
pastes the hand-over Prompt into a new session. Orca can wake a coordinator when a worker reports
and can start a session on a schedule whose precheck costs no model call (inputs/qa.md F-2, F-6).
An EPIC can also stall: its next task is open, but no session, PR or worktree activity touches it,
and nothing wakes it. The same precheck can find it.

## Solution outline

Outcome: inside a stage the lead starts each worker and ends its turn until the worker reports;
after a stage merges, a fresh lead starts on the developer's machine within one schedule tick, from
the committed hand-over note; a developer's question blocks only its task while the rest goes on.

1. Spike: one delivery stage of a scratch change run under Orca, gated on an owner approval; it
   decides go or no-go (DEC-11, DEC-13).
2. In the stage: workers play the catalogue's agents from a spec, one at a time in the stage
   worktree, read-only ones together; the lead ends its turn and is woken (DEC-9).
3. Between stages: a local scheduled automation whose deterministic precheck finds a merged note
   naming an open task, and a claim so that each stage starts once (DEC-5, DEC-6).
   The same precheck is the stall sweep: it reclaims a stale claim and starts an eligible EPIC that
   nothing is writing on, within a daily and a concurrent cap (DEC-14 to DEC-16).
4. Escalations: the unattended rule as today, plus a decision gate on the task (DEC-10).

The design, examples, error matrix and anti-patterns are in `design.md`; the tasks in `tasks.md`.

## Key decisions

DEC-1 and DEC-2 come from slicing and the handbook; DEC-3 to DEC-13 are by recommendation (owner
away, 2026-12-15), to validate; DEC-14 to DEC-16 are by recommendation (2026-12-16), to validate;
DEC-17 is the owner's;
the reasoning is in `inputs/qa.md`.

- **DEC-1** Orca is in the MVP (owner, slicing Q-1).
- **DEC-2** Continuity lives in the repository and `handover.md`, never in a bot's or Orca's memory (handbook).
- **DEC-3** (by recommendation) MEDIUM, not the provisional LARGE: one methodology, one machine, no
  bot; rejected: every bundle with a methodology and a remote server now. Superseded by DEC-17.
- **DEC-4** (by recommendation) The binding lives in `epic-delivery` (`references/orca-runtime.md`,
  `scripts/orca/`); rejected: a mod (mods are Claude Code hooks), a new runtime bundle (a boundary move).
- **DEC-5** (by recommendation) The next stage starts from a scheduled **project** automation with a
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
- **DEC-14** (by recommendation, settles DEC-5 against the live bot) DEC-5 stands as the end state.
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

## Rabbit-holes

- Building around an experimental feature: the spike decides before any binding is written.
- Parallel builders on shared files: one builder at a time in the stage worktree (DEC-9).
- Making the precheck clever: it reads git, a few `gh` and `orca` reads and the roadmap; the session
  re-checks with a claim. No heartbeat, no daemon: liveness is read, never reported.
- Order: after `workflow-contract` and `agent-contract`; before any EPIC binds another methodology.

## No-gos

- No hosted agent service, no Remote Orca Server, no Codex engine, no Slack, mobile, Telegram,
  WhatsApp or Discord channel, no Orca Cloud event rule or GitHub connector (X-9).
- No change to the method's steps: who starts and wakes sessions changes, not what they do (DEC-8).
- No navigator change (X-10) and no workflow or agent schema change.
- No Orca run without a dated owner approval (X-7).

---

## What Changes

- `skills/epic-delivery/references/orca-runtime.md` (new); `skills/epic-delivery/scripts/orca/`
  (`worker-spec.sh`, `next-stage.sh`, `automation.sh`, new) and their tests.
- `skills/epic-delivery/SKILL.md` and `references/stage-loop.md`: one pointer each to the Orca binding.
- `tests/features/orca-runtime.feature` (`@manual`); `docs/environment/orca.md` (new); `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `orca-runtime`: how a delivery stage runs as Orca workers and how a merged stage starts the next.

### Modified Capabilities

- `epic-delivery`: the lead waits by ending its turn under Orca; an unattended question opens a gate.

## Impact

The building bundle and the developer's local Orca installation; nothing outside the machine but
the `git fetch` and `gh` reads the method already makes.
