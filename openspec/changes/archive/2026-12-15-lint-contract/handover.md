# Hand-over: lint-contract, after stage 2

## Done
Stage 2 (tasks 2.1-2.3: the `probe_coverage` check SK-2 on the contract, retirement of `trigger_probe_report`, the "Adding a check" doc and CHANGELOG line), PR merged by the merge command after this note. Full gates green at 8e7b8e46 (make validate-quiet, make validate-spine 70/70; make lint 3.1 s). Epic-end review (correctness, design): 0 Critical. Checker: 8 of 11 items met first time; the unmet and unclear items were fixed once, see D-14.
Merged PRs of this EPIC: 561 (stage 1), 563 (stage 2).

## Decided since the PLAN
D-13 (synthetic tree gets a `trigger_probes.yaml`, snapshots unchanged) and D-14 (checker fix pass), in design.md, Delivery decisions. Under the floor, not fixed, listed in https://github.com/meaningfy-ws/skillery/issues/564: private `lint._skill_dirs`/`_procedures` reuse and robustness of a malformed probes file; CHANGELOG wording on the now-blocking missing probes file; the stage 1 leftovers of D-12.

## Open
None blocking.

## Next
The EPIC close (accept, docs, archive): this was the last build stage. Start with the acceptance report: `evidence/acceptance-report.md` does not exist yet. Read first: proposal.md, design.md `Succeeds when`, and this note.

## Prompt
Act as the coordinator of the lint-contract close. Branch feature/lint-contract, worktree lint-contract, brought up to date with origin/develop. Load epic-delivery. Prepare the owner's acceptance report (evidence/acceptance-report.md) and open one close PR `docs: lint-contract acceptance report`, then stop until the owner answers `accept lint-contract` or `reject lint-contract: <what is wrong>`. Check gh pr list before starting.
