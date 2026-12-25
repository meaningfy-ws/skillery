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

"Our clerks lose track of requests; show me." One question round, one read-back, the go, then a list
and a detail screen, one at a time, on the model's example requests. "Add who is responsible", but no
model class has it: "The data holds no such field. What should it say, and who fills it in?" No name
is made up.

## Rules

**The prototype invents nothing.** Each screen, field and action traces only to what the user said
or approved; the model gives only the names and values of what they asked for. A gap is a question,
and so is a model field they did not mention,
a loading, empty or error message and the Back button: ask first, or leave out.

**Every message that waits for the person says where the session stands, what comes next and the
options**: the round, the read-back, a blocking question, a screen, the approval, the fate question
and a resume.

### 1. One round, one read-back, writing nothing

Story, use cases, model and screens are one session. Read the project's model and use cases, then
send one message, asked and worded as `live-conversation` says, with only what neither they nor the
person's messages so far answer. Before you write the round, list for yourself the claims those
messages give and strike every question, or part of one, that a claim answers; the claim goes into
the read-back. With "what hurts" told, ask how it is done today but not where it goes wrong; the
other open topics stay:

| Group | Topics |
|---|---|
| Story | who uses it and for what; how it is done today; what hurts; start to end; what can go wrong; what is out; how they know it works |
| Use cases | who does what to reach which result; what each screen shows and lets them do |
| Model | which things there are and how they relate; one real example of each; which questions the data must answer, with the example's answer |
| Medium, if no `prototype/` | **static** (recommended): opens in a browser; its test, installed once a screen is seen, needs Node 22.13+, packages and Chromium. **React** needs those first; for a real backend or code to keep |

Read [`references/draft.md`](references/draft.md) when a story is told, with or without a model: it
adds the draft of use cases, drivers, model and instances, its check and diagram.

Read back once, as numbered claims: story; use cases; the recorded model and use cases you will use,
by name; the draft's terms, records, needs and diagram; competency questions with answers; screen list; `Medium: static|react`; open items; change id (the
change the user names, else a new kebab-case id; also a new one if that change has a `proposal.md`).
A correction re-confirms only that claim; only an explicit yes is the go. Before it: no file, no
branch. An unanswered item is open: never fill it; ask at the screen that needs it. If no screen can
be listed, ask in the read-back only what the first one needs.

### 2. After the go, every record

Branch `feature/<id>` if none. First write the whole confirmed read-back to
`openspec/changes/<id>/inputs/seeds/story.md`: the story in the user's words, the other claims, who
confirmed and when. Then the use case texts and rows (form: step 3; no `architecture/` folder: they
stay in the story file), then move the draft to its homes. The read-back
confirms its claims, not the model, which stays unreviewed; note who confirmed in
`openspec/changes/<id>/evidence/`. A model imported from another repository stays unchanged; what
it lacks goes to the seed.

Before the first screen ask only about a confirmed claim that cannot be recorded as stated, such as
example values that contradict each other; fix your own modelling mistakes. Show the story with the
first screen, without waiting.

Read [`references/static.md`](references/static.md) when static: it gives the stack. Read
[`references/stack.md`](references/stack.md) when React: it gives the stack. `prototype/`
keeps one medium (no `Medium:` line but a `vite.config.ts`: React). To change it, ask, commit the old one and
rebuild the approved screens.

### 3. Loop: a screen, the user's word, the gates, a draft row

A delivery subagent does only this loop, on an approved seed: nothing written under `architecture/`;
each gap, a new screen included, goes to the lead as a question. No medium in the seed: ask only the
lead.

- One screen of the confirmed list per turn, as "screen n of m", with what comes next and the options:
  correct, accept or stop. Write its row on acceptance. A new screen asked for joins the list;
  restate m. That screen, or an answer to an open item, goes into the story file in the same turn,
  not at the end: the screen into the screen list, the answer beside its open item.
- A correction that proves a recorded claim wrong updates that record in the same turn; rerun its
  check and say which record changed, with no new round.
- On resume, no story file: run the round again. With one, read it (added screens and answered
  items too) and the rows before showing a screen, say what is recorded, write only what is missing and continue at the first screen with no row; no
  `architecture/` folder: say no row shows what was accepted and show the screens again.
- Mock data is the model's example instances through the model step; never typed rows. A new case
  is a new instance, with the user's values; rerun the step.
- A field the user did not mention, in the model or not: ask before showing it. If wanted and no
  model class carries it: a model of this repository, drafted or drafted onto, takes it with their
  quote, then the draft's check and a new diagram; with an imported model, show its label with no
  value and list it in the seed.
- React: `typecheck`, `lint` and `e2e` pass without loosening `strict`, disabling a rule, typing
  `any` or editing their configuration. Static: the model step and `uv run npm run e2e` pass. No
  test is skipped; no screen is ready or promoted before. Playwright craft: `ui-testing`,
  except its UI-1 and UI-8.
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
  `architecture/` on, unlike `decisions.csv`); `refines` only on a Blue row; the rest stay empty.
- A UX decision is an ADR (`architecture`, *Rules*): a page and a `decisions.csv` row.
- Run `make check-records`. Its failure for the page reading stays until step 4.5: go on.
  First grep `scripts/quality/check_records.py` for `screens.csv`; absent,
  or exit 2 on the schema (raise `QUALITY_VERSION`), say the rows are unchecked and the scaffold
  needs updating.
- No `architecture/` folder: create none and no row; the seed holds screens and UX decisions in
  words.

### 4. On approval, only on their yes: the fate decision

1. Show what each row records (screen row, use case text, ADR text) as `living-specification`'s
   *Read-back* says. A row whose content the read-back or an accepted screen, with the choices made
   on it, confirmed is agreed: do not ask about it again. Ask only about what a text says that
   neither confirmed, in the same message as step 2's question.
   Their answer to the message that shows the rows counts as the reading.
2. Then ask one question: `discard` (delete `prototype/`, keep the story), `promote` what was
   approved, or `drop` the idea (delete `prototype/`, record why, no shaping). In
   `openspec/changes/<id>/evidence/decisions-log.md` write the answer as `DEC-<n>`, and one line
   per file changed under `architecture/`: `DEC-<n> <full path>: <why>`; for `readers.txt` also the
   word `readers`. Only `promote` writes a seed or makes a row `planned`.
3. `promote` needs the business user's approval of the content and the technical owner's of the
   promotion (one person may hold both); with one missing, or the drafted model unreviewed, nothing is promoted. With both, the
   agreed rows go to `planned` (`realised_by` `<id>`, `read_by` the user, on
   `architecture/readers.txt` with their agreement, `read_on` today, strength `reviewed`); rerun the
   check. The archive makes them `present`; the change that builds a screen edits no row. Commit the
   prototype, ask the technical owner what to keep, write `inputs/seeds/prototype.md` from
   [the seed form](assets/prototype-seed.md), then delete the rest of `prototype/`, never
   `prototype/model/`. Say in the next message what the seed holds: what is confirmed, and what you
   derived and nobody has read, the domain interfaces. Ask the business user only about the derived
   part and a new point; only their explicit yes fills the seed's `## Approval`.
4. In `prototype-first`, each outcome also passes `development-style`'s gate; elsewhere no gate
   entry, style or tier change.
5. `Makefile` has `page-read`: ask outright whether the user has read the architecture page, also
   when the check could not run; run `make page-read READER="<name>"` only on their yes.
6. After a promotion, end by saying: every file the session wrote, with the use case and ADR texts,
   `readers.txt`, `evidence/` and the kept part of `prototype/`, is merged first, in a reviewed pull
   request (`meaningfy-git-workflow`) with no `proposal.md`; shaping starts after, on a new branch.

## Boundary & Related Skills

**Owns:** the one discovery session, its question round, read-back and go, the prototype loop, the screen rows' life, the fate question
and the seed.
**Does not own:** styles and gates (`development-style`), asking (`live-conversation`), UI tests (`ui-testing`), use cases and ADRs
(`architecture`), the model (`conceptual-modelling`), homes and the fit test
(`living-specification`), shaping the EPIC from the seed (`epic-planning`).
