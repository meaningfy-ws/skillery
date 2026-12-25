# The question to the owner: do the code scenarios become executable?

The figures are the total row of `feature-sorting.md`, counted on commit `8eaaa586` over 63 feature
files. The rule that tells the classes apart is in that file.

## The figures

- **623 scenarios** stand in the feature files under `tests/`. No test executes one today.
- **126 are `code`.** Every `When` and `Then` step is a command run, a program's output or exit
  code, or the presence or content of a file. A test runner could execute these.
- **92 of the 126 are "of which proved".** A `Proved by` comment above the scenario names the test
  that already checks it. The other 34 `code` scenarios carry no such comment.
- **308 are `agent`.** A step says what an agent, a model or a person does, says, asks, writes or
  decides. A test runner cannot execute these.
- **189 are `manual`.** They carry the `@manual` tag and are checked by a person.

How firm the figures are: a second reader sorted a sample of 28 scenarios without seeing the classes
and agreed on 28. One reading of the rule moves the `code` figure: a scenario in which an agent runs
a command and a hook answers is counted as `agent`. `decisions-log.md`, delivery decisions, says why.

## The options

- **A. The code scenarios become executable.** A new EPIC is shaped for a runner and step
  definitions, sized from the 126 `code` scenarios.
- **B. No executable scenarios.** Feature files stay specifications, and a `code` scenario is tied
  to its test by a `Proved by` comment, as 92 are today.

## The recommendation

This is the delivering session's recommendation, not a decision: **B**.

- 126 of 623 scenarios are `code`, about one in five. A runner would leave the other 497 (308
  `agent` and 189 `manual`) as they are.
- 92 of the 126 already name the test that proves them. Option A would write step definitions for
  scenarios that a test checks today.
- What option A adds is the execution of at most the 34 `code` scenarios with no `Proved by`
  comment, at the cost of a runner as a new dependency of the test suite.

Not counted here, so not part of the recommendation: how many of the 34 a test already covers
without saying so in a comment.

## The answer

Logged in `decisions-log.md` in the owner's words at the acceptance demo.
