---
name: test-driven-development
description: "Use this skill when you implement a feature, fix a bug, change behaviour or refactor, before you write the production code: it runs the red-green-refactor loop (failing test first, minimal code, clean-up) and says when the loop may be skipped. Triggers: test-first, TDD, write the failing test, red green."
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: generic
  posture: reusable
  stage: build
  maturity: experimental
  invocation: entry
---

# Test-Driven Development

Code is trusted only when you have seen its test fail for the right reason and then pass. A test
written after the code passes at once and proves nothing about the code's absence.

## Quick Start

**Input:** the spec line "a discount of 10% applies to orders above 100".

1. **Red.** Write one test, named for the behaviour:
   `test_order_above_100_gets_10_percent_discount` asserts `total(order_of(120)) == 108`.
2. **Watch it fail.** Run only that test. It must fail on the missing behaviour (`108 != 120`), not
   on a typo or an import error. A test that passes now tests existing behaviour: rewrite it.
3. **Green.** Write the least code that passes: `if subtotal > 100: subtotal *= 0.9`. No rounding
   options, no config.
4. **Watch it pass,** then run the whole suite of the project, not only your file. Every red you
   did not cause is named in your report.
5. **Refactor** on green only, then run again. Add the next test (exactly 100 gets no discount).

**Output:** a test that failed first, minimal code, a green suite.

## The rules

- **No production code without a failing test first.** Code written before its test is deleted
  and written again from the test: not kept as a reference, not adapted.
- **One behaviour per test**, a name that states it, real objects over mocks unless the boundary
  forces one. A test of a mock tests the mock.
- **Minimal green.** Build nothing the current test does not ask for; the next test asks for the
  next thing.
- **A bug starts as a test** that reproduces it. The fix is the code that turns it green. Finding
  the cause first is `systematic-debugging`.
- **Refactor never changes behaviour:** the suite stays green before and after, and no new test
  is needed for it.

## When the loop may be skipped

Throwaway prototypes, generated code and pure configuration. The person decides, not you. "Just
this once" and "too simple to test" are the usual reasons code goes untested; neither is a
decision.

## Gotchas

| Thought | What to do |
|---|---|
| "I will add the tests after" | They will pass at once; delete the code, start with the test |
| "The test is hard to write" | The design is hard to use; simplify the interface |
| "I already tested it by hand" | Hand tests leave nothing that re-runs; write the test |
| The new test passes unexpectedly | It covers behaviour that exists; make it fail or drop it |

## Provenance

Source: obra/superpowers skill `test-driven-development`, version 7.0.2, MIT licence, 2026-12-13.
Rewritten in our words; the teaching is theirs.

## Boundary & Related Skills

**Owns:** the red-green-refactor loop and the rule that a failing test comes first.

**Does NOT own:** where a test lives, what it fakes and what each layer's tests check
(`cosmic-python`, its testing checklist); which check answers which question (`test-strategy`);
finding the cause of a failure (`systematic-debugging`); proof before a completion claim
(`verification-before-completion`); Gherkin scenarios (`bdd-gherkin`).

**Related:** `cosmic-python`, `test-strategy`, `systematic-debugging`,
`verification-before-completion`, `epic-delivery`.

Answers `VER` in `test-strategy`'s matrix (`references/software.md`).
