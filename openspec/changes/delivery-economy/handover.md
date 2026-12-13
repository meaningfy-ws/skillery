# Hand-over: delivery-economy, stage 1 in progress

## Done
Branch `feature/delivery-economy-stage-1` (worktree `../agent-skills-de1`), draft PR #459 into
`develop`. Tasks 1.1 to 1.4 and the `stage-loop.md` part of 1.5 are committed and pushed:
`merge-ready.sh`, `tests/test_merge_ready.py` (20 cases, green), `stage-loop.md` (Prepare, T3,
step 6, check ledger), `agents/team-lead.md` and its feature. `make lint` green; full gates not run.

## Waiting
The owner chose to wait for `agent-runtime` stage 2 (#458), which also edits
`skills/epic-delivery/SKILL.md`, `skills/test-strategy/references/software.md` and `CHANGELOG.md`.
Touch no other file of the sibling sessions (workflow-engine stage 2, agent-runtime stage 2); if one
is needed, ask the owner.

## Open
- O-2, before task 3.8: the cost and approval of the baseline. Owner decides.
- O-4, before task 3.4: a stopping rule for a builder's task (`inputs/qa.md`, Q26). Owner decides.
- O-3 is answered; the rule pull request that restates P-0009 is not written.
- 1.4's accept ("no file says unless the grant names green full gates") holds fully only once
  `SKILL.md` *Authority* is rewritten in 1.5.

## Next
Once #458 has merged: rebase onto `develop`; finish 1.5 (`SKILL.md` *Authority* and Quick Start,
*Before you hand over*; the Full gates row in `software.md`), 1.6 (the unattended rule, run
`unattended-escalation.feature` by hand, note in `evidence/acceptance.md`), 1.7 (CHANGELOG,
`make bundles`, `make skill-inventory`, `make validate`). Then full gates, the LARGE review set,
the checker, this note re-written last, and ask the owner before merging. If `develop` moves
before the merge, rebase and run `make validate` again.

## Prompt
Act as the team lead. Continue stage 1 of openspec/changes/delivery-economy from its handover.md,
in the worktree ../agent-skills-de1, once PR #458 has merged. Commit and push freely; ask me before
merging. Bring O-2 and O-4 to me; do not decide them.
