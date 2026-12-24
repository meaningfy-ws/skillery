# EPIC: One-session discovery

**Parents:** seed `inputs/seeds/2026-12-24-owner-seed.md`; failure case `inputs/failure-case.md` F-1; `development-styles` DEC-1, DEC-4
**Starts after:** none. Edits the same files as `low-code-realisation` (`development-style`, the `meaningfy-building` docs page, `CHANGELOG.md`, possibly `product-discovery`): the second to land rebases. `static-page-medium` edits `skills/product-discovery/SKILL.md` and `tests/manual/product-discovery.feature` too: the later to land rebases.

## Why

A business user who wants to see their application is asked in pieces: the story, then the model,
then use cases as screens appear, under three skills (F-1). Each stop is waiting time, and nobody
can tell how many are left. The owner wants a faster low-code cycle, and discovery is its first
part; `prototype-first` shares it.

## Appetite

SMALL: one behaviour of one skill, one routing rule in a second, a manual feature and the docs.

## Kind

general: a change to the method.

## Solution outline

Discovery phases 1 to 4 run as one session led by `product-discovery`: one question round, one
read-back with the person's go, the records written, then screens shown and corrected one at a
time. Approval, fate decision and seed stay as today. Each phase's owner still gives the form and
checks of its record.

## Success measure

Two measures on one trial case with the person's answers written down beforehand, from the first
message to the last screen accepted: (a) operations, one per message the person sends, (b) the
elapsed time of the trial session. Baseline: the same case on the released catalogue 5.2.0, run by
the same person. Met when both are lower than the baseline, there is exactly one question round
before the first screen and no record or check is missing. Not used to reach it: a case changed
after the baseline, answers volunteered beyond it, several screens accepted at once, or a record or
check dropped.

## Demo

A person in a business or engineering role plays the business user on the trial case: one round, one read-back, then screens one by
one, seeing at each pause where they are, what comes next and the options.

## Key decisions

- **DEC-1** One session and one question round cover story, use cases and model; screens are still shown and corrected one by one. Because: the owner's choice. So: everything is asked before the first screen in one message, and each turn shows one screen.
- **DEC-2** The same records and checks: story, use case text and row, model and examples, competency questions with agreed answers, the domain person's review, screen rows, UX decisions, the three gates, the record check, the fate decision. Because: the owner's choice. So: none is removed or weakened.
- **DEC-3** `product-discovery` leads the session; `architecture` and `conceptual-modelling` keep the form of their records, and `phases.tsv` is unchanged. Because: `product-discovery` already owns the order of topics. So: the two owner skills are not edited. Not: a new session skill; it would own the same order.
- **DEC-4** The read-back and go are the one confirmation of story, use cases and model; an open item is listed, never filled in, and asked at the screen that needs it. Because: a second round would undo DEC-1, and the prototype invents nothing. So: only an item that leaves no screen buildable is asked inside the read-back.
- **DEC-5** Every message that waits for the person says where the session stands, what comes next and the options. Because: the owner's invariant. So: the screen loop counts "screen n of m".
- **DEC-6** "Faster" is shown by two measures, operations (messages) and elapsed time, on one fixed case against 5.2.0, and claimed for that case only; any person in a business or engineering role may run the trial. Because: the owner's choice. So: case, role and both figures are recorded in `evidence/`.

## Rabbit-holes

- A round so long that the person skims it: few questions, grouped by the three subjects.
- Drawing the workflow prototype phase into the session: it stays where `phases.tsv` has it.

## No-gos

- No change to the styles, their questions, their phases or the promotion gate.
- No platform knowledge or workflow prototype (`low-code-realisation`), no narrative-to-model workflow (`prototype-first-workflow`), no static-page medium (`static-page-medium`).
- No change to the prototype template, record schema, gates or seed form.
- No new skill or agent, and no description change.

---

## What Changes

- `product-discovery`: one session, one round, one read-back, screens one at a time.
- `development-style`: one routing rule for the discovery phases.
- Manual feature, trial evidence, bundle docs page, changelog.

## Capabilities

### New Capabilities

### Modified Capabilities
- `product-discovery`: discovery is one session with one question round and one confirmation.

## Impact

- Files: see `tasks.md`. `prototype-first-workflow` starts after this change is archived.
