# Q&A record: review-restructure

Secondary, never groomed. The proposal is the shaped truth. The questions this EPIC inherits, on the
three lenses, the diff-driven run, the sets, the tester on a security surface and the cost record,
were answered in `delivery-economy`'s rounds 1 to 3
(`../../archive/2026-12-13-delivery-economy/inputs/qa.md`) and are not asked again.

## Round 1 answered 2026-12-13 by the owner

Asked after the review investigation (`review-investigation.md`), to fold its three adjustments
into the proposal.

## Q: What appetite?
- Asked because: the work edits one skill and its agent (five lenses become three), the navigator's
  lens ids, the workflow file's `reviews` block, `epic-delivery` and `session-retrospective`, and
  the id change is breaking.
- Answer: LARGE.
- → DEC-1

## Q: How does the small-stage count stop missing skillery's Markdown?
- Asked because: D-5 counts added lines outside `tests/`, `docs/` and `*.md`; the
  `generic-task-test-profiles` stage that produced Critical 1 added 1,044 lines and counts 15.
- Answer: drop the `*.md` exclusion; count every added line outside `tests/` and `docs/`.
- → DEC-4

## Q: What happens if the combined run misses a Critical in its region?
- Asked because: 19 of the 23 digest Criticals depend on the combined `correctness`+`design` run
  keeping the recall of the two grouped runs, which no data measures.
- Answer: restore two runs per stage, `correctness` and `design`, by a `D-n` in the EPIC that saw
  the miss.
- → DEC-8

## Q: Which of the investigation's other shaping items does this EPIC take?
- Asked because: items 2, 3 and 5 of its *For shaping* list go beyond the three adjustments.
- Answer: only the checker checking the security-surface line. Naming as Suggestions and the floor's
  enforcement stay out.
- → DEC-6; the other two are No-gos.
