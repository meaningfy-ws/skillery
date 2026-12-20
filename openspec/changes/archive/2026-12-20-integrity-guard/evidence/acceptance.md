# Acceptance: integrity-guard

**Verdict:** accepted. **Date:** 2026-12-20. **Decided by:** the owner, who answered the close PR (#763) with `accept integrity-guard`, after the fix stage (D-10).

## What was shown

The acceptance report (`evidence/acceptance-report.md`), demo and measurements:

- **Caught.** One fixture git repository per finding kind (test removed, fewer assertions, skip without issue link, scenario changed, contract decorator removed, gate config changed, profile level lowered). Each gave exit 1 without a decision line and exit 0 ("lifted by D-1") with one: 7 of 7. `tests/test_check_test_integrity.py` and `tests/test_sign_off_text.py`: 112 passed. Verdict: pass.
- **One sign-off rule.** `grep -rniE 'sign(s|ed)? off|sign-off'` over the change's spec deltas, the six DEC-1 skill and template files and the five live pages: baseline 21 lines, no remaining line asks the developer to sign off (each is a negation, the retired CHK-68 row, the CHK-10 reference, or the kept heading); `tests/test_sign_off_text.py` green. The two living specs keep the old text until archive. Verdict: pass on the deltas and files.
- **Gates.** `make validate` green (3,893 passed), `make validate-spine` 77 of 77, `openspec validate integrity-guard --strict` valid.

The first close was rejected ("fix the delta errors and the live pages", D-10); the fix stage corrected both and the owner then accepted.
