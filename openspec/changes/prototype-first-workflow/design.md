> Derives from: `proposal.md` (EPIC prototype-first-workflow)

## Records touched

`product-discovery` spec (delta in `specs/`); `development-styles` spec, read only; the record
classes `UseCase` and `Driver` of `records.yaml`, used as they are.

## Context

`product-discovery` owns the story, the screen loop and the seed. It writes screen and use-case rows,
never driver rows, and names a model in `prototype/prototype.json`; with no model it builds one with
the user through `conceptual-modelling`. `one-session-discovery` changes the order and the questions
before this work starts, so every task reads the skill as it then stands and keeps its one round.
There is no code index symbol to change: the script is new, so no `impact` lines apply.

## Goals / Non-Goals

**Goals:** a drafting step from narrative to use cases, drivers, model and instances; a check that
the drafted model adds nothing unsaid.

**Non-Goals:** the EPIC's No-gos.

## Decisions

### D-1 Where the draft goes
| Repository | Use cases and drivers | Model and instances |
|---|---|---|
| has `architecture/` | rows of `use-cases.csv` and `drivers.csv`, status `draft`, strength `generated` | `architecture/model/` |
| has none | no row; the needs stay in the story file, and the seed writes them in words | `prototype/model/`, always a kept part at a promotion |

A driver row: `source` is who said it and the date, `confirmation` the quote; `shapes`, `owned_by`
and `priority` stay empty. Because: it is what the skill already does for screen rows. So: no schema
change.

### D-2 The sources
The source is the change's `inputs/seeds/story.md`; an answer used as a source is first appended
there, under `## Answers`, in the user's words, and read back. If `one-session-discovery` left a
committed answers file, that file is passed too, instead of the appended heading. Because: a quote
must be checkable against a file in git. So: the check takes one or more source files.

### D-3 The check
`skills/product-discovery/scripts/check_draft_trace.py [--base <git ref>] <schema> <source>...`,
run with `uv run`. It reads the YAML of the schema and of every local file it imports (an import
with a `:` in it is external and skipped).

- **Elements:** classes, class attributes, slots, enumerations, permissible values.
- **Slot use:** an entry added to a class's `slots` list counts as an element. It is sourced when the
  slot itself is new and sourced, or when the class's `slot_usage` entry for it carries a `source`.
- **Exempt:** an attribute or slot named `id` with `identifier: true`, and no other; with `--base`,
  an element or slot use the same file held at that ref. `<git ref>` is the commit the discovery
  branch started from; an unknown ref is exit 2, a file absent at a known ref is wholly new.
- **Source:** `annotations.source`, in the short form or the `{tag, value}` form.
- **Match:** the quote, lower-cased with white space collapsed, occurs in one source file and has at
  least two words.
- **Exit:** 0 clean; 1 one line per finding, `<file>: <kind> <name>: <no source | quote not found |
  quote too short>`; 2 a schema, source, import or ref that cannot be read.

Because: the person no longer confirms terms one by one, so a deterministic check replaces that
guard. So: the skill runs it after every draft or model edit, before showing anything. Read-only and
safe to retry.

### D-4 The skill text
`product-discovery` gets one step between the story and the screens: draft (D-1), check (D-3), show
in plain words (terms, two or three example records, needs heard), put gaps into the session's one
round, then say what was drafted, that it is unreviewed, what comes next and the options. Instance
values come from the user's own examples; with none, the round asks for two real cases. A later
model edit (a new field asked for at a screen) carries a `source` too and reruns the check.
Driver areas are cited from `architecture`'s `references/business-requirements-to-architecture.md`,
limited to users and scale, integration, and security. The seed form gets `## Needs heard` (driver
ids, or words with no folder) and, under the model section, `Model reviewed by <name> · <date>`.

## Algorithm / approach

Worked example. Story: "Our clerks lose track of requests. Each request has a date and someone who is
responsible." Draft: class `Request` (`source: "lose track of requests"`), attributes `id`
(identifier, exempt), `received` (`source: "request has a date"`), `responsible`
(`source: "someone who is responsible"`). A `priority` attribute has no quote: the check exits 1, and
the agent removes it or asks. No sentence states a number of users: no driver, one question.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Quote the agent's own read-back as a source | quote the user's story or answer | the draft would source itself (RISK-1) |
| Add a status, date or constraint "every system has" | ask | invention |
| Show LinkML or a class diagram to the business user | terms and example records | DEC-2 |
| Call the model validated | say drafted, unreviewed | DEC-4 |

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Every element the draft added to the model, identifiers aside, quotes words found in a source file | state | holds: `responsible` quotes the story; breaks: `priority` with no quote | create: first draft; update: correction, field asked at a screen; replace: redraft; delete: none (removing adds nothing; a quote lives on its element); bulk or import: an imported module; internal: none (the model step only reads the schema) | the check (D-3) | one property in `tests/test_draft_trace.py`: for generated schemas with attributes, slots, enum values and imported modules, the check passes exactly when every non-exempt element has a findable quote |
| INV-2 | After a draft or a redraft the person is told what was drafted, what comes next and the options | history | holds: the reply ends with all three; breaks: the reply shows screens with no word on the model | create: first draft; update: correction; replace: redraft; delete: none; bulk or import: none; internal: none | `product-discovery` | manual scenarios in `evidence/draft.feature`: "plain-words draft" (create, replace), "redraft keeps the sources" (update) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Element without a quote, or a quote in no file | check exits 1 | remove it or ask; never write a sentence into the story to satisfy it |
| Schema, import, source or ref unreadable | check exits 2 | say so, show no draft as checked |
| LinkML or `uv` missing | the model step's existing exit 2 | as `references/stack.md` says; no screen |
| Story too thin to draft a class | no class with a quote | ask in the round; draft nothing made up |
| The project already has a model | `--base <ref before the draft>` | only new elements need sources |
| Drivers table absent in an older project | the record check's existing schema error | as `product-discovery` says for screen rows: the rows are unchecked and the scaffold needs updating |
| Session resumed after the draft | the files are on the branch | read them, rerun the check, say the status |
| Fate `discard` or `drop` | the fate decision | draft rows and model are left as the skill leaves draft rows today; `prototype/model/` goes with `prototype/` |
| Two approvals given, model not reviewed | seed has no reviewer line | nothing is promoted |

## Risks / Trade-offs

- **RISK-1** The check passes and the draft still says more than the user did: a quote that does not support its element, a sentence the agent reworded into the story, a constraint or an inherited field, or an example value (the check reads the schema, never the instances). Likelihood medium, impact medium. Mitigated by the story and answers being read back, the plain-words confirmation with example records and the review at promotion; accepted beyond that.
- **RISK-2** A drafted model is taken as a validated one. Likelihood medium, impact high. Mitigated by DEC-4 and the seed's reviewer line.
- **RISK-3** `one-session-discovery` already drafts, or lands a different order. Likelihood medium, impact medium. Task 1.1 measures on top of it; with no gap the EPIC closes (DEC-6).
- **RISK-4** At the Script tier the drafted model dies with a discarded prototype. Accepted: the story stays and the draft can be made again.

## Open Questions

None.
