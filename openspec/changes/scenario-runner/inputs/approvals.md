# Spend approvals (design D-2)

One dated row per approval the owner gives, before any run that spends on a model. No agent writes a
row (X-7); the owner adds `A-1` and `A-2` (OQ-1, OQ-2). The runner reads only this file.
Exception: `A-1` and `A-2` were each written by an agent once, on the owner's written instruction (D-26).

| Date | Id | Scope | Models | Runs | Cap USD | Ceiling USD |
|---|---|---|---|---|---|---|
| 2026-12-15 | A-1 | shape-lint-size | claude-sonnet-5-5 | 3 | 8 | 24 |
| 2026-12-15 | A-2 | shape-lint-size, small-plan-one-task | claude-sonnet-5-5 | 12 | 5 | 30 |
