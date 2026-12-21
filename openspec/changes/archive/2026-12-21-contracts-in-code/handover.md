# Hand-over: contracts-in-code, after the archive

## Done
Stages 1 to 4 merged (#726, #783, #785, #787, #788); the close PR accepted and merged (#789); no docs owed (D-10). The change is archived as `openspec/changes/archive/2026-12-21-contracts-in-code` with its deltas merged into `openspec/specs/` (archive PR #792), the review-cost record written.

## Decided since the PLAN
`design-by-contract/spec.md` Purpose groomed from the archive placeholder; the design-by-contract test and examples point at the archived spike report.

## Open
none

## Next
The close-out: once PR #792 has merged, the lead runs `scripts/closeout.py contracts-in-code` on the main checkout (`meaningfy-git-workflow`, `references/branch-lifecycle.md`). The archive worker does not run it.

## Prompt
On the main checkout: act as the skillery lead. Run `python3 skills/meaningfy-git-workflow/scripts/closeout.py contracts-in-code` and report its result.
