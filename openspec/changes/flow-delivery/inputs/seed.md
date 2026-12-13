# Seed: flow delivery (the owner, 2026-12-13)

Created at the owner's request ("yes, create flow-delivery as a separate epic"). Not yet shaped:
the shaping session writes `proposal.md` from this seed with `epic-planning`.

## The owner's words

- "we need to get rid of this logic of planning interdependencies … smooth processes, not mutually
  waiting sessions"
- "the PRs must flow, not waiting"
- "epics stages shall not block each other; it is okay for epics to wait for one another but not
  stages/steps … another planning strategy is necessary"
- How to identify oversized tasks and avoid giving them to one subagent.
- "Shall we then drop the idea of a lead session? or … we just start it from time to time to do
  assessment, but not opened to actually lead the work?"
- "usually in the implementation/building phase there shall be no questions" (now rule P-0010).

## Evidence

`../../archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md`: waits for the owner, stages waiting for other
EPICs' stages, a three-task brief running 109 min, the review acceptance rate.

## Seeds for the solution (the coordinator's recommendations, accepted 2026-12-13)

1. Dependencies are planned between EPICs only. A stage never waits for another EPIC's stage: an EPIC
   that needs another's output either waits as a whole (starts after the other is archived) or is
   split so the dependent part becomes its own later EPIC.
2. One session runs an EPIC from the first stage to the archive; stages follow each other without
   a hand-over to a new session or the owner.
3. Stage PRs merge on green local gates and a done review, with nobody asked (P-0009, P-0010).
4. Decisions are batched at the end of planning; building asks nothing.
5. Task size caps: one task per implementer brief, about 10 min or 60 tool calls; a task touching
   more than about 3 files or with a HIGH impact result is split at planning time.
6. The coordinating session becomes an occasional assessment session (roadmap, clean-up,
   retrospective), not a router of work between sessions.

## Boundary with neighbours

- `delivery-economy` owns the review structure (its stage 2) and the merge policy mechanism (its
  stage 1, done); this EPIC owns the planning shape, the session model, question timing and task
  size. Both edit `epic-delivery`: neither waits, whichever lands second rebases.
- `workflow-engine` owns the navigator and the workflow files; this EPIC changes skill text only
  until `workflow-engine` is archived.
- `evidence-scope` edits `epic-delivery` and `guardrails` too: same rebase rule.
