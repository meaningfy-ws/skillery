> Derives from: `proposal.md` (EPIC prototype-first-workflow)

## Records touched

`product-discovery` spec (delta in `specs/`); `development-styles` spec, read only; the record
classes `UseCase` and `Driver` of `records.yaml`, used as they are.

## Context

- `product-discovery` owns the story, the screen loop and the seed. It writes screen and use-case
  rows, never driver rows, and names a model in `prototype/prototype.json`.
- This work starts after `one-session-discovery`, which gives one question round, one read-back with
  a picture of the model's links, an explicit go, and **no file written before the go**. Every task
  reads the skill as it then stands and keeps those rules.
- `static-page-medium` edits the same skill: a second screen medium in `prototype/`.
- `live-conversation` has the "visual to correct" form; `conceptual-modelling` has diagrams of a
  LinkML model generated from it, never hand-drawn. `gen-erdiagram` prints Mermaid to standard
  output.
- No code index symbol changes: the script is new, so no `impact` lines apply.

## Goals / Non-Goals

**Goals:** a drafting step from narrative to use cases, drivers, model and instances; a diagram of
that model that the person corrects; a check that the draft adds nothing unsaid.

**Non-Goals:** the EPIC's No-gos.

## Decisions

### D-1 Where the draft goes
Before the go the draft, its model file and the words file (D-2) are in a scratch folder outside the
repository. On the go they move to their homes:

| Repository | Use cases and drivers | Model and instances |
|---|---|---|
| has `architecture/` | rows of `use-cases.csv` and `drivers.csv`, status `draft`, strength `generated` | the model's home as `conceptual-modelling` names it |
| has none | no row; the needs stay in the story file, and the seed writes them in words | a `model/` folder inside `prototype/`, always a kept part at a promotion |

A driver row: `source` is who said it and the date, `confirmation` the quote; `shapes`, `owned_by`
and `priority` stay empty. Because: it is what the skill already does for screen rows, and nothing is
written before the go. So: no schema change.

### D-2 The words file
`inputs/seeds/words.md` holds only what the user typed, verbatim: the story, the answers and the
corrections, each appended as it is given (in the scratch folder until the go). It never holds the
agent's read-back. Because: the story file also carries the agent's claims, so quoting it would let
the draft source itself. So: the check reads this file and no other.

### D-3 The check
`skills/product-discovery/scripts/check_draft_trace.py [--base <schema>] <schema> <words file>...`,
run with `uv run`. It reads the YAML of the schema and of every local file it imports (an import
with a `:` in it is external and skipped).

- **Elements:** classes, class attributes, slots, enumerations, permissible values.
- **Slot use:** an entry added to a class's `slots` list counts as an element. It is sourced when the
  slot itself is new and sourced, or when the class's `slot_usage` entry for it carries a `source`.
- **Exempt:** an attribute or slot named `id` with `identifier: true`, and no other; with `--base`,
  an element or slot use the base schema already holds. The base is the model as it was before the
  draft (the untouched files before the go; after it, a copy of the model folder at the branch's
  start).
- **Source:** `annotations.source`, in the short form or the `{tag, value}` form.
- **Match:** the quote, lower-cased with white space collapsed, occurs in one words file and has at
  least two words.
- **Exit:** 0 clean; 1 one line per finding, `<file>: <kind> <name>: <no source | quote not found |
  quote too short>`; 2 a schema, base, words file or import that cannot be read.

Because: the person is not asked to define terms one by one, so a deterministic check replaces that
guard. So: the skill runs it after every draft or model edit, before showing anything. Read-only and
safe to retry.

### D-4 The step, between the story and the read-back
1. From the story, draft the use cases, drivers, model and instances (D-1).
2. Check (D-3). What has no quote is removed or goes into the session's one question round.
3. After the round, update and check again, then put into the read-back: terms in plain words, two
   or three example records, the needs heard, and the diagram (D-5), followed by "what is wrong or
   missing?", that it is a draft nobody has reviewed, what comes next and the options.
4. On the go, move the draft to its homes (D-1) and run the existing record and model checks.

Instance values come from the user's own examples; with none, the round asks for two real cases.
Driver areas are cited from `architecture`'s `references/business-requirements-to-architecture.md`,
limited to users and scale, integration, and security. The step's detail lives in
`references/draft.md`; `SKILL.md` gains a pointer of at most 400 bytes (RISK-5). The seed form gets
`## Needs heard` (driver ids, or words with no folder) and, under the model section, `Model reviewed
by <name> · <date>`.

### D-5 The diagram and its corrections
The diagram is the Mermaid output of `uv run gen-erdiagram <model>`, generated at every showing,
never drawn or edited by hand and never committed. It stands in the reply as a `mermaid` block, and
the same block is written to a scratch file whose path is given, for a viewer that renders it.
Permissible values do not appear in it; they are in the plain-words terms.

The person corrects in their own words. The agent appends the words (D-2), changes the model (never
the diagram), checks, and shows the new diagram. At the read-back this confirms only the corrected
claim; after the go, a screen correction that changes the model shows the new diagram in that turn,
with no new question round.

## Algorithm / approach

```
story -> draft (scratch) -> check -> the one round -> update, check
  -> read-back: terms, records, needs, diagram <-> corrections -> go -> homes -> screens
```

Worked example. Story: "Our clerks lose track of requests. Each request has a date and someone who is
responsible." Draft: class `Request` (`source: "lose track of requests"`), attributes `id`
(identifier, exempt), `received` (`source: "request has a date"`), `responsible`
(`source: "someone who is responsible"`). A `priority` attribute has no quote: the check exits 1, and
the agent removes it or asks. No sentence states a number of users: no driver, one question. The
person looks at the diagram and writes "each request also has a due date": the words are appended,
the model gets the attribute, the diagram is generated again. A correction to a permissible value
changes the plain-words terms, not the diagram, and the message says so.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Quote the read-back or the story file as a source | quote the words file | the draft would source itself (RISK-1) |
| Add a status, date or constraint "every system has" | ask | invention |
| Draw or touch up the diagram | change the model and generate again | it would differ from the model (INV-2) |
| Write the draft into the repository to show it | keep it in the scratch folder until the go | nothing is written before the go |
| Show LinkML to the business user | terms, records and the diagram | DEC-2 |
| Call the model validated | say drafted, unreviewed | DEC-4 |

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Every element the draft added to the model, identifiers aside, quotes words the user typed | state | holds: `responsible` quotes the story; breaks: `priority` with no quote | create: first draft; update: correction, field asked at a screen; replace: redraft; delete: none (removing adds nothing; a quote lives on its element); bulk or import: an imported module; internal: none (the model and diagram steps only read the schema) | the check (D-3) | one property in `tests/test_draft_trace.py`: for generated schemas with attributes, slots, enum values and imported modules, the check passes exactly when every non-exempt element has a findable quote |
| INV-2 | Every time the draft or a changed model is shown, the diagram is generated from the model as it then is, with what comes next and the options | history | holds: a removed field is gone from the next diagram; breaks: the old diagram is pasted again | create: first draft; update: correction at the read-back or a screen; replace: redraft; delete: an element removed by correction; bulk or import: an existing model drafted onto; internal: none | `product-discovery` | manual scenarios of `evidence/draft.feature`: "plain-words draft" (create, replace), "a diagram correction changes the model" (update, delete), "an existing model is in the diagram" (bulk) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Element without a quote, or a quote not in the words file | check exits 1 | remove it or ask; never add a sentence to the words file for the user |
| The person only says yes to an element the agent proposed | no quote to find | ask them to say it in a sentence, or leave it out |
| Schema, base, import or words file unreadable | check exits 2 | say so; show no draft as checked |
| LinkML or `uv` missing | the check or generator does not run | say the draft cannot be checked or drawn and why, as `references/stack.md` says for the model step; the person goes on with terms and records, or stops |
| The diagram does not render where the person reads | they say so | give the scratch file's path; the terms and records stay the fallback |
| Story too thin to draft a class | no class with a quote | ask in the round; draft nothing made up; no diagram |
| Session lost before the go | the scratch folder is gone or unknown | nothing was recorded; repeat the round |
| Session resumed after the go | the files are on the branch | read them, run the check, say the status, show the diagram again |
| The medium in `prototype/` is changed or replaced | `static-page-medium`'s confirmation | the model folder inside `prototype/` is kept |
| Drivers table absent in an older project | the record check's existing schema error | as `product-discovery` says for screen rows: the rows are unchecked and the scaffold needs updating |
| Fate `discard` or `drop` | the fate decision | draft rows are left as the skill leaves them today; a model inside `prototype/` goes with it |
| Two approvals given, model not reviewed | seed has no reviewer line | nothing is promoted |

## Risks / Trade-offs

- **RISK-1** The check passes and the draft still says more than the user did: a quote that does not support its element, a constraint or an inherited field, or an example value (the check reads the schema, never the instances). Likelihood medium, impact medium. Mitigated by the plain-words confirmation, the diagram, the example records and the review at promotion.
- **RISK-2** A drafted model is taken as a validated one, the more so once the person has corrected its diagram. Likelihood medium, impact high. Mitigated by DEC-4 and the seed's reviewer line.
- **RISK-3** The baseline is on 5.2.0, which lacks `one-session-discovery`, so part of the difference in the trial may be that EPIC's doing. Likelihood high, impact low. The four gap criteria of task 1.1 concern only this EPIC's step.
- **RISK-4** At the Script tier the drafted model dies with a discarded prototype. The words and the story stay, so the draft can be made again.
- **RISK-5** `one-session-discovery`, `static-page-medium` and this EPIC all add to `product-discovery/SKILL.md`, already over its lean target (6.7 KB against 6 KB), so the summed edits may pass its prose budget. Likelihood high, impact low to medium. This EPIC keeps its detail in `references/draft.md` (D-4); the later to land rebases.
- **RISK-6** A business user cannot read an entity diagram, or it does not render where they work. Likelihood medium, impact medium. The plain-words terms and records stand beside it.

## Open Questions

None for the builder. The owner's open choices are in `evidence/decisions-log.md`, *closing round*.
