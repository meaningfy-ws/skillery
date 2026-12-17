# Q&A record: roadmap-lead

Secondary, never groomed. One round on 2026-12-16, the owner present. Owner's brief: "analyse the
three bot related epics (see other branches if anything related exists) and merge into one epic
that can clearly manage the epic delivery based on roadmap"; then "we want a roadmap-driven lead".

Read at intake:

- the seed `seeds/bot-findings-2026-12-16.md` (the three automations, gaps G1 to G7);
- `orca-binding` (proposal, design, tasks, `inputs/reshape-2026-12-16.md`);
- `branch-discipline` (proposal, design, tasks; its branch `feature/branch-discipline` holds nothing
  `develop` lacks after the merge of `lean-shaping-planning`, PR #615);
- the roadmap rows `acceptance-report` and `next-session-note` (no change folder);
- `docs/environment/orca-bot.md` (`SOUL.md`, the three automation prompts);
- `tools/roadmap/derive.py` (`ready`, `starts_after_line`, `handover_state`);
- `skills/epic-delivery/scripts/merge-ready.sh`;
- the lean templates and `skills/epic-planning` after `lean-shaping-planning`;
- every remote branch, for change folders about the bot: none beyond the two above.

## Round 1

## Q: Which EPICs merge
- Asked because: `orca-binding` and `branch-discipline` each design a claim, the bot's rules live in
  three places, and `branch-discipline` leaves "the bot that takes EPICs from the roadmap" to a
  later EPIC.
- Options: `orca-binding` and `acceptance-report` only, `branch-discipline` first (recommended); all
  three whole; the bot parts of `branch-discipline` only.
- Answer: all three whole, VERY LARGE, accepting the re-plan of a gated EPIC.
- → DEC-1

## Q: The stage under Orca workers
- Asked because: `orca-binding` stage 2 (worker specs, Orca decision gates) is about how a stage
  runs, not which EPIC runs next.
- Answer: defer it (recommended).
- → DEC-2

## Q: The red `develop`
- Asked because: the hand-over commit makes the generated roadmap stale and `merge-ready.sh` lets it
  through (seed, section 2.2).
- Answer: a direct PR now (recommended).
- → DEC-4

## Q: How far the lead goes alone
- Asked because: G1, nobody merges a plan PR that already holds a gated PLAN.
- Answer: up to the acceptance report (recommended): it merges the gated plan PR, starts stage 1,
  runs every stage, stops at the report; deferred groups are never started.
- → DEC-3

## Decided by recommendation (R-0027), to validate

The owner was not asked these; each is recorded in `proposal.md` with its reason.

- The roadmap as the only queue, read by a command (DEC-5).
- One automation prompt for both triggers (DEC-6).
- One claim, the worktree claim (DEC-7).
- The plan PR rule, "not a draft" as the owner's consent (DEC-8).
- `roadmap-lead` takes `orca-binding`'s MVP row; `roadmap-dates` now starts after it (DEC-15).

## Invariants (proposed, confirmed at planning)

- **I-1** At most one live claim per EPIC worktree (`branch-discipline` I-5). Holds: the tick finds
  the event session's claim and starts nothing. Breaks: two leads on one EPIC.
- **I-2** The lead starts nothing that `next` does not print. Holds: an EPIC in `deferred-epics`
  never starts. Breaks: a proposal's prose `Starts after:` line starts an EPIC the roadmap holds back.
- **I-3** `next` prints an EPIC for stage 1 only when it is listed in an active group, its PLAN is
  gated and every `starts_after` id is archived. Holds: `roadmap-dates` waits while this EPIC is open.
  Breaks: an EPIC with two dependencies starts after the first is archived (G3).
- **I-4** Nothing merges that holds an open owner question or a failing local gate. Holds: a
  plan PR still a draft stays open. Breaks: the lead merges its own acceptance report.
- **I-1 to I-4 of `branch-discipline`** (one branch and worktree per live EPIC, every remote branch
  accounted for, no deletion of unique work, regenerated roadmap pages) carry over unchanged.

## Risks (proposed)

- **RISK-1** The lead starts the wrong EPIC because the roadmap is stale or wrong. Medium, rework.
  Mitigation: `next` derives from the files, never from the page; the owner's yaml order is the order.
- **RISK-2** Two EPICs delivered at once edit the same files. Medium, a rebase. Mitigation: the live
  cap (2) and the "second to land rebases" rule.
- **RISK-3** The tick needs a bot automation with a schedule and a precheck (spike). Medium. If
  refuted, the tick is cut by a logged re-shape; the event and a manual Prompt remain.
- **RISK-4** VERY LARGE delays `roadmap-dates` and the first unattended EPIC start. Certain, delay.
  Accepted by the owner's choice of DEC-1.
