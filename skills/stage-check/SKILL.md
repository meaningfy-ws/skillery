---
name: stage-check
description: "Use when checking a finished delivery stage or briefing its checker: 'check this stage against its briefs', 'four-eyes pass', 'stage verdict'. Not for code review lenses (meaningfy-code-review)."
license: Apache 2.0
metadata:
  purpose: quality
  area: coding
  subject: spec-driven
  type: policy
  stage: verify
  maturity: experimental
---

# Stage Check

The verifier's narrow procedure, run once by a fresh read-only verifier (the `verifier` agent, role
token `checker`) that did not build, test or review the stage. Whether a stage gets one is the lead's call
(`epic-delivery`, the appetite's review set); this skill is how the check runs.

## Read

From MEDIUM up: the fix diff (the range the lead names), the accepted findings (`design.md`), the
brief items and the PR body (its security-surface line and its `Results` block). Not the stage's
full diff: the `correctness` lens carries traceability (each brief item, `DEC-` and scenario has a
change and a test).

Where the stage's review run was skipped (small stage, the PR body says "review: skipped (small
stage)"), no lens carried traceability: also read the stage diff and the spec scenarios.

Nothing else: not the builders' conversations.

## Check

1. Every brief item and every accepted finding is met: yes or no, each with evidence (a path and
   line, a command run and its exit code). No evidence is a no. Three more cases are a no:
   - the result is right but the mechanism asked for was replaced by another, unless a decision says so;
   - the gate evidence names no commit, or a file that item covers changed after that commit;
   - a branch or threshold exists only to satisfy one known test input.
   - Where `scripts/quality/check_test_integrity.py` exists on the PR base, run the base's copy, so
     an edited guard cannot pass itself: `git show origin/<PR base>:scripts/quality/check_test_integrity.py
     | python3 - origin/<PR base>`. An unlifted line is a no; so is a `lifted by <id>` whose id is in
     no decision file, and a `suppressions added` count that differs from the PR body's
     `suppressions: <n>`.
   - Also the lines of `scripts/quality/check_profile.py`, run once, where it exists; a line is a
     no, with that line as evidence.
2. Every finding re-labelled as Critical: agree or not, one line.
3. Only for a stage whose review was skipped: traceability, per `bdd-gherkin`: each scenario of the
   stage is covered by a test, and each test names its scenario. Otherwise the `correctness` lens
   did it; do not re-read the stage to repeat it.
4. The security-surface line of the PR body, tested against the diff and the definition in
   `epic-delivery` (`references/stage-loop.md`, Prepare). On "yes", a tester result line must exist
   in `Results`. A wrong or missing line, or "yes" with no tester line, is an unmet item.
5. Each Critical of the tester or CI accepted before the check has its `role=late` result line in
   `Results`. A missing one is an unmet item. A Critical accepted after the check is not yours: the
   lead writes its line when accepting it.
6. The cold-reader rule is in `epic-delivery` `references/stage-loop.md`, step 5.

## Report

The base report of `guardrails` (`references/subagent-reports.md`), the verdict per item, and at most
the report's line cap. It ends with the checker's result line, written as `epic-delivery`
`references/team-and-briefs.md` defines it, `accepted=-`.

`verdict=pass` only when every item is met. A fail names each unmet item; the lead settles it
once, asking nobody (`epic-delivery`, `references/stage-loop.md`, step 5).

## Boundary & Related Skills

**Owns:** what the checker reads, the item-by-item check, the verdict and its result line.

**Does NOT own / Delegates:** the lenses and the catalogue (`meaningfy-code-review`); which stages
get a checker, the briefs and the fix-or-follow-up decision (`epic-delivery`); the cold reader
(`technical-writing`); Gherkin traceability rules (`bdd-gherkin`); the base report (`guardrails`).

**Related:** `epic-delivery`, `meaningfy-code-review`, `bdd-gherkin`, `guardrails`.
