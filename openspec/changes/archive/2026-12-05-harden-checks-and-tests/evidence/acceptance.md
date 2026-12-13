# Acceptance record: harden-checks-and-tests

## Scenario sign-off (task 1.0)

- **What was signed off:** the spec scenarios of this change, in `specs/quality-checks`,
  `specs/code-principles-governance`, `specs/catalogue-governance`, `specs/epic-delivery`,
  `specs/pr-review-modes` and `specs/test-strategy`, as merged into `develop` with the gated PLAN
  (PR #220, commit f966528).
- **Who:** the developer (the repository owner).
- **When:** 2026-11-14.
- **Verdict, in the developer's words:** "yes i accept everything", in answer to the lead's note
  that task 1.0 needed the sign-off of these scenarios.

Delivery had not started when this was recorded; it starts at task 1.1.

## The two open proposals of task 1.0

- **When:** 2026-11-15, at the start of the stage 1 tool side.
- **D-26:** confirmed, with the type named "Quality check" (design D-36).
- **D-24:** confirmed: stage 3 runs the old and the new tester brief once each and compares them.

## Re-sign-off after the tool side (PR #253)

- **When:** 2026-11-15, after the tool side merged (PR #246).
- **What:** the requirement renamed *A quality check is an executable rule and carries no rule
  text* (`catalogue-governance`), and five new scenarios of `quality-checks`: a `.yml` rule file;
  an external-source entry that would write outside its folder; a file-wide `noqa` without a
  reason; a network call in a unit test; the same call in an integration test.
- **Verdict:** the developer chose "Sign off all".

## Re-sign-off after the re-shape of 2026-12-03 (task 2.1)

- **When:** 2026-12-04, at the start of stage 2.
- **Who:** the developer.
- **What:**
  - `specs/epic-delivery`, ADDED *The adversarial tester works by stated methods*: *A stage that
    changes a parser*; *A stage with an OpenAPI contract*; *A report without property rows*; *A
    stage without Python code*; *An invariant already proven*.
  - `specs/epic-delivery`, MODIFIED *A stage's adversarial tests are distilled before the stage
    merges*: its eight scenarios, the new one being *A property already proven by a kept test*.
  - `specs/code-principles-governance`, MODIFIED *The testing checklist carries the rules that
    keep a suite small and quick*: *Where to stop*; *Rules that fail through one branch*; *A
    property and its examples*; *Examples rows in one class*; *Coverage below the floor*.
  - Noted as removed: the `pr-review-modes` delta and its scenarios (DEC-17, D-57).
- **Verdict:** the developer chose "Sign off all".

## Acceptance demo (task 3.11)

- **When:** 2026-12-05, after stage 3 merged (PR #430), on `develop` at `5d636db`.
- **Who:** the developer.
- **What was shown:** the three proofs of DEC-15 (D-13).
  - Proof 1: `tests/test_quality.py` and `tests/test_quality_properties.py`, run at the demo:
    193 passed, 5 skipped (tools not installed on this machine).
  - Proof 2: `evidence/tester-report.md`. The old and the new brief found the same finding; the
    new wrote 20 tests against 39 and named the tests already proving its rows. D-58's acceptance
    was met only after the sort: four R2 properties repeated TC-07.
  - Proof 3: `evidence/sample-project.md`. `make check-architecture` on mapping-suite-sdk failed
    (no exhaustive contract, four ignored imports without a decision comment), then passed after
    the adoption steps (10 contracts kept, 0 broken).
- **Verdict:** the developer chose "Accept".
