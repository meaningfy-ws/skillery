---
name: stage-check
description: "Use when checking a finished delivery stage or briefing its checker: 'check this stage against its briefs', 'four-eyes pass', 'stage verdict'. Not for code review lenses (meaningfy-code-review)."
license: Apache 2.0
metadata:
  purpose: quality
  area: coding
  subject: spec-driven
  posture: precise
  stage: verify
  maturity: experimental
  invocation: reference
---

# Stage Check

The stage's four-eyes pass, run once by a fresh read-only checker that did not build, test or review
the stage. Whether a stage gets a checker is the lead's call (`epic-delivery`, the appetite's review
set); this skill is how the check runs.

## Read

The briefs of the stage, `design.md` (decisions, with accepted findings), the spec scenarios and the
diff range the lead names. Nothing else: not the builders' conversations.

## Check

1. Every brief item and every accepted finding is met: yes or no, each with evidence (a path and
   line, a command run and its exit code). No evidence is a no.
2. Every finding re-labelled as Critical: agree or not, one line.
3. Traceability, per `bdd-gherkin`: each scenario of the stage is covered by a test, and each test
   names its scenario.
4. The cold-reader rule is in `epic-delivery` `references/stage-loop.md`, step 5.

## Report

The base report of `guardrails` (`references/subagent-reports.md`), the verdict per item, and at most
the report's line cap. It ends with the checker's result line, written as `epic-delivery`
`references/team-and-briefs.md` defines it, `accepted=-`.

`verdict=pass` only when every item is met. A fail names each unmet item; the lead turns it into a
question for the developer.

## Boundary & Related Skills

**Owns:** what the checker reads, the item-by-item check, the verdict and its result line.

**Does NOT own / Delegates:** the lenses and the catalogue (`meaningfy-code-review`); which stages
get a checker, the briefs and the fix-or-follow-up decision (`epic-delivery`); the cold reader
(`technical-writing`); Gherkin traceability rules (`bdd-gherkin`); the base report (`guardrails`).

**Related:** `epic-delivery`, `meaningfy-code-review`, `bdd-gherkin`, `guardrails`.
