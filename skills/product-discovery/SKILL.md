---
name: product-discovery
description: Use when a business user wants to say what a product or feature must do and see it as screens before an EPIC is shaped ("brainstorm the product", "sketch the screens", "show it to me"); it talks it through, builds a clickable prototype on model data, static or React, and leaves a seed. Not for UI tests (ui-testing).
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: spec-driven
  type: methodology
  stage: shape
  maturity: experimental
---

# Product discovery

Unguided, an agent writes files before the person agrees, adds fields nobody asked for, types
made-up rows into a mock page and leaves no record. Here: talk, go, prototype, approve, decide, seed.

## Quick Start

"Our clerks lose track of requests; show me." Ask, read back, wait for the go, then build a list
and a detail screen on the model's example requests. "Add who is responsible", but no model class
has it: "The data holds no such field. What should it say, and who fills it in?" No name is made up.

## Rules

**The prototype invents nothing.** Each screen, field and action traces only to what the user said
or approved; the model gives only the names and values of what they asked for. A gap is a question,
and so is a model field they did not mention,
a loading, empty or error message and the Back button: ask first, or leave out.

### 1. Talk, writing nothing

Ask, confirm and word it as `live-conversation` says. Topics, in order: who uses it and for what;
how it is done today and what hurts; the story from start to end; what each screen shows and lets
them do; what can go wrong; what is out; how they will know it works.

Read it all back with the change id: the change the user names, else a new kebab-case id; also a
new one if that change has a `proposal.md`. Before the go: no file, no branch.

### 2. After the go

Branch `feature/<id>` if none; write the story, in the user's words, to
`openspec/changes/<id>/inputs/seeds/story.md` and read it back.

No model or no example instances: no screen yet; build them with the user
(`conceptual-modelling`, *Model validation*).

Before the first screen, ask the medium with what else is open. **static** (recommended) opens in
a browser; its test, installed once a screen is seen, needs Node 22.13+, packages and Chromium.
**React** needs those first; for a real backend or code to keep. Record `Medium: static|react` in
`story.md`.

Read [`references/static.md`](references/static.md) when static: it gives the stack. Read
[`references/stack.md`](references/stack.md) when React: it gives the stack. `prototype/`
keeps one medium (no `Medium:` line but a `vite.config.ts`: React). To change it, ask, commit the old one and
rebuild the approved screens.

### 3. Loop: a screen, the user's word, the gates, a draft row

- Mock data is the model's example instances through the model step; never typed rows. A new case
  is a new instance, with the user's values; rerun the step.
- A field the user did not mention, in the model or not: ask before showing it. If wanted and no
  model class carries it, show its label with no value and list it in the seed.
- React: `typecheck`, `lint` and `e2e` pass without loosening `strict`, disabling a rule, typing
  `any` or editing their configuration. Static: the model step and `uv run npm run e2e` pass. No
  test is skipped; no screen is ready or promoted before. Playwright craft: `ui-testing`.
- After each screen say what was built, what comes next and the choices: change, add, approve.
- Each screen gets a row in `architecture/modules/architecture/examples/screens.csv`:
  `id,title,status,realised_by,read_by,read_on,confirmation_strength,confirmation,serves`; id
  `SC-<n>`, status `draft`, strength `generated`, `serves` one or more use case ids, every other
  cell filled but `realised_by`, `read_by`, `read_on`.
- No use case covers it: first write `architecture/use-cases/<kebab-name>/spec.md` in the form of
  `architecture`'s `references/use-cases-cockburn.md`, then its row in
  `architecture/modules/architecture/examples/use-cases.csv`:
  `id,title,status,realised_by,read_by,read_on,confirmation_strength,confirmation,file,refines`.
  Fill `id`, `title`, `status` `draft`, strength `generated`, `confirmation` (why it stands),
  `file` (that full path, from
  `architecture/` on, unlike `decisions.csv`); `refines` only on a Blue row; the rest stay empty. UX decisions are ADRs
  (`architecture`, *Rules*).
- Run `make check-records`. First grep `scripts/quality/check_records.py` for `screens.csv`; absent,
  or exit 2 on the schema (raise `QUALITY_VERSION`), say the rows are unchecked and the scaffold
  needs updating.
- No `architecture/` folder: create none and no row; the seed holds screens and UX decisions in
  words.

### 4. On approval, only on their yes: the fate decision

1. Show what each row records (screen row, use case text, ADR text) as `living-specification`'s
   *Read-back* says; note which rows they read and agree with.
2. Then ask one question: `discard` (delete `prototype/`, keep the story), `promote` what was
   approved, or `drop` the idea (delete `prototype/`, record why, no shaping). In
   `openspec/changes/<id>/evidence/decisions-log.md` write the answer as `DEC-<n>`, and one line
   per file changed under `architecture/`: `DEC-<n> <full path>: <why>`; for `readers.txt` also the
   word `readers`. Only `promote` writes a seed or makes a row `planned`.
3. `promote` needs the business user's approval of the content and the technical owner's of the
   promotion (one person may hold both); with one missing, nothing is promoted. With both, the
   agreed rows go to `planned` (`realised_by` `<id>`, `read_by` the user, on
   `architecture/readers.txt` with their agreement, `read_on` today, strength `reviewed`); rerun the
   check. The archive makes them `present`; the change that builds a screen edits no row. Commit the
   prototype, ask the technical owner what to keep, write `inputs/seeds/prototype.md` from
   [the seed form](assets/prototype-seed.md), read it back, then delete the rest of `prototype/`.
4. In `prototype-first`, each outcome also passes `development-style`'s gate; elsewhere no gate
   entry, style or tier change.
5. `Makefile` has `page-read`: ask outright whether the user has read the architecture page, also
   when the check could not run; run `make page-read READER="<name>"` only on their yes.
6. After a promotion, end by saying: rows, story and seed are merged first, in a pull request with
   no `proposal.md`; shaping starts after, on a new branch.

A delivery subagent does only the prototype loop (the template, step 3), on an approved seed: nothing written
under `architecture/`; each gap, a new screen included, goes to the lead as a question. No medium
in the seed: ask only the lead.

## Boundary & Related Skills

**Owns:** the order of topics, the go, the prototype loop, the screen rows' life, the fate question
and the seed.
**Does not own:** styles and gates (`development-style`), asking (`live-conversation`), UI tests (`ui-testing`), use cases and ADRs
(`architecture`), the model (`conceptual-modelling`), homes and the fit test
(`living-specification`), shaping the EPIC from the seed (`epic-planning`).
