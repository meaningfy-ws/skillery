# Acceptance: economy-rules

- **Shown:** the acceptance report in [`acceptance-report.md`](acceptance-report.md): the catalogue of 51 requirements with its data test, the reader criteria taken from the owning skill's Review profile, and `docs/development/token-economy.md`. Result on the automated checks: pass (35 tests passed over the three new test files).
- **Not shown:** no `@manual` demo was run. No `@manual` scenario exists for the touched features, and a live agent run spends model tokens, which R1 puts behind the owner's acceptance. The live behaviour of the drafting agents is therefore not demonstrated.
- **Verdict:** accepted by the owner on 2026-12-15, answering "accept economy-rules" on the Orca item "Deliver economy-rules stage 3 (the doc and the method)". The acceptance covers the decisions DEC-3 to DEC-17 (taken by recommendation) as listed in the report.
- **Exception recorded:** `guardrails` is over its size budget, 25,408 bytes against 24,576 (excess 832), under the one `over_budget` entry in `skill-budget.yaml` that cites this EPIC and the `core-lean` follow-up.
- **Date:** 2026-12-15
