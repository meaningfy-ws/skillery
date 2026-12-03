# Invariants trace (task 2.11, IT-9)

Design D-50: the tester runs on the stage's invariant, and its report row for it names the test
that proves it, with its result. Stage 2 ran before B's stage 2, so the tester's brief asked for
one property per invariant.

## The PLAN's row

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | A `CLOSED_FAMILIES` file has only `exists` or `accepted` rows, each `accepted` with a reason | breaks: `gap → D` added to a closed file | create: a file listed; update: a close, a later row edit; delete: a listed file removed; replace: none; bulk or import: none; internal: none | tester: a property over generated tables for `closed_family_errors`; TC-1..8 in CI (D-11) |

## The tester's report row

- **Test:** `test_inv_1_an_error_for_each_row_that_breaks_it_and_none_for_a_file_that_keeps_it`
  in `tests/test_closed_families_properties.py` (behind `pytest.importorskip("hypothesis")`).
- **Result:** passed, 300 generated files: 0 to 3 tables, LF or CRLF, valid and invalid
  statuses, padding, empty and non-ASCII reasons, 4 to 9 cells.
- **Found:** `test_inv_1_a_separator_line_after_a_breaking_row_does_not_hide_it` failed on its
  first run. `rows()` dropped a breaking row that was followed by a separator line. Accepted as F-1
  (design D-62), fixed in this stage, now green.
- **Result line:** `result: stage=2 role=tester tests=2 failed-first=1 findings=1 accepted=1`

## Verdict

**Proven** (D-50): the report row for INV-1 names the property that proves it, with its result.
The property ran only after Hypothesis was installed from the pinned `requirements-quality.txt`.
CI does not install Hypothesis and skips the file, so in CI INV-1 rests on TC-1..8 (D-11).
