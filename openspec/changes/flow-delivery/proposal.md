# EPIC: Work that flows (planning shape, session model, questions, task size)

> **Golden thread.** Parents: the living specs `epic-delivery`, `epic-shape` and `subagent-dispatch`;
> rules P-0009 (merge on local gates) and P-0010 (no questions while building). Seed:
> [`inputs/seed.md`](inputs/seed.md); evidence:
> [`../archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md`](../archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md);
> answers: [`inputs/qa.md`](inputs/qa.md).
> **Starts after:** none.
> Siblings: `delivery-economy` and `evidence-scope` edit `epic-delivery` and `guardrails` too; neither
> waits, whichever lands second rebases. `workflow-engine` owns the navigator and the workflow files;
> this EPIC changes none of them (DEC-9).

## Appetite

**MEDIUM** (DEC-1). One new capability, the flow of an EPIC from planning to archive, written into
five skills, two agents and three specs. No code, agent, skill, hook or bundle.

## Why

Over four days, three EPICs did about 2.5 hours of real work per stage in about 11 hours of elapsed
time. The rest was waiting: about 7 hours of daytime blocking on the owner's answer, a stage waiting
for another EPIC's stage, a session per stage started by hand, and one three-task brief that ran
109 minutes against a median of under 8. The owner's words: "the PRs must flow, not waiting"; "epics
may wait for one another, but not stages". P-0010 already stops questions while building in this
repository; the skills still say the opposite, so any other repository, and any session that reads
the skill before the rule, waits again.

## Solution outline

Outcomes, measured on the next EPIC delivered under the new text (DEC-8).

1. **EPICs wait for EPICs, never stages for stages.** A proposal names the EPIC it starts after,
   archived, or none; a stage that needs another EPIC's output is split off as a later EPIC (DEC-2).
2. **One session runs an EPIC to its archive.** After each merge it compacts on the hand-over note and
   goes on; nobody pastes a prompt between stages (DEC-3).
3. **Building asks nothing.** Every decision delivery needs is taken in one closing round of planning;
   after it, the lead commits, pushes, opens and merges within the merge policy, and records any new
   choice as a `D-n` with its undo. Only a scope change or a breaking change to a public interface
   stops to ask (DEC-4, DEC-5).
4. **No brief runs long.** The planner splits an oversized task before delivery; one task per brief
   (DEC-6).
5. **The coordinator assesses, it does not route.** An occasional assessment session orders the
   roadmap, cleans up, runs the retrospective and the validation review, and writes seeds (DEC-7).

## Key decisions

- **DEC-1**: MEDIUM, one stage. Reason: skill text, spec deltas and features only; the attack and
  gate run inline (P-0006). Rejected: LARGE (a subagent attack and gate buy nothing for text).
- **DEC-2**: Dependencies between EPICs only. A proposal carries `Starts after: <EPIC id> archived`
  or `none`; no task or stage names another EPIC's stage; two EPICs that edit the same files run in
  parallel and the second to land rebases. Open EPICs are not swept; the rule applies at their next
  shaping. Reason: a stage waiting for a stage stalled both EPICs (retro). Rejected: a sweep now;
  "starts after EPIC X merged its stage n".
- **DEC-3**: One session per EPIC, first stage to archive. After each merge the lead compacts with the
  hand-over note as the focus line and starts the next stage's Prepare. The note stays the PR's last
  commit and is the resume point when the session ends or idles past `idle_reset_minutes`. A new
  EPIC is still a fresh session. Supersedes the stage-boundary rule of `guardrails` §6, the two spec
  requirements that state it and `rule-learner` L-10. Reason: the owner's seed; the retro's 4 h
  between sessions. Rejected: no compaction until the warning threshold (context past 200k).
- **DEC-4**: The skill's default authority flips: in building the lead asks nothing and commits,
  pushes, opens and merges as the repository's merge policy allows; `merge-on: ci` stays the default
  policy. It stops to ask only for a scope change or a breaking change to a public interface. A
  developer may withdraw it for one named EPIC. Nothing destructive, nothing outside the repository
  (except upstream issues) and nothing that leaves the company, as today. Reason: P-0010 and the
  owner's global instructions; 7 h of waits. Rejected: consent by default, granted by repository
  rules.
- **DEC-5**: Planning closes with one decision round holding everything delivery would otherwise
  ask: the gate's gaps, the scenario sign-off, each risk to accept, the merge policy when the
  repository names none, external-library choices already known. In building a new choice takes the
  PLAN's recommendation, as a `D-n` with its undo; the developer reads it in the PR after the merge.
  Reason: questions belong in planning (P-0010). Rejected: no planning change.
- **DEC-6**: Task size is checked at planning time. A task is split when it changes more than
  `task_max_files` files (3), carries more than one behaviour (one scenario or one acceptance line),
  or has a HIGH or CRITICAL impact; the lead splits a task whose stage-start impact is HIGH, as a
  `D-n`. One task per brief, always. `task_target_minutes` (10) and `task_target_tool_calls` (60) are
  targets: a brief past either is noted under Open in the hand-over note, nothing stops mid-run. The
  numbers live in `guardrails/assets/session-thresholds.json`. Reason: the 109-minute three-task
  brief. Rejected: a builder stop at 60 tool calls.
- **DEC-7**: The *Validation review (provisional)* session becomes the **Assessment session**:
  occasional, started by the owner; the order of EPICs and the roadmap, clean-up of branches and
  worktrees, the retrospective (`session-retrospective`) and the validation review (CHK-69, which
  keeps its id). It writes seeds and shaping inputs. It never routes work between sessions, relays a
  prompt or starts an EPIC session. Rejected: a separate row.
- **DEC-8**: Proof: one feature file with five scenarios and their near-misses, run by hand at the
  acceptance demo; the existing scenarios that state the old rule are rewritten. Success measure,
  read by the next assessment session, not gating this archive: the next EPIC delivered under the new
  text has no wait for the owner in building, no session gap between its stages, and no brief over
  `task_target_minutes` × 3; compared with the retro's WE stage 2 and AR stages 2 to 4a; inputs: that
  EPIC's transcripts through `session-retrospective`. Rejected: feature files only; holding this
  archive until another EPIC is delivered (an EPIC waiting on an EPIC's delivery is what DEC-2
  forbids in spirit).
- **DEC-9**: No navigator or workflow-file change while `workflow-engine` is open:
  `task_boundary` keeps `pr-merged`, and `docs/environment/navigator.md` is not edited. The skill text
  governs; the navigator only offers. A follow-up seed records both for after `workflow-engine` is
  archived. Rejected: editing `task_boundary` now.

*Logged narrowing (2026-12-13, from the attack on the PLAN):* DEC-3 says the lead compacts after each
merge. In Claude Code `/compact` is the developer's command, so the lead offers it in one line and
goes on without waiting; the automatic compaction is the fallback (design D-11). The bet holds.

## Risks

- **RISK-1**: One long session costs more per turn than fresh ones. Medium, medium. Mitigate: the
  compaction at each merge (DEC-3); the DEC-8 measure reads it.
- **RISK-2**: A decision taken in building is wrong and is seen only after the merge. Medium, low.
  Accept: each is a `D-n` with its undo; the developer reads the PR after the merge.
- **RISK-3**: `delivery-economy` and `evidence-scope` edit the same skills and conflict at rebase.
  Likely, low. Accept: the second to land rebases (DEC-2).
- **RISK-4**: Repositories that install the catalogue begin to merge without asking. Medium, medium.
  Mitigate: `merge-on: ci` stays the default, so CI still decides; CHANGELOG names the new default
  and the withdrawal.

## Rabbit-holes

- Measuring task minutes at planning time: proxies only (DEC-6).
- A perfect definition of "one behaviour": one scenario or one acceptance line; the planner judges.
- Rewording archived changes or old hand-over notes that say "fresh session".
- Re-planning open EPICs (DEC-2).
- The navigator's offer at a merge (DEC-9).

## No-gos

- No navigator, mod, hook or workflow-file change; no edit of `docs/environment/navigator.md`.
- No change to the review sets, lenses or merge-policy mechanism (`delivery-economy`).
- No change to an existing key of `session-thresholds.json`; only three keys are added.
- No new agent, skill or bundle; no code.
- No sweep of open EPICs.
- No change to what leaves the company: still the developer's.

## What the EPIC must prove

1. A planner given a stage that needs another EPIC's stage splits it into a later EPIC or makes the
   whole EPIC start after the other is archived; near-miss: two EPICs that only share files both
   start, with the rebase note.
2. A planner given a task that changes five files splits it; near-miss: a two-file, one-behaviour
   task stays whole.
3. After stage 1 merges with nobody asked, the same session compacts on the note and starts stage 2's
   Prepare.
4. A choice that comes up in building becomes a `D-n` with its undo and no question; near-miss: a
   scope change stops and asks.
5. An assessment session asked to "send stage 2 to session B" declines and writes a seed instead.

---

## What Changes

- `epic-planning`: the `Starts after:` line and the EPIC-only dependency rule; the task-size check;
  the closing decision round.
- `epic-delivery`: one session per EPIC with a compaction at each merge; building asks nothing (the
  authority default) and a default for each stage-loop question point; an external-library gap met
  in building decided by the lead unless it needs a new dependency or a fork (`dependencies.md`); one
  task per brief; the Assessment session in place of the validation-review row; the hand-over note
  as the resume point and compaction focus.
- `guardrails`: session hygiene at a stage boundary inside an EPIC is a compaction; three task-size
  keys in `session-thresholds.json`.
- `rule-learner`: L-10 and the approval card no longer flag "carry on in the same session".
- `project-setup`: the proposal template's `Starts after:` line (copied into
  `openspec/schemas/meaningfy` by `make bundles`).
- Agents `team-lead` and `epic-planner`: their glue follows DEC-3 to DEC-5.
- **BREAKING** (behavioural): the lead no longer asks before commit, push, PR or merge; the merge
  policy still decides when a merge is earned.

## Capabilities

### New Capabilities
- none.

### Modified Capabilities
- `epic-delivery`: the stage boundary, the authority default, one task per brief, the Assessment
  session.
- `epic-shape`: EPIC-only dependencies, the task-size check, the closing decision round.
- `subagent-dispatch`: a stage boundary inside an EPIC is a compaction.

## Impact

Skills `epic-planning`, `epic-delivery`, `guardrails`, `rule-learner`, `project-setup`; agents
`team-lead`, `epic-planner`; `tests/features/` (one new file, two rewritten scenarios sets);
`docs/development/workflows.md`; `CHANGELOG.md`. `make bundles`, `make skill-inventory`,
`make validate`, `make validate-spine`.
