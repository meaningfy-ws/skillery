# Hand-over: activity-test-profiles, after stage 1

## Done
Stage 1 (documentation, tasks 1.1 to 1.8 and 1.10), PR #428, merged after this note with
`gh pr merge --admin` under rule P-0009 (design D-64). Both stages are built: `shaping.md` and
`documentation.md` are closed families.

## Decided since the PLAN
D-56 to D-67 (design.md, Delivery decisions); stage 1's are D-64 to D-67.

## Open
- #212 (Meaningfy's own Vale rules) stays open. Its comment is posted (issuecomment-7430555819):
  the full "no em dash" rule is its first candidate, since `Google.EmDash` flags only a spaced
  dash (D-66, F-1).
- Under the floor in D-66, for a later pass: eleven items, among them the Google zip's missing
  checksum, the manifest's field names against Semgrep's, and C-IT-1 turning a network failure
  into a red test.
- Under the floor in D-62 (stage 2): the `plan-invariants` tripwire matches no text; four
  test-helper tidy-ups.
- Vale's first run creates empty `vale/` folders in the user's config and data homes
  (`evidence/toolrun-vale.md`); the documented command does not isolate them.

## Next
By D-55's order: `harden-checks-and-tests` stage 3 (the import-contract check and the closing
check). Then this change's close (tasks.md § 6): the acceptance demo offered, the docs stage
decided, and the archive after B's (D-50: C archives after B while a `quality-checks`
requirement remains).

## Prompt
Act as the team lead. Close openspec/changes/activity-test-profiles from handover.md (tasks.md
§ 6), after harden-checks-and-tests has been archived.
