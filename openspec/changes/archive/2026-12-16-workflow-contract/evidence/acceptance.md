# Acceptance: workflow-contract

Date: 2026-12-16. Decided by: the owner (developer).

## What was shown

The acceptance report (`acceptance-report.md`, PR 647): the two local @manual scenarios run on the
head of `feature/workflow-contract`.

- `claude plugin validate` passed on all 9 bundles; eight print one warning about symlinks, none about `dependencies`.
- A throw-away install of `meaningfy-sales@meaningfy-skillery` pulled in `meaningfy-core` and `meaningfy-consulting`, all enabled.
- `make lint` exit 0 with the five workflow checks blocking.

Not run: the desktop @manual scenario "A synced copy keeps the bundle enabled" (OQ-8); it stays with
the owner before the next release.

## Verdict

accept workflow-contract (the owner's answer, 2026-12-16).
