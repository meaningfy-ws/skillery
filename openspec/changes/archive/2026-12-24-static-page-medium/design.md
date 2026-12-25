> Derives from: the EPIC `static-page-medium` (`proposal.md`, DEC-1..DEC-6)

## Records touched

The `product-discovery` spec delta; `features/static-mock.feature`.

## Context

`assets/template/scripts/prepare_model.py` is `prepare_model.py <prototype.json> <output folder>`.
It owns the output folder: it deletes every file there that it did not write, and the whole folder
after a failure. A static mock cannot use that mode, because a page opened from disk cannot fetch
JSON, and pointing it at the page's folder would delete the page.

## Goals / Non-Goals

**Goals:** the spec delta. **Non-Goals:** the No-gos.

## Decisions

### D-1 Layout
`assets/static/` holds `index.html`, `app.js`, `prototype.json` (`{"schema": "", "instances": []}`),
`.gitignore` (`data.js`, `node_modules/`, `test-results/`, `playwright-report/`) and the test of D-6:
`package.json`, `package-lock.json`, `playwright.config.ts`, `tests/app.spec.ts`. Starting a static
mock: copy its content, hidden file included, to
`prototype/`, and `assets/template/scripts/prepare_model.py` to `prototype/scripts/`. Because: one
script, one home. So: `assets/static/` holds no copy of it.

### D-2 The static mode of the model step
`prepare_model.py --static <prototype.json> <path>/data.js`, run from `prototype/` as
`uv run python scripts/prepare_model.py --static prototype.json data.js`.
It reads, cleans and validates instances exactly as today and writes one file:
`window.DATA = <JSON object, one key per instance file stem>;` and a newline, so the test can read
the JSON back. No types, no domains. With an empty `schema` it
writes `window.DATA = {};`. It writes or removes that one file and nothing else.
Exit codes as today (1 instance breaks the model, 2 cannot run); after any failure `data.js` is gone.
A target not named `data.js`, or that is a folder or a link, exits 2 and touches nothing. Two
instance files with one stem exit 2, as today. Because: a mistyped target
must not overwrite `index.html` or an instance file. So: the folder-cleaning `write` of today is not
called in this mode; `build`'s reading and validation is split out and shared.

### D-3 The page
`index.html` holds one `<main>` and loads `data.js`, then `app.js`. Each screen is one function of
`app.js` that replaces the content of `<main>`; there is no router. `app.js` renders with DOM calls
and `textContent`, never `innerHTML` with data. Each data row a screen shows is an `li` or a table body row inside `<main>`;
menus are outside `<main>`. Clean template: heading `Home`, text `No screens yet.`. When `window.DATA` is
undefined it shows `No data: run the model step.` and renders no screen. No `fetch`, no address of
another host.

### D-4 What the skill says
`SKILL.md` gains the medium question (DEC-3) as a row of the one question round, before the go, asked
when there is no `prototype/`; the read-back holds `Medium: static|react`, so it is recorded with the
story in `inputs/seeds/story.md` (changed in delivery by D-11).
Step 3 names each medium's checks; the React gates are scoped to React, and a static screen is done
when the model step and `uv run npm run e2e` pass, with no test skipped. `description` names both
media. `references/static.md` holds the copy commands, the model step, the page's rules (D-3), the test
and its install (D-6), one list-and-detail example with its test, and "open the page, or ask the
person to, and run the test before saying a screen is ready".
`references/stack.md` stays React's. The seed form gains `Medium:` and, under *Domain interfaces*,
"for a static mock, written from what each screen reads and changes". A delivery subagent takes the
medium from the seed and, without it, asks the lead and nobody else. With `prototype/` present and no
`Medium:` line, a `vite.config.ts` in it means React. Before a change of medium the old `prototype/`
is committed.

### D-5 Status and options
The medium row of the question round names both options, what each needs and the recommendation
(static: a browser opens it; its test needs Node 22.13 or later, the packages and Chromium). After
each screen the reply says what was built, what comes next and the choices (another change, another
screen, approve). Because: the owner's first invariant.

### D-6 The browser test of a static prototype
Playwright, at the version the React template pins, the craft being `ui-testing`'s. `package.json`
has `model` (D-2's command with `python3`) and `e2e` (`npm run model && playwright test`);
`playwright.config.ts` has `forbidOnly`, no retry and no web server. The test opens `index.html` by
file address. Install, once, after the first screen has been seen: `npm ci`, then
`npx playwright install chromium`; the agent says what it installs before it runs it.
`tests/app.spec.ts` ships with:

| Test | Asserts |
|---|---|
| home, on the template | heading and text of D-3; rewritten when the first screen changes home |
| one per screen, added with the screen | the list of rows or values shown equals, exactly, the list read from `window.DATA` in the page; a detail screen is reached by clicking |
| no typed rows, one per screen reached without clicking a data row | with every list of `DATA` emptied, `main li, main tbody tr` counts 0 |

The emptied data is set before the page's scripts run: read `data.js`, parse the JSON, empty each
list, and define `window.DATA` as read-only with `addInitScript`, so `data.js` cannot replace it.
Because: a row typed into `app.js` survives emptied data, and an unchanged earlier test catches a
screen a later change broke. So: every screen test runs after every change.

## Algorithm / approach

Loop for a static screen: edit `app.js`; on a new case add an instance and rerun the model step;
reload; look; add or change the screen's tests; run `uv run npm run e2e`; ask; add the `SC-` row as
today. The model step and the test are safe to rerun.

Example: instances `requests.yaml` give `window.DATA = {"requests": [{"id": "R-1", ...}]};`.

Medium change: confirm first; delete `prototype/`, copy the other template, rebuild the approved
screens one by one; rows keep their `SC-` ids.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Type rows or names into `app.js` | Add an instance, rerun the step | F-1, RISK-1 |
| Run the folder mode on `prototype/` | `--static` with `data.js` | it deletes the page |
| Load a library from the web | Plain JavaScript | DEC-2 |
| Fetch JSON from the page | `data.js` | fails from disk |
| Assert typed text in a screen's test | Assert the values of `window.DATA` | a typed value would pass, RISK-1 |
| Skip or delete a test to pass | Fix the page, or ask | RISK-3 |

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | `data.js` holds only instances that passed validation in the latest model step | state | holds: valid instances written; breaks: an old `data.js` survives a failed run | create: first run; update: instance edited; replace: schema changed; delete: instance file removed; bulk or import: many instances, one bad; internal: a failed run | `prepare_model.py` | create: `test_static_writes_instances`; update: `test_static_rewrites_edited_output`; replace: `test_static_schema_change_fails`; delete: `test_static_missing_instance_fails`; bulk: `test_static_one_bad_of_many_fails`; internal: `test_static_failure_removes_data` |
| INV-2 | The static model step changes no file but its `data.js` | state | holds: neighbours unchanged; breaks: a target `index.html` overwritten | create: a run; update: a rerun; replace: a wrong target name; delete: a failed run; bulk or import: none; internal: none | `prepare_model.py` | create and update: `test_static_leaves_neighbours`; replace: `test_static_refuses_other_target`; delete: `test_static_failure_removes_data` |
| INV-3 | The person knows the status, what comes next and the options | state | holds: the medium asked with both options; breaks: React installed unasked | create: screens start; update: a screen changed; replace: medium changed; delete: prototype discarded; bulk or import: several changes in one turn; internal: the model step fails | `product-discovery` | manual, `features/static-mock.feature`: create "The medium is offered with its options"; update and bulk "Each screen ends with what comes next"; replace "Changing the medium is confirmed"; delete "Discard says what remains"; internal "A failed model step is reported with the next step" and "A failed or missing test is reported with the next step" |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An instance breaks the model | exit 1 | `data.js` removed; the agent reports the file and asks; the page says no data |
| LinkML missing or run without `uv run` | exit 2 | report it and the command; no typed fallback |
| `prototype.json` unreadable | exit 2 | `data.js` removed |
| Target not `data.js`, a folder or a link | exit 2 | nothing touched |
| Two instance files with one stem | exit 2 | `data.js` removed; rename one |
| Delivery subagent with no medium in the seed | the seed is read | question to the lead, nothing built |
| Page opened before the model step | `window.DATA` undefined | the page's `No data` line |
| No Node, `npm ci` or the browser download fails | the command's exit | the page stays viewable; the agent says the screen is untested and what is needed; it is not called ready and nothing is promoted |
| A screen's test fails | `npm run e2e` | fix the page, or ask if the person's request changed; never skip |
| A row typed into `app.js` | the emptied-data test counts rows | replace it by an instance |
| `prototype/` already holds a prototype | the agent reads it before copying | keep its medium; a change is confirmed first (DEC-6) |

## Risks / Trade-offs

- **RISK-1** Rows or values typed into `app.js` (medium, medium). Mitigated by D-6. Left over: a
  typed value outside a data row that no test asserts, or a screen given no test.
- **RISK-2** A static mock is taken for a working product (medium, medium). Mitigated: the fate
  decision, and the seed names the medium.
- **RISK-3** A later change breaks an earlier screen unnoticed (medium, low). Mitigated by D-6:
  every screen's test runs after every change.
- **RISK-4** This EPIC, `one-session-discovery` and `prototype-first-workflow` rewrite the same
  `SKILL.md` steps, manual feature and spec requirements (high, low). Mitigated: at each stage start,
  re-read them and apply D-4 to the text then present; a later lander merges the requirement text.
- **RISK-5** `skills/product-discovery/SKILL.md` is 6157 bytes, already over its lean target of 6144,
  and the summed edits of the three EPICs may pass the prose budget (high, low). This change adds at
  most 600 bytes, the detail going to `references/static.md`; the last to land checks the sum and
  moves detail to `references/`.
- **RISK-6** The test's install fails or the machine has no Node (low, medium). The screen is shown
  and reported as untested (error matrix).

## Open Questions

None.
