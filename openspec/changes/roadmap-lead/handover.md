# Hand-over: roadmap-lead, stage 3 done (2026-12-16)

## Done
- Task 3.1: `tools/roadmap/queue.py`, `startable(repo, doc, found)` yields `ready`, `next` and `close`
  items in group then yaml order, plus the ids being built; the INV-1 property and the named examples
  are in `tests/test_roadmap_queue.py`.
- Task 3.2: `python -m tools.roadmap next [--json] [--repo PATH]` (exit 0, 1, 2); every other argv is
  unchanged. On this repo it prints the five items now startable.
- CI fix: `worktree_claim.read_claim` also catches `RecursionError` (Python 3.11 raises it on a
  claim file of 5000 `[`), which failed the stage 2 test in CI only.
- Small stage: no reviewer or checker, the full gates are the check. Gates: `make validate` green, run once on the merge of `develop`.

## Decided since the PLAN
- The two stage 3 entries of `evidence/decisions-log.md`: stage 3 ran as a small stage; a `## Next` task is the
  first `n.m` that `tasks.md` shows unchecked, and a deferred or waiting EPIC is not `next`.

## Open
None.

## Next
Stage 4 of `tasks.md` (the lead's loop; task 4.1 first). Take the worktree claim at Prepare with
`worktree_claim.py take stage --task 4.1`.

## Prompt
Start on opus (guardrails §5). Act as the team-lead of stage 4 of openspec/changes/roadmap-lead: read
handover.md and tasks.md, load epic-delivery, and follow its stage loop from task 4.1.
