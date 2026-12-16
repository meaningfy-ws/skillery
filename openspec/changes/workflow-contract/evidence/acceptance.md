# Acceptance: workflow-contract

Date: 2026-12-16. Given by: the owner, by the reply `accept workflow-contract`.

## What was shown

The acceptance report (`evidence/acceptance-report.md`, PR 647): the schema and the nine migrated
workflow files, five blocking lint checks, and the demo of section 5 (`claude plugin validate` on all
nine bundles, a throw-away install that pulled in its two dependencies, `make lint` at exit 0).

## Verdict

Accepted. The decisions of section 4 stand as recommended (DEC-2 to DEC-23, D-9 to D-20, and the
`none_yet` placeholder opponents).

## Still the owner's, before the next release

- OQ-8: the @manual scenario "A synced copy keeps the bundle enabled", on the desktop app.
- RISK-7: every non-core bundle now pulls in core; the owner approves before release.
- Issues 574 and 641 stay open for the review findings under the floor.
