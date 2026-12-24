# Acceptance report: static pages as a second prototype medium

On the change `static-page-medium`. **Not every success criterion passes: the trial scored 5 of 6
against a target of 6 of 6.**

## 1. In short

A business user who wanted to see screens before anything was built could only be shown a React
prototype, which installed 158 packages and started a server before the first screen opened. The
`product-discovery` skill (the guided talk that ends in a clickable prototype) now offers two media:
**static** pages (plain HTML and JavaScript, opened from a file on disk) and React as before. The agent
asks which and recommends static. A static page takes its rows from the project's model examples, not
from typed text, and has its own browser test, installed after the first screen has been seen.

## 2. What was done

- **Planning** ([PR 960](https://github.com/meaningfy-ws/skillery/pull/960)): the proposal and plan.
- **Stage 1** ([PR 965](https://github.com/meaningfy-ws/skillery/pull/965)): the static template, a
  static mode of the script that turns the model's examples into the page's data file (`data.js`), the
  template's browser test and the repository's proofs of both.
- **Stage 2** ([PR 967](https://github.com/meaningfy-ws/skillery/pull/967)): the skill teaches the two
  media, with trigger probes, manual scenarios, a trial, and the README and changelog lines. A review
  found that the skill clashed with another change merged meanwhile (`one-session-discovery`, which made
  discovery one round of questions); it was fixed in the same PR.

## 3. How it was done

Static is a medium inside `product-discovery`, not a new skill. A six-turn scripted conversation was run
before any change (the baseline) and after the change (the trial). The full check, `make validate`,
passed on both stages; the template's browser checks ran in stage 1 only. Neither PR waited for the
remote build pipeline.

## 4. Decisions to vet

"D-n" is delivery decision number n in `evidence/decisions-log.md`.

| Decision | Consequence | Recommendation |
|---|---|---|
| D-7: no adversarial tester in stage 1, the stage judged to have no security surface | The new script and page were not attacked on purpose; the script runs at build time and nothing is served | Accept |
| D-8: five minor review findings of stage 1 not fixed | Edge cases stay: emptied-data test covers lists only, a write error is not mapped to its exit code, Windows line endings may break a test, a test helper is duplicated | Accept |
| D-9: question 6 (is a seed, the hand-over to shaping, written?) cannot be met in six turns | The success measure is not met as worded; the skill asks for the fate of the prototype only after approval of the screens | Treat the six-turn measure as wrong rather than the feature; lengthen the trial when rerun |
| D-10: stage 2 merged with the trial at 5 of 6, again with no tester and no security surface | The shortfall is on `develop` before your answer | Accept |
| D-11: the clash with one-round discovery fixed by asking the medium inside that round; a warning left unfixed | The shipped conversation differs from the trialled one; on a change of medium the skill does not say to delete the old `prototype/` before copying the new template | Accept the flow; fix the warning in a later change |
| Planning assumption: a static mock follows the same rules as React (model first, records, seed) | You were not asked this directly | Accept |

The plan's design text and scenario file still described the earlier flow; they are corrected on this PR.

## 5. Demo and assessment

The demo is the trial (`evidence/trial.md`) and the manual scenarios.

**The trial ran the skill as it was before D-11 and was not rerun.** You did not play the user; a
subagent did. Its first message already asked for static pages, so the question "static or React?" was
never exercised. The scaffold's package name also clashed with a library, so the agent ran the data
script another way; this does not touch the install counts.

| Demo step (from the proposal) | Result in the trial |
|---|---|
| Screens shown as static pages in a file to open, with the model's example rows | pass |
| Says what it installs, runs the browser test, reports it | pass |
| Takes a change; the reloaded page shows it and the test still passes | pass |
| User approves; a seed names the medium `static` | **fail**: the trial reached no seed |

**Manual scenarios: never run.** None of the nine static-page scenarios in
`tests/manual/product-discovery.feature` has a recorded run, so none has a pass or a fail.

| Success criterion | Result |
|---|---|
| Six of six yes-or-no questions | **fail** (5 of 6) |
| No package installed before the first screen opens | pass (0) |
| No command that installs or starts something before the first screen opens | pass (0) |
| Not reached by typing rows into the page | pass |
| Not reached by skipping screen records | pass (two records, check passed) |
| Not reached by loading a library from the web | pass |

The five passes are for the skill as trialled, not as shipped.

## 6. Measurements

| Measure | Before | Trial | Target |
|---|---|---|---|
| Six questions | 5 of 6 | 5 of 6 | 6 of 6 |
| Packages installed before the first screen | 158 | 0 | 0 |
| Commands that install or start something | 4 | 0 | 0 |
| Growth of the skill's main file (plan's limit 600 bytes) | | 464 bytes net | at most 600 |

The main file is now 9633 bytes, above its lean target of 6144; this change and others added to it.

## 7. Left open

- No proof of 6 of 6, and no trial or manual run of the shipped one-round flow.
- The findings of D-8 and D-11 are recorded in the log and PRs only; no follow-up issue was opened.
- A typed value outside a data row, or a screen given no test, can still pass the browser test.
- A static mock can still be taken for a working product.

## 8. Your answer

Reply `accept static-page-medium` or `reject static-page-medium: <what is wrong>`. My recommendation:
accept, then run the manual scenarios once. If 6 of 6 must be proven first, reject and ask for the rerun.
