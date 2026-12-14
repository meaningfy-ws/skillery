# Review cost: review-restructure

Task 3.1 (D-5). A fresh digest outside the repository over 14 days of sessions, then
`epic_report.py`, on 2026-12-14. Counts only. Old ids are reported under the new lenses (D-4):
L1 is `security`, L2 is `correctness`, L3 to L5 are `design`.

## Rows from `review-cost.tsv`

| stage | role | lens | runs | units | cost (USD) | findings | accepted | critical |
|---|---|---|---|---|---|---|---|---|
| 1 | reviewer | correctness | 1 | 138619 | 0.31 | 7 | 0 | 0 |
| 1 | reviewer | design | 3 | 191117 | 0.43 | 10 | 0 | 0 |
| 1 | reviewer | security | 1 | 138619 | 0.31 | 3 | 0 | 0 |
| 1 | checker | - | 2 | 358200 | 0.89 | 5 | 2 | 2 |
| 2 | reviewer | correctness | 1 | 263795 | 0.00 | 6 | 0 | 0 |
| 2 | reviewer | design | 3 | 359743 | 0.00 | 13 | 0 | 0 |
| 2 | reviewer | security | 1 | 263795 | 0.00 | 1 | 0 | 0 |
| 2 | checker | - | 1 | 117356 | 0.00 | 1 | 1 | 1 |
| 2 | tester | - | 1 | 257529 | 0.00 | 7 | 1 | 1 |
| 2 | late (tester) | correctness | 1 | - | - | 0 | 1 | 1 |

Total over the marked rows and the two unstaged rows below: 19 runs, 2,613,864 units, 1.95 USD,
90 findings, 5 accepted, 5 critical.

Recall per lens: `correctness` 0.00 (0 of 1), `design` and `security` none (no late Critical).

## Corrections from the lead's record

- Stage 2 `correctness`: the PR #504 lead line is `findings=6 accepted=2 critical=2` (L2 C1 and
  L2 W3, raised to Critical). The digest did not join that line to its round, so the row above
  shows 0. With it, `correctness` recall is 2 of 3 (0.67), and the miss below still stands.
- Stage 2 cost reads 0.00: the digest has no price for the model used, so only units count.
- Two unstaged rows (`stage=-`): `reviewer correctness` 2 runs, 283241 units, 26 findings, and
  `reviewer design` 2 runs, 241850 units, 11 findings. These are the reviewer runs of the task 2.9
  `@manual` report-cap scenarios. They are acceptance runs, not stage reviews, so they count toward
  the cost only.

## Signals

- `RECALL MISS: review-restructure stage=2 lens=correctness source=tester`. The tester's F2, which
  counted an unfound merge base or a malformed `--numstat` row as 0, was not found by the
  correctness run. It was settled in `design.md` as DD-13.
- No `SKIP MISS`: no stage skipped its review.
