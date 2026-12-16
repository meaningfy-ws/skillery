# Acceptance: hook-driven-sessions

- **Decided by:** the owner, 2026-12-16.
- **Verdict:** accept.
- **What was shown:** the acceptance report, `evidence/acceptance-report.md` (PR #601): what both stages delivered (PR #598, PR #600), the nine decisions to vet, the open items.
- **Demo:** not run. The EPIC is SMALL, so the demo was offered, not mandatory. The hooks are not in a release yet (v4.1.3 has no `stop-gate.py`), so the `@manual` feature `tests/manual/merge-starts-next-stage.feature` could not be run. The owner accepted without it.
- **Still owed by the owner (D-11):** after the release, install the hooks from `docs/environment/orca-bot.md`, run that feature, and add the run (scenario, pass or fail, date, environment) to this file.
- **Questions Q1 to Q6 of `design.md`:** the owner's acceptance accepts the recommendations in section 4 of the report.
