# Hand-over: development-styles, archived

## Done
Stages 1 to 3 merged (#942, #945, #946). The acceptance report was accepted and its close PR (#948)
merged. The docs stage owed nothing (#949). The change is archived and its deltas are in
`openspec/specs/`.

## Decided since the PLAN
D-9 to D-30 (evidence/decisions-log.md, Delivery decisions).

## Open
The archive PR #950 cannot pass the gates: `tests/test_spec_shortening.py`, the guard of
`architecture-as-docs` (its D-19, removed by its task 7.5), rejects the sentences and names that
this change's deltas replace or add in `assurance-profile`, `build-lifecycle` and
`product-discovery`. Choose: (a) recommended: add the rows for these deltas to that change's
`evidence/spec-shortening.tsv` in this PR, agreed with whoever delivers `architecture-as-docs`,
which has PR #951 open; or (b) hold #950 until task 7.5 has merged.

## Next
After the answer: finish the archive (gates, merge #950), then the close-out.

## Prompt
Start on sonnet. Act as the roadmap lead. Take the archive step of development-styles from the
hand-over note in openspec/changes/archive/2026-12-24-development-styles/ on
feature/two-coding-styles.
