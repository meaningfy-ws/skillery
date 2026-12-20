# Acceptance: living-specification

- Date: 2026-12-21
- Shown: `evidence/acceptance-report.md` (close PR #775): cold read 0 of 6 before, 6 of 6 after; `technical-writing` no longer names the memory file.
- Verdict: accepted. The owner merged the close PR #775 on 2026-12-20 (23:14 UTC), which this lead takes as `accept living-specification`.
- Trial of the `@manual` feature (RISK-4), 2026-12-21, run by a worker with the `epic-planner` agent on real open seeds, prompts that did not mention fit, read-back or the skill:
  - Run 1, issue #768: invalid. The planner read `seed-intake.md` from the installed 4.5.0 plugin copy, which predates the fit pointer; no `fit:` line. Not counted.
  - Run 2, issue #765 (worktree skills): scenario 1 PASS. Written unprompted in `inputs/qa.md`: `fit: 4 · development · consulted: catalogue-architecture, use-cases, specs roadmap-lead and roadmap`.
  - Scenario 2 (read-back): not exercised. Its precondition is that the owner has read an artefact derived from the owner's story; no owner read one in these runs, and `epic-planning` has no read-back pointer by design (DEC-7: `architecture` only). Not a failure.
  - Decision D-4 (`evidence/decisions-log.md`): the archive goes on scenario 1; scenario 2 is carried as an owner todo for the first architect session with a derived artefact.
