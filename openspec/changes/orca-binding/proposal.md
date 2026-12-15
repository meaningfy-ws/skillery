<!-- STATUS 2026-12-15: SHAPED, PLAN derived, gate run 1 9.1/10 pass (inline, MEDIUM). Owner away; decisions by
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

**MEDIUM** (DEC-3). One new capability, the Orca binding of the delivery methodology, with its
scripts, tests and docs; `epic-delivery` is touched lightly. Preceded by a spike on the developer's
machine, since Orca's orchestration is a moving target (inputs/qa.md A-1).

## Why

Short sessions save tokens only if nobody keeps a session alive to start the next one. Today a lead
waits while each subagent runs, and after a merge the next stage starts only when the developer
pastes the hand-over Prompt into a new session. Orca can wake a coordinator when a worker reports
and can start a session on a schedule whose precheck costs no model call (inputs/qa.md F-2, F-6).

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
4. Escalations: the unattended rule as today, plus a decision gate on the task (DEC-10).

The design, examples, error matrix and anti-patterns are in `design.md`; the tasks in `tasks.md`.

## Key decisions

DEC-1 and DEC-2 come from slicing and the handbook; DEC-3 to DEC-13 are by recommendation (owner
away, 2026-12-15), to validate; the reasoning is in `inputs/qa.md`.

- **DEC-1** Orca is in the MVP (owner, slicing Q-1).
- **DEC-2** Continuity lives in the repository and `handover.md`, never in a bot's or Orca's memory (handbook).
- **DEC-3** (by recommendation) MEDIUM, not the provisional LARGE: one methodology, one machine, no
  bot; rejected: every bundle with a methodology and a remote server now.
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

## Rabbit-holes

- Building around an experimental feature: the spike decides before any binding is written.
- Parallel builders on shared files: one builder at a time in the stage worktree (DEC-9).
- Making the precheck clever: it reads git and one `gh` call; the session re-checks with a claim.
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
