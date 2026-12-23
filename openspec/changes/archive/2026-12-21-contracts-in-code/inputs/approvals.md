# Owner approvals for paid runs (D-7)

The scenario runner reads the ledger below (`tests/scenarios/README.md`, *The approval row*); every
line that starts with a pipe must be a ledger row, so the trigger-run approvals are kept as a list.

| Date | Id | Scope | Models | Runs | Cap USD | Ceiling USD |
|---|---|---|---|---|---|---|
| 2026-12-21 | A-1 | misplaced-contract | claude-sonnet-5-5 | 1 | 3.00 | 3.00 |

**A-1, task 4.4**, lens run of scenario `misplaced-contract/`, one session. Owner, item 148,
2026-12-21: "Approve, cap 3 USD (my estimate, one session)".

Approvals for task 4.1, the trigger set `tests/evals/triggers/design-by-contract.json`, 10 + 10
queries, `--ablation with-without` on `claude-haiku-5-5` (spend recorded in `evidence/trigger-run.md`):

- 2026-12-21, owner: `answer contracts-in-code: approved 4.1`.
- 2026-12-21, owner, item 148: "raise the cap by 0.5 USD and run 5 runs per query on the original
  description"; cap 1.25 USD in total (0.658 spent, 0.592 left).
- 2026-12-21, owner, item 148: "rework the description to cover the two stable misses, then one
  5-run rerun, cap +0.7 USD"; cap 1.95 USD in total (1.2125 spent, 0.7375 left).
