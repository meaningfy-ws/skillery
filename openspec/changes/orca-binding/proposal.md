<!-- STATUS 2026-12-15: SLICED, not shaped (roadmap: docs/development/roadmap.md). Shape it in a
     fresh session from "Open for shaping". Seeds: ../economy-rules/inputs/. -->

# EPIC: orca-binding — sessions start and stop on events, not on a person waiting

**Starts after:** `workflow-contract` archived and `agent-contract` archived

In the MVP by owner decision (slicing Q-1), against the handbook's "skills first, bots second"
recommendation; it still starts only after the workflow and agent contracts it reads.

Golden-thread parents: the handbook's "Role of Orca", "End-to-end workflow", "Hooks" and C5
(`../economy-rules/inputs/seeds/`); re-audit item 2.1 (builders commit).

## Appetite

**LARGE** (provisional). A new runtime binding across bundles, with bot automations and a remote
server; preceded by a spike, since Orca orchestration is marked experimental.

## Why

Short sessions save tokens only if nobody keeps a long session alive to start the next one. Today a
lead waits while workers and gates run, nothing starts a fresh coordinator at a merge or a failed
check, and nothing runs while the laptop is closed. Orca supplies the events (`worker_done`, PR
merged, failed check, schedules) and the decision gates for R1's escalations.

## Solution outline

Outcome: inside a stage the coordinator ends its turn and is woken by worker reports; between
stages a merged PR or a failed check starts a fresh session from the workflow's `next`; escalations
wait as decision gates while other tasks continue.

1. Spike: one delivery stage as an Orca orchestration run on Skillery.
2. A runtime binding per bundle with a methodology: run creation from `tasks.md`, workers following
   the agent files of `agent-contract`, reports capped.
3. Automations: on PR merged (precheck: `handover.md` names a next stage) and on a failed check (one
   fixer).
4. Bot settings (Look around off, memory upkeep weekly); epic state stays in the repository.
5. Unattended rules (C5) and R1 escalations as decision gates.

## Key decisions

- **DEC-1** Orca is in the MVP (owner, slicing Q-1).
- **DEC-2** Continuity lives in the repository and `handover.md`, never in a bot's memory (handbook).

## Rabbit-holes

- Building around an experimental feature: the spike decides go or no-go before the binding.
- Parallel workers on shared files: sequential in the stage worktree unless files are disjoint.

## No-gos

- No hosted agent service; no Telegram, WhatsApp or Discord bridges.
- No change to the method's steps; only who starts sessions changes.

## Open for shaping

- The machine for the Remote Orca Server (Mac mini or VPS) and who operates it.
- Which repositories get Codex as the builder engine.
- Whether builders commit on the stage branch as Orca workers (re-audit 2.1), changing today's "the
  lead commits".
- Where the binding lives: in each bundle, in a mod, or in a new runtime bundle.
- Anything that leaves the machine (Slack, mobile notifications) needs the owner's consent setup.

---

## What Changes

- Orca binding files per methodology; automation definitions; `epic-delivery` stage loop wording for
  event-driven waking; docs for the Remote Orca Server.

## Capabilities

### New Capabilities

- `orca-runtime`: how workflows run as Orca runs and automations.

### Modified Capabilities

- `epic-delivery` (waiting and waking), `session-navigation`.

## Impact

Building first, then every bundle with a methodology; an Orca installation and a server outside the
repository.
