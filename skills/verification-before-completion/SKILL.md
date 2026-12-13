---
name: verification-before-completion
description: "Use this skill before you say that work is done, fixed or passing, and before you commit, open a PR, hand over or accept a subagent's report: run the command that proves the claim, read its output, then claim. Triggers: done, fixed, passes, ready to commit, should work, evidence before claims."
license: Apache 2.0
metadata:
  purpose: software-development
  area: cross-cutting
  subject: generic
  posture: reusable
  stage: verify
  maturity: experimental
  invocation: entry
---

# Verification Before Completion

A claim of success is a statement about the present. It needs evidence from this moment, not
memory of an earlier run, not confidence. Words like "should", "probably" and "seems" mean the
check has not been run.

## Quick Start

**Input:** you have just fixed a failing export test and want to say "fixed".

1. **Name the claim:** "the export bug is fixed and nothing else broke".
2. **Name the command that proves it:** the new test, then the project's whole suite.
3. **Run both now,** in full, not a part of them.
4. **Read the output:** exit code, number of failures, warnings. `1 failed` in another module is
   a finding, even if you did not cause it.
5. **Claim with the evidence:** "export test passes; suite 212 passed, 1 failed
   (`test_import_dates`, not touched by this change)". If the output does not show it, state the
   real status instead.

**Output:** a claim that carries its command and its result.

## What a claim needs

| Claim | Needs | Does not suffice |
|---|---|---|
| Tests pass | this run's output, no failures | an earlier run, "should pass" |
| Linter clean | the linter's own output | the tests passing |
| Build works | the build, exit 0 | the linter, plausible logs |
| Bug fixed | the original symptom now gone | the code was changed |
| Regression test is real | it fails with the fix removed, passes with it | it passes once |
| Subagent finished | the diff and a run of its checks | its report says "success" |
| Requirements met | each requirement checked off against the spec | tests passing |

Which check answers which question for the kind of work in hand is decided by `test-strategy`;
this skill only requires that the check ran, fresh, before the claim.

## Moments to apply it

Before any statement of completion or satisfaction ("done", "great", "all green"); before a
commit, a push or a PR; before moving to the next task; before reporting a delegated task as done.
It applies to paraphrases and implications as much as to the exact words.

## Gotchas

- Agreeing with a subagent's report is a claim of your own: check the diff.
- A partial run proves only what it covered; say what was not run.
- Tiredness and a wish to finish are not evidence.

## Provenance

Source: obra/superpowers skill `verification-before-completion`, version 7.0.2, MIT licence,
2026-12-13. Rewritten in our words; the teaching is theirs.

## Boundary & Related Skills

**Owns:** the rule that a completion claim follows a fresh run of its proving command.

**Does NOT own:** which check covers which question, and what counts as verification for each
activity (`test-strategy`); the four-eyes rule and subagent dispatch (`guardrails`); the failing
test first (`test-driven-development`); finding causes (`systematic-debugging`).

**Related:** `test-strategy`, `test-driven-development`, `systematic-debugging`, `guardrails`,
`epic-delivery`.

Answers `VER` in `test-strategy`'s matrix (`references/cross-cutting.md`).
