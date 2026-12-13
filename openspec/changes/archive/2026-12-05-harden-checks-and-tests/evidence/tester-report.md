# Proof 2: the tester's report, old brief against new (IT-07)

Task 3.9, DEC-15 proof 2, D-58, D-68. Two runs on 2026-12-05, both right after task 3.2's commit
(`587c422`, the riskiest task), on its diff only, with the same four rows (the PLAN has no
`## Invariants`):

- **R1** D-11: fail when no `layers` contract has `exhaustive = true` with the root package among
  its `containers`.
- **R2** D-11: fail an `ignore_imports` or `exhaustive_ignores` entry with no decision comment
  directly above it, `file:line: entry: reason`, exit 1.
- **R3** Error matrix: a missing `.importlinter` exits 2 with a message.
- **R4** Error matrix: `lint-imports` fails on a top-level module no layer lists.

The old brief is `evidence/tester-brief-before.md`; the new one is `epic-delivery`'s
`team-and-briefs.md` § *Adversarial tester* on `develop` at `31faecd`.

| | Old brief (comparison run) | New brief (the stage's tester) |
|---|---|---|
| Properties stated | R1, R2, R3 as Hypothesis properties and examples; R4 none (import-linter's own message, left to the scaffold run) | R1, R2, R3 as Hypothesis properties and examples; R4 none, with the reason (the script never reads the package tree) |
| Tests written | 39 (`tests/test_quality_properties_before.py`) | 20 (`tests/test_quality_properties.py`) |
| Already proven, named with the test | none named | R3's missing file: `test_tc_07_check_contracts_missing_file_exits_2_with_a_message`; R1 and R2 by example: `test_tc_07_check_contracts_exit_code_and_messages` |
| Failed on first run | 1: a UTF-8 BOM makes a valid file fail | 1: the same |
| Findings | 1 (the BOM) | 1 (the BOM) |
| Kept after the sort | 0: the file deleted as "proof-2 comparison run" | 7 test functions; 5 deleted (below) |

**The finding.** Both runs found that `check_contracts.py` rejects a valid file that starts with a
UTF-8 BOM. Rejected in step 4 (D-70): `lint-imports` also fails on a BOM, and it runs first in
`check-architecture`, so the script agrees with the tool it guards. Both tests were deleted.

**The sort of the new run (D-70).**

- Kept, each covering a case no TC-07 test covers: `test_r1_near_misses_fail` (a prefix or dotted
  container, a false flag, a wrong type or section); `test_r1_any_container_position_and_true_case_passes`;
  `test_r1_root_package_missing_does_not_crash_and_fails`;
  `test_r1_only_one_of_several_contracts_needs_to_qualify`; `test_r2_value_on_the_key_line`;
  `test_r3_unreadable_exits_2_with_message` (a directory, a binary file);
  `test_r3_arbitrary_text_never_raises`.
- Deleted, "already proven by `test_tc_07_check_contracts_exit_code_and_messages`":
  `test_r2_every_entry_with_a_decision_comment_is_clean`,
  `test_r2_exactly_the_uncommented_entries_fail_at_their_lines`, `test_r2_gap_or_shared_comment_fails`,
  `test_r2_exit_code_and_output_shape`.
- Deleted, the rejected BOM finding: `test_crlf_and_bom_do_not_change_the_verdict` (its CRLF
  half went with it).

## Against D-58's acceptance

- *A row for every named row:* met. The new report has R1 to R4, with R4 marked "none" and the
  reason.
- *No test for a row it names as already proven:* partly met. It named TC-07 as proving R1 and R2
  by example and still wrote four R2 properties over the same cases ("my properties extend
  these"); the sort deleted all four as already proven. Its R3 tests attack inputs TC-07 does not
  (a directory, a binary file), so they are not repeats.
- *The counterweight:* the new brief wrote about half the tests of the old (20 against 39) for the
  same finding, and named the existing tests; the old brief named none. Seven of its tests
  survived the sort. The old run was not sorted test by test: it was deleted whole as the
  comparison run. No count is a target (D-58): these numbers are evidence only.
