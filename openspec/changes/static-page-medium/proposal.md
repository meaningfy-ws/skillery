# EPIC: Static pages as a second prototype medium

**Parents:** seeds `inputs/seeds/2026-12-24-owner-answers.md`; `development-styles` DEC-1, DEC-2; `product-discovery` DEC-2, DEC-6, DEC-10; failure case `inputs/qa.md` F-1, F-2
**Starts after:** `development-styles` archived. This EPIC, `one-session-discovery` and `prototype-first-workflow` all edit `skills/product-discovery/SKILL.md` and `tests/manual/product-discovery.feature`: none waits for another, and each that lands later rebases and merges the requirement text.

## Why

The owner named three ways to prototype; one of them, "static html with jabascript for quick and live
ui mocks", has no method. `product-discovery` builds only a React prototype, which needs a package
install and a dev server before the first screen is seen (F-2). Asked for a page without a skill, an
agent typed made-up rows and names into it (F-1).

## Appetite

`MEDIUM`: one new capability, a second medium in one existing skill, with its template, one script
mode and tests; no other owner moves.

## Kind

general: a change to the method and its assets.

## Solution outline

- A *medium* is what the person looks at during discovery: **static** (plain HTML and JavaScript) or
  **React** (today's prototype).
- The agent asks which, with a recommendation, before the first screen.
- A static mock is copied into `prototype/`, takes its data from the model's example instances and
  opens from disk. Change, reload, look.
- Each static prototype has its own browser test, installed after the first screen is seen.
- Screens, rows, fate decision and seed work as they do today.

## Success measure

- Measured: in one trial of the six turns of the `product-discovery` baseline protocol, with the
  first turn asking for static pages: the protocol's six yes-or-no questions, and, before the first
  screen opens, the number of packages installed and of commands that install or start something,
  the project's own LinkML aside.
- Inputs: the protocol and `tests/fixtures/prototype/model/`.
- Baseline: the same trial with today's skill (task 1.1). The React path needs `npm ci`, a browser
  install for its test and a dev server.
- Target: 6 of 6; both counts zero.
- Not reached by: typing rows into the page, skipping screen records, loading a library from the web.

## Demo

The owner asks to see two screens as static pages. The agent runs one command and gives a file to
open, showing the model's example rows. It then says what it installs for the browser test, runs the
test and reports it. The owner asks for a change, reloads, sees it, hears the test still passes,
approves, and reads a seed that names the medium `static`.

## Key decisions

- **DEC-1** Static is a second medium of discovery's screens phase, not a style, skill or agent.
  Because: `development-styles` DEC-1. So: `product-discovery` owns it, and every rule that does not
  name React holds for both media.
- **DEC-2** A static mock is plain HTML and JavaScript: to open it takes no package, build step,
  server or library from the web. Because: quick. So: the model step writes one `data.js` the page
  loads from disk.
- **DEC-3** The medium is asked once per prototype, before the first screen, with both options.
  Static is recommended; React when the screens must run against a real backend or the code is to
  be kept. Because: the person knows the options. So: no new project-setup question.
- **DEC-4** A static mock is checked by the model step and by its own browser test, one test per
  screen; no type check and no lint. Because: the owner's word, "Add a browser test per static
  prototype". So: Playwright is installed once, after the first screen is seen, and no screen is
  called ready while the test fails or has not run.
- **DEC-5** The seed names the medium and lists each domain's operations in words. Because: the later
  implementation must serve one contract whichever medium showed it.
- **DEC-6** `prototype/` holds one medium. A change of medium rebuilds the screens and keeps the
  story, the screen rows and the instances.

## Rabbit-holes

- Converting a static page into React, or sharing screen code between the media.
- A linter for the person's static page, or a test that reads more than the screens show.

## No-gos

- No new skill, agent or development style; no change to `development-style`'s data, the promotion
  gate or `project-setup`.
- No CSS or JavaScript framework, no design system content, no live backend in a static mock.
- No record-schema change; no narrative-to-model workflow (`prototype-first-workflow`); no platform
  work (`low-code-realisation`).

---

## What Changes

- `skills/product-discovery/`: `SKILL.md`, a new `references/static.md`, `assets/static/`, the seed
  form, a static mode of `prepare_model.py`, the static template's browser test.
- Tests, a trigger probe, the manual feature, `README.md`, `CHANGELOG.md`, generated files.

## Capabilities

### Modified Capabilities

- `product-discovery`: the two media, the static mock and its model step.

## Impact

Business users who want to see screens before anything is installed for them.

## Open questions for the owner

None; the closing decision round is answered (`inputs/qa.md`).
