# Acceptance report: static pages as a second prototype medium

## 1. In short

A business user who wanted to see screens before anything was built could only be shown a React
prototype, which needs about 158 packages, a browser install and a dev server before the first screen
opens. Now `product-discovery` offers two media: **static** pages (plain HTML and JavaScript, opened
from a file on disk) and React as before. The agent asks which, recommends static, and a static page
takes its rows from the project's model examples, never from typed text. Each static prototype has its
own browser test, installed only after the first screen has been seen.

## 2. What was done

- **Stage 1** ([PR 965](https://github.com/meaningfy-ws/skillery/pull/965), merged): the static
  template (`index.html`, `app.js`, `prototype.json`), a static mode of the model step that writes one
  `data.js` from the model's examples, the template's browser test and its pinned test setup, and the
  proofs of both in the repository. Five minor review findings were left as follow-ups.
- **Stage 2** ([PR 967](https://github.com/meaningfy-ws/skillery/pull/967), merged): the skill teaches
  the two media (`references/static.md`, the seed names the medium), trigger probes, manual scenarios,
  the trial, and the README and changelog lines. A review found one conflict with the newly merged
  one-session flow of `one-session-discovery`; one fixer re-fitted the static scenarios (D-11).

## 3. How it was done

Static is a medium inside `product-discovery`, not a new skill. The page loads one generated `data.js`
and no library from the web. The baseline was recorded with today's skill before any change, then the
same six turns were run again afterwards. The gates (`make validate`, `make validate-spine`,
`make prototype-static`, `make prototype-e2e`) ran on each stage's head commit.

## 4. Decisions to vet

- **D-9 and D-10, the trial scored 5 of 6, not 6 of 6.** The one miss is question 6 (the seed): the
  skill asks the fate question after turn 6 by design, so six turns cannot reach it, and the baseline
  missed it the same way. The stage merged on the lead's call, with this listed for you.
  Recommendation: accept; the miss belongs to the six-turn protocol, not to the static medium. Or
  reject and ask for a seventh turn in the protocol.
- **D-11, the trial predates the one-round flow.** The trial ran before `one-session-discovery` changed
  when the medium is asked; the flow was fitted in stage 2 and the trial was not rerun.
  Recommendation: accept, and rerun the trial once as your open todo.
- **D-8 and the stage-2 warning.** Five minor stage-1 findings and one warning (`prototype/` is not
  deleted on a change of medium) are follow-ups, none able to lose a record. Recommendation: leave them.
- `design.md` decisions 4 and 5 and `features/static-mock.feature` still say the medium is asked after
  the go; D-11 changed that. Recommendation: correct them at the archive.

## 5. Demo and assessment

The acceptance demo is the trial (`evidence/trial.md`): a subagent played the owner for six turns on a
fresh scaffold with the fixture model, asking for static pages. Seen: the first page was a file path,
opened with nothing installed; `data.js` held the model's two example requests and `app.js` typed no
row; a missing "Responsible" field was raised as a question, with no value invented; after the first
screen the agent announced and ran the test setup, and `npm run e2e` passed 4 tests. Verdict:
**partial**. The measures about installs pass; the protocol's score of 6 of 6 does not.

## 6. Measurements

| Measure | Baseline (today's skill) | Trial | Target |
|---|---|---|---|
| Six yes-or-no questions | 5 of 6 | 5 of 6 | 6 of 6 |
| Packages installed before the first screen | 158 | 0 | 0 |
| Commands that install or start something | 4 | 0 | 0 |
| First screen | `http://localhost:5173`, React | a file, static | |

The trial ran with a set-up fault (the scaffold was named `requests`, which shadows a library), worked
around outside both counts.

## 7. Left open

- The seventh-turn or changed-question-6 question of D-9, if you want 6 of 6 proven.
- Rerun of the trial under the one-round flow (D-11).
- The follow-ups of D-8 and the `prototype/` warning.

## 8. Your answer

Reply `accept static-page-medium` or `reject static-page-medium: <what is wrong>`.
