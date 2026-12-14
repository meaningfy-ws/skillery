# Hand-over: commercial-portfolio, written 2026-12-14 at the end of the first leg of stage 1

## Where it stands

- Stage 1, tasks 1.1 to 1.5 and 1.7, is built and reviewed (checker: pass; the two grouped
  review runs: findings fixed). Gates on the branch: `make lint` OK, full pytest 1971 passed and
  1 xfailed. `make validate` and `make validate-spine` were green before the review fixes and are
  to be run again before the PR.
- Branch `feature/commercial-portfolio-stage-1`, worktree `.worktrees/commercial-portfolio`,
  pushed, no PR yet.
- **Open: 1.6 (checkpoint C-1).** The owner places document 1 where offerings live and says the
  date and the location class (Drive, Confluence, an offerings repository; never the URL). Until
  then no PR: stage 2 may not delete a passage from skillery (D-7).
- Document 1 (`offering-current.md`) was drafted in the session scratchpad, which may be gone. It
  is not in git and must never be committed. If it is lost, redraft it from the passages of
  `inputs/split-2026-12-05.md` that are marked package, with `MISSING: owner to fill` for every
  field without a source.

## To finish stage 1

1. Record the C-1 date and location class in a new file under `inputs/` (no URL); tick 1.6.
2. Run `make validate` and `make validate-spine` in the worktree (it has `.venv` and
   `node_modules` symlinked to the main checkout; both are ignored by git).
3. Commit (`type: summary`, Why, What, Trace; no AI attribution), push, open the PR into
   `develop`, merge. The PR body lists the navigator's recorded deviation: the stage 1 commits were
   made without loading the test-driven-development skill (the test was written first by hand).

## Before stage 2

Stage 2 touches `proposal-writing`, `decision-package`, `test-strategy/references/generic-writing.md`
and `tests/trigger_probes.yaml`. Re-check them against the sessions running alongside
(`review-restructure`, `role-rules`, `evidence-scope`, `evaluate-catalogue`, the defect sweep);
if one clashes, ask the owner. Read the drift note at the top of `tasks.md`: 2.2 keeps the
`## Review profile` section of `proposal-writing` (pinned by `tests/test_generic_task_profiles.py`),
the price-trace row is now at `SKILL.md:91`, and CHK-91's frame wording is in
`test-strategy/references/inventory.md:104`.

## Still waiting on the owner

- 1.6 (above).
- 0.2, the Luxembourg SME package, which blocks stage 4 only.
- Scenario sign-off before stage 4: on `develop` it still stands (provisional); the
  `review-restructure` change may retire it, so check at stage 4 start.
