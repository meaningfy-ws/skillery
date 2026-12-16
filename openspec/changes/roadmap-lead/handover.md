# Hand-over: roadmap-lead, stage 4 done (2026-12-16)

## Done
- Tasks 4.1 to 4.3: `skills/epic-delivery/scripts/lead-precheck.py` checks the base, the daily cap, the live
  set and the plan PR rule (each check read on the fetched `pull/<n>/head`), prints one item line and
  logs the attempt before it prints; any failure is exit 2 with one line. Tests: `tests/test_lead_precheck.py`
  (INV-2 and INV-3 examples) and `tests/test_lead_precheck_adversarial.py`.
- Task 4.4: `skills/epic-delivery/references/roadmap-lead.md` (the session, the plan PR, the stop, the owner's
  three Prompts) with one pointer from `SKILL.md`.
- Task 4.5: the stage loop's Prepare claims first; `epic-planning` logs `closing round · answered` and
  releases the claim before the draft PR.
- Task 4.6: `merge-ready.sh local-gates` refuses a note whose `## Open` is not `none`, naming the question.
- Not a small stage (about 300 added lines): one reviewer (correctness and design), one checker and one
  tester ran. Gates: `make validate` green on `2136d2a`, run once.

## Decided since the PLAN
- The three stage 4 entries of `evidence/decisions-log.md`: the stage ran with review, check and tester;
  the fork-PR hole, the unlogged attempt and the tracebacks were fixed; four review notes stay under the
  floor, one line each in the second entry.

## Open
None.

## Next
Stage 5 of `tasks.md` (the close; task 5.1 first). Take the worktree claim at Prepare with
`worktree_claim.py take stage --task 5.1`.

## Prompt
Start on opus (guardrails §5). Act as the team-lead of stage 5 of openspec/changes/roadmap-lead: read
handover.md and tasks.md, load epic-delivery, and follow its stage loop from task 5.1.
