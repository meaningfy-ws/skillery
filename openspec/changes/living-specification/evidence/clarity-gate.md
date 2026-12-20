# Clarity gate: living-specification

run 1, 2026-12-20, 8.9/10, pass (gate-runner, independent reader; accepted at 8.8, R-0005)
run 2, 2026-12-20, 9.1/10, pass (planner, inline, the run 1 gaps only)

After run 2, 2026-12-20: `design.md` Invariants (INV-1) and `tasks.md` task 1.5 and Roadmap changed for cross-check findings F7 and F11c (`evidence/decisions-log.md`); no new gate run was made.

## Run 1 gaps and their handling

- Gap 1, D-6 used the wrong key name: fixed, now `claim_patterns`.
- Gap 2, the acceptance had no owner and no feature: fixed. The lead records it in `evidence/acceptance.md`; it is a manual trial run with no Gherkin feature (DEC-9).
- Gap 3, the spec's question 3 had no appetite limit: fixed, with a `MEDIUM` scenario added.
- Gap 4, DEC-4 and DEC-5 repeat the spec's wording: left as it is. The proposal gives the reasons for each decision; the spec holds the normative text.
- Gap 5, RISK-4 and RISK-5 are only "Proposed": left open for the owner's closing round. The planner does not accept a risk on the owner's behalf.
- Gap 6, task 1.2's grep exit codes: fixed.

## Skipped

The developer's scenario sign-off was skipped under standing rule R-0033 (no scenario sign-off by the developer), 2026-12-20.
