# Hand-over: orchestrate-external-skills, after stage 4

## Done
Stage 1 (PRs #266, #302); 2a #460; 2b #461; 3 #471. Stage 4 (tasks 4.1 to 4.4, 4.5 up to its pull
request): the D-16 proofs, run with `claude -p --model sonnet` in fully isolated scratch homes.
- Routing: pass, 9 of 9, after two description fixes and the missing-skill wording (D-47).
- Overrides: fail, 1 of 12. A directly named external skill loads alone (D-48, RISK-16).
- Triggers: 3 of 6 sets pass, one run per query, scored in Langfuse (`skillery-trigger-sets`,
  experiments "oes-stage4 before/after"). `sales-qualification`, `cosmic-python` and
  `technical-writing` fire less with the externals installed (D-49, D-50, RISK-17).

UC-W13 is `covered` (kept by the owner). Two grouped reviews found no Critical; light chores were
fixed and the rest is under the floor (D-51). About 31 USD was spent of the 70 USD cap.

## Decided since the PLAN
D-17 to D-27 (`evidence/delivery-log.md`), D-28 to D-45, and D-46 to D-51 (stage 4).

## Open
- Demo 4 (D-37): the owner reads one routing, one override and the trigger table from
  `evidence/proof-*.md`. Demo 2b rides on it (`evidence/acceptance-2b.md`).
- Before archiving: tasks.md *Verification* asks that the three proofs pass, but two fail. The
  owner accepts them as RISK-16 and RISK-17 with their follow-ups, or the archive waits.
- Follow-ups, each its own change:
  - A hook EPIC that injects the overrides when an external skill loads (RISK-16). It should
    revisit the description clause of D-48 (D-51 L5-W1).
  - Sharpen the descriptions of `sales-qualification`, `cosmic-python` and `technical-writing`,
    each with a probe, confirmed with three runs per query (RISK-17).
  - Carried from stage 3: L3-S6, L3-W1, DEC-23 (trim `design.md`).
- `evaluate-catalogue` task 0.3 will rewrite the trigger section of `tests/evals/README.md`. Keep
  its subsection "Trigger sets on the real skills, scored in Langfuse", or move it with the
  tools `tools/trigger_run.py` and `tools/trigger_upload.py`.
- If draft PR #467 lands, the lens ids (L1 to L5) in this change's text are renamed.

## Next
Merge the stage-4 PR on the owner's yes, then tick 4.5. Run demo 4 and record it in
`evidence/acceptance-4.md`. Settle the archive question above, then archive with
`spec-stewardship`.

## Prompt
Act as the team lead. Close openspec/changes/orchestrate-external-skills from handover.md:
demo 4, the archive decision, then archive.
