# Acceptance demo

Run by the lead on 2026-12-13, in the session that delivered stage 1 (PR #491) and closes the EPIC,
per D-16. `tests/features/flow-delivery.feature` is `@manual` and has no step definitions, so each
scenario is walked by hand against the merged skill text (develop at facad2b8). Two scenarios are
also shown live by this session itself. The developer's acceptance is read after the archive merge;
a rejection opens a fix stage, as D-16 says.

| Scenario | How | Verdict |
|---|---|---|
| Proof 1: a planner orders EPICs, never stages (both rows) | Text: `epic-planning` step 6, "EPICs depend on EPICs, never stages on stages" (split off or `Starts after:`; same-file EPICs both `none`, second rebases); hand-over row "Stages wait on stages"; the proposal template's `Starts after:` line | Holds |
| Proof 2: oversized task split before the gate (five files / two files) | Text: `epic-planning` Derive, "An oversized task is split at planning time", bound by `task_max_files` = 3 in `session-thresholds.json`; `test_task_size_keys` green | Holds |
| Proof 3: a stage merges and the same session goes on | Live: PR #491 merged by `merge-ready.sh local-gates` with nobody asked; the lead offered `/compact` in one line and went on to this close in the same session. Text: `epic-delivery` *Sessions*, `stage-loop.md` step 6 | Holds (dogfooded) |
| Proof 4: a choice in building is a `D-n`, a scope change is a question | Live: D-12 to D-15 were taken without asking. Text: `epic-delivery` *Questions to the developer* (asks only a scope change or a breaking change) | Holds (dogfooded, row 1) |
| Proof 5: the assessment session assesses and routes no work | Text: `epic-delivery` *Sessions*, Assessment row (order, retrospective, no work routed; findings go as a seed or a note); `verification-validation.md` | Holds |
| RISK-5: a stage that cannot finish stops | Text: `epic-delivery` *Questions to the developer* (the stops); `stage-loop.md` step 4 (one fresh fixer, then a stop); `team-lead` Glue 2 | Holds |
| The grant and the question points (withdrawn grant / HIGH impact) | Text: `epic-delivery` *Authority* (withdrawal per EPIC); `stage-loop.md` Prepare (HIGH splits the task as a `D-n`); `AGENTS.md` GitNexus bullet | Holds |
| The last stage merges and the same session closes the EPIC | Live: this session runs the demo, the docs decision and the archive. Text: `epic-delivery` *Sessions* | Holds (dogfooded) |
| One task per brief (three tasks / a long run) | Text: `epic-delivery` *The team* ("exactly one task of `tasks.md` per brief"); `stage-loop.md` Build (the target note, run not interrupted) | Holds |
| A library gap by owner and timing (four rows) | Text: `epic-delivery` *Libraries*; `dependencies.md` (known at planning to the closing round; met in building a `D-n`; a fork, new dependency or upstream contribution asked) | Holds |
| Planning closes with one round | Text: `epic-planning` step 8, its five items including the merge policy when none is named | Holds |
| Session hygiene at a stage merge and at the archive | Text: `guardrails` §6, the task-boundary bullet and "a stage merge is a compaction, not a fresh session" | Holds |
| A restart-per-stage candidate rule is flagged | Text: `rule-learner` L-10; `approval-card.md` row 7 | Holds |

Not shown here: a planner session or an assessment session run end to end (Proofs 1, 2 and 5 are
text walks). The DEC-8 measure is read by the next assessment session (`tasks.md`, *Close*).
