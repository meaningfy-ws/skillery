---
name: systematic-debugging
description: "Use this skill when a test fails, a build breaks, or behaviour is unexpected, and before you change any code to fix it: it finds the root cause first through reproduction, evidence and one tested hypothesis at a time. Triggers: bug, failing test, error, flaky, regression, why does this fail, unexpected behaviour."
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: generic
  posture: reusable
  stage: verify
  maturity: experimental
  invocation: entry
---

# Systematic Debugging

A fix made before the cause is known treats a symptom, hides the real fault and often adds a second
one. Find the cause first; it is faster than guessing, even under pressure.

## Quick Start

**Input:** `test_export_total` fails with `KeyError: 'currency'` after a refactor.

1. **Read the whole error** and its stack: the failing line is `export.py:41`, reading
   `row["currency"]`.
2. **Reproduce** it with the one failing test, every time. If it is intermittent, collect more
   data until it is not.
3. **Trace backwards** to where the bad value begins, not where it surfaces: `row` is built in
   `load_rows`, which, since last commit, skips the `currency` column when the header has a
   trailing space.
4. **Form one hypothesis** in writing: "the header is not trimmed, so the key never matches."
5. **Test it with the smallest change** (trim the header, nothing else). Wrong? Revert and form
   the next hypothesis; do not stack fixes.
6. **Fix at the cause:** first a failing test for the trailing-space header
   (`test-driven-development`), then the one-line fix, then the whole suite.

**Output:** a stated cause, a regression test, one change.

## Phases

1. **Investigate.** Read errors in full; reproduce; check what changed (diff, recent commits,
   dependencies, configuration); in a system of several parts, log what enters and leaves each part
   to see which one breaks.
2. **Compare.** Find similar code that works and list every difference, however small.
3. **Hypothesise and test.** One cause, stated, tested by one change. Say "I do not know yet"
   rather than guess.
4. **Fix.** A test that reproduces the bug, then a single fix at the cause, then verification.

## When fixes keep failing

After three failed fixes, stop. Each one revealing a new problem elsewhere means the design, not
the code, is wrong: go back to the person with what you learned and ask before a fourth attempt.

## Gotchas

- "Quick fix now, investigate later": later does not come, and the quick fix hides the fault.
- Several changes at once make it impossible to tell which one worked.
- "No root cause found" is almost always an investigation that stopped early; if it is truly
  environmental or timing-bound, say so, add handling and monitoring.

## Provenance

Source: obra/superpowers skill `systematic-debugging`, version 7.0.2, MIT licence, 2026-12-13.
Rewritten in our words; the teaching is theirs.

## Boundary & Related Skills

**Owns:** the order of work from a failure to its cause: reproduce, gather evidence, hypothesise,
test one change.

**Does NOT own:** the failing-test-first loop (`test-driven-development`); proof that the fix
holds before you claim it (`verification-before-completion`); which check answers which question
(`test-strategy`); layer rules for the fix (`cosmic-python`).

**Related:** `test-driven-development`, `verification-before-completion`, `test-strategy`,
`cosmic-python`.
