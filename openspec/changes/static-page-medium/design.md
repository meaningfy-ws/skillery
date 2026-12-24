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
`assets/static/` holds `index.html`, `app.js`, `prototype.json` (`{"schema": "", "instances": []}`)
and `.gitignore` (`data.js`). Starting a static mock: copy its content, hidden file included, to
`prototype/`, and `assets/template/scripts/prepare_model.py` to `prototype/scripts/`. Because: one
script, one home. So: `assets/static/` holds no copy of it.

### D-2 The static mode of the model step
`prepare_model.py --static <prototype.json> <path>/data.js`, run from `prototype/` as
`uv run python scripts/prepare_model.py --static prototype.json data.js`.
It reads, cleans and validates instances exactly as today and writes one file:
`window.DATA = {"<instance file stem>": [...]};`. No types, no domains. With an empty `schema` it
writes `window.DATA = {};`. It writes or removes that one file and nothing else.
Exit codes as today (1 instance breaks the model, 2 cannot run); after any failure `data.js` is gone.
A target not named `data.js`, or that is a folder or a link, exits 2 and touches nothing. Two
instance files with one stem exit 2, as today. Because: a mistyped target
must not overwrite `index.html` or an instance file. So: the folder-cleaning `write` of today is not
called in this mode; `build`'s reading and validation is split out and shared.

### D-3 The page
`index.html` holds one `<main>` and loads `data.js`, then `app.js`. Each screen is one function of
`app.js` that replaces the content of `<main>`; there is no router. `app.js` renders with DOM calls
and `textContent`, never `innerHTML` with data. Clean template: heading `Home`, text `No screens yet.`. When `window.DATA` is
undefined it shows `No data: run the model step.` and renders no screen. No `fetch`, no address of
another host.

### D-4 What the skill says
`SKILL.md` gains the medium question (DEC-3) after the go and before the first screen, asked together
with whatever else is open then, and recorded in `inputs/seeds/story.md` as `Medium: static|react`.
Step 3 names each medium's check; the React gates are scoped to React. `description` names both
media. `references/static.md` holds the copy commands, the model step, the page's rules (D-3), one
list-and-detail example and "open the page, or ask the person to, before saying a screen is ready".
`references/stack.md` stays React's. The seed form gains `Medium:` and, under *Domain interfaces*,
"for a static mock, written from what each screen reads and changes". A delivery subagent takes the
medium from the seed and, without it, asks the lead and nobody else. With `prototype/` present and no
`Medium:` line, a `package.json` in it means React. Before a change of medium the old `prototype/` is
committed.

### D-5 Status and options
The skill's medium question names both options, what each needs and the recommendation. After each
screen the reply says what was built, what comes next and the choices (another change, another
screen, approve). Because: the owner's first invariant.

## Algorithm / approach

Loop for a static screen: edit `app.js`; on a new case add an instance and rerun the model step;
reload; look; ask; add the `SC-` row as today. The model step is safe to rerun.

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

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | `data.js` holds only instances that passed validation in the latest model step | state | holds: valid instances written; breaks: an old `data.js` survives a failed run | create: first run; update: instance edited; replace: schema changed; delete: instance file removed; bulk or import: many instances, one bad; internal: a failed run | `prepare_model.py` | create: `test_static_writes_instances`; update: `test_static_rewrites_edited_output`; replace: `test_static_schema_change_fails`; delete: `test_static_missing_instance_fails`; bulk: `test_static_one_bad_of_many_fails`; internal: `test_static_failure_removes_data` |
| INV-2 | The static model step changes no file but its `data.js` | state | holds: neighbours unchanged; breaks: a target `index.html` overwritten | create: a run; update: a rerun; replace: a wrong target name; delete: a failed run; bulk or import: none; internal: none | `prepare_model.py` | create and update: `test_static_leaves_neighbours`; replace: `test_static_refuses_other_target`; delete: `test_static_failure_removes_data` |
| INV-3 | The person knows the status, what comes next and the options | state | holds: the medium asked with both options; breaks: React installed unasked | create: screens start; update: a screen changed; replace: medium changed; delete: prototype discarded; bulk or import: several changes in one turn; internal: the model step fails | `product-discovery` | manual, `features/static-mock.feature`: create "The medium is offered with its options"; update and bulk "Each screen ends with what comes next"; replace "Changing the medium is confirmed"; delete "Discard says what remains"; internal "A failed model step is reported with the next step" |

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
| `prototype/` already holds a prototype | the agent reads it before copying | keep its medium; a change is confirmed first (DEC-6) |

## Risks / Trade-offs

- **RISK-1** Rows typed into `app.js` are seen by no check (medium, medium). Accept; the React
  medium has the same gap in `mock.ts`.
- **RISK-2** A static mock is taken for a working product (medium, medium). Mitigated: the fate
  decision, and the seed names the medium.
- **RISK-3** A later change breaks an earlier screen and no test notices (medium, low). Accept
  (DEC-4).
- **RISK-4** Other EPICs rewrite the same `SKILL.md` steps and spec requirements (high, low).
  Mitigated: at each stage start, re-read both and apply D-4 to the text then present.
- **RISK-5** `SKILL.md` is 6157 bytes, already over the advisory lean target of 6144, and
  `one-session-discovery` and `prototype-first-workflow` add to it too (high, low). Accept the
  advisory; this change adds at most 600 bytes, the detail going to `references/static.md`.

## Open Questions

None.
