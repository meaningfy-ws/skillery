# Acceptance: workflow-engine

**Skipped.** The demo (`tests/features/workflow-engine-orca-demo.feature`, the six proofs of
`proposal.md`) was not run.

- **Who:** the owner (developer), in the delivery session.
- **When:** 2026-12-13.
- **Decision, verbatim:** "skip the Orca demo, archive it".
- **Why:** no reason given.
- **Against the method:** `epic-delivery` makes the demo mandatory at LARGE; the lead flagged the
  conflict and the owner chose to skip.

What stays unproven live: proofs 1, 4 and 5 in Orca; the `PostToolUseFailure` event name; DD-5
(Orca hides `systemMessage`); the 300 ms budget measured through `hook.mjs`. The automated evidence
is the stage 4 gate report (PR #494: `make validate` exit 0, `make validate-spine` 61/61) and the
checker's 14 of 14.
