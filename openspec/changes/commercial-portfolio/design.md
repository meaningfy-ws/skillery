> Derives from: the EPIC `commercial-portfolio` (`proposal.md`), DEC-1 to DEC-16. Planning record:
> `inputs/planning-2026-12-05.md`; refresh: `inputs/portfolio-review-2026-12-22.md`; history:
> `evidence/decisions-log.md`.

## Context

On `develop` `b521c08d`, 2026-12-22:

- Delivered: tasks 1.1 to 3.5. The template, the reading protocol and the no-package-facts test
  exist; the three skills read a package; the catalogue holds no price.
- Still naming one package, or the old source of price or ladder: the files of 3.6 to 3.12.
- R2 is `orchestrate-external-skills`, archived 2026-12-13; its requirements are in the living
  spec `sales-method-ownership` (DEC-12).
- Claude Code only (P-0008): one CLI, whatever connector the session has.

## Goals / Non-Goals

**Goals (left):** no skill offers a price or a stage from anywhere but the package document or, for
a bespoke offer, the owner (DEC-1, DEC-10, DEC-14); the place of the packages is read from the
installation (DEC-16); two placeholder packages run through the skills and the template holds both.

**Non-Goals:** everything in the EPIC's No-gos; the external method pointers and the
orchestrator (R2's, delivered); the design of an offer (UC-W12); linking an offering to Odoo (Q-5).

## Decisions

### D-1 Where the three pieces live

- **General rules:** `semantic-consulting-coach/references/engagement-lifecycle.md`, same file name,
  so its citers keep their path; its heading stays "Discovery & Onboarding".
- **Reading protocol:** `semantic-consulting-coach/references/commercial-offerings.md` (≤ 3 KB):
  the steps, the error rows a reader meets, the source-citing rule. Other skills name
  `semantic-consulting-coach` and say when to load it; no link (`cross_skill_paths`, D-11).
- **Template:** `semantic-consulting-coach/assets/offering-template.md`, twelve fields, placeholders
  only; the owner copies it into wherever offerings live.

Not: a new skill (No-go); the protocol in each skill (three copies of one fact).

### D-2 The split of today's text (owner confirmed, Q-4)

Delivered in 2.1 and 3.1; the row-by-row table is `inputs/split-2026-12-05.md`. Package facts are
the names of the depths, durations, price basis, and the Decision Package as one stage's
deliverable; the rest is general.

### D-3 Price: the document sets it (DEC-10, DEC-14)

The price and its basis come only from the package; its own basis wins, and R2's effort frame
applies only to `estimation`'s numbers. Missing → name the field and ask; never estimate a price.
`estimation` runs where the basis needs effort or the owner asks for an effort check; its number
never replaces the document's price. A bespoke offer: effort from `estimation`, price from the
owner, output marked "no package".

### D-4 `proposal-writing` after the change

Delivered in 2.2: confirm the paid boundary → read the package (protocol) → frame its offer →
write the proposal and the SoW.

### D-5 `decision-package` after the change

Delivered in 2.3: it produces the deliverable only inside a paid stage whose package names one
(DEC-6), never in presale.

### D-6 Specs

- New `commercial-portfolio`: the two shaped requirements plus source citing, the catalogue index
  (D-10) and no package facts in skillery.
- `engagement-model`: req 1 MODIFIED: Discovery & Onboarding is sold in the stages the package
  states, not at two named depths; req 2 RENAMED and MODIFIED to "A fixed-frame stage has a safeguards
  mechanism", duration removed; req 5 MODIFIED: general rules in the lifecycle reference, package
  facts in package documents; Purpose line at archive.
- `sales-method-ownership` (written 2026-12-05): "The offer ladder has one owner and one set of
  names" RENAMED and MODIFIED to "The general commercial rules have one owner"; stage names come
  from a package (3.8, 3.9, 3.12). Narrowed on 2026-12-22 (assumed): it binds the text by which a
  skill advises, frames or writes an offer. The Odoo pipelines and tags (No-go), worked examples,
  and `docs/practice/`, which describes the roles in today's package, may name its stages. R2's requirements stay (DEC-12).
- `sales-pipeline-custodianship` (added 2026-12-22): the offer-catalogue requirement MODIFIED: the
  price comes from the package document the catalogue points to (DEC-13).
- `build-lifecycle` (#603): the two-depths requirement MODIFIED: the shallow depth feeds "the paid
  decision stage of the package in hand"; the doc follows in 3.6, the living spec at archive.

### D-7 Today's package becomes document 1

Delivered: the moved passages fill the template as document 1, placed by the owner outside the
repository (C-1, 2026-12-14); price, currency, terms and proof read "MISSING: owner to fill".

### D-8 Checks that move

- The blocking test `tests/test_no_package_facts.py` (1.4) walks every Markdown and YAML file under
  `skills/`: a duration near a stage or frame word, a currency amount near a package word, and the
  field line "Price and pricing basis" outside `offering-template.md` fail. The word lists live in
  the test; stage names alone are allowed. It pins the template at twelve fields. Lane: `make validate`.
- `tests/trigger_probes.yaml`: no new probe; 3.6 to 3.12 change no description.
- `proposal-writer.feature`: 3.10 changes the agent's behaviour, so its scenario changes first.

### D-9 Stage 4 runs on placeholder packages (DEC-16)

No real package is an input. Stage 4 builds two placeholder packages from the template in the
scratchpad: placeholder A states every field and names a decision deliverable; placeholder B
states every field, with other stage names and another pricing basis, and names none. Their
figures are invented and marked as placeholders; neither is D-7's document 1. The refusal
scenarios use a third, with fields removed.

**Record rule.** This repository is public. `evidence/acceptance.md` calls the packages
"placeholder A" and "placeholder B" and holds, per run: template fields present or missing, "every fact cited: yes" or
the count that is not, and pass or fail. No stage, amount or quotation. The drafts and the
placeholder packages stay in the scratchpad, are shown at 4.4 and never committed.

### D-12 The place of the packages is configuration (DEC-16)

Step 2 of the reading protocol takes the place in this order: the installation's offer catalogue,
when the session has one (the `offer_catalogue` note that `sales-operations`' configuration names;
its "Where its document lives" column); else the place the user or the session names; else it
asks. The protocol names `sales-operations` and links nothing (`cross_skill_paths`). The set-up
pages say that no package ships with the skills and that the catalogue is written after
installing. Not: a new key, file or environment variable; a package path in skillery.

### D-10 The offer catalogue becomes the portfolio index (DEC-13)

Delivered in 3.4: the catalogue lists offer, package, where its document lives and status, and no
price; a price comes from the package document; none → *ask first*. Seven files still take the
price elsewhere: two each in 3.7, 3.9 and 3.10, one in 3.12. **Which approval rule holds:** that of
`write-rules.md` in `sales-pipeline-custody`: a price the package document states needs no approval;
any other is *ask*.

The replacement texts of 3.7 to 3.12 are in `inputs/price-texts-2026-12-22.md`. In the `offer` phase,
`expect` becomes `[]`, since a fixed package price may need no effort; `enter` and `loads` keep
`estimation`: they detect the phase and allow the skill, they do not require it.

### D-11 Attack by subagent, 2026-12-05

Ten findings, each folded as a task, an error row or a RISK: `inputs/attack-2026-12-05.md`.

## Algorithm / approach

The reading protocol is delivered; its seven steps are in `commercial-offerings.md`, the only copy
(step 5 checks the fields, step 7 cites). It stores nothing; a rerun differs only if the document
changed, which step 7 shows.

The three examples (terms missing, price missing, a free deliverable) are scenarios of
`tests/features/commercial-portfolio.feature`; 3.11 adds the fourth: the document's price is below
our estimate → the draft quotes the document, and the gap goes to the owner as a note.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Fill a missing price | Name the field, ask | DEC-10 |
| A "typical package" example | Placeholders | No-go |
| Rename `engagement-lifecycle.md` | Keep the path | its citers |
| Change pipeline stages | Pointer only | No-go |
| Pick the package by sector | Ask | DEC-5 |

## Invariants

Confirmed by the owner (Q-6, 2026-12-05); *Kind*, *Home* and the path cells completed 2026-12-22.

| Id | Invariant | Kind | Home | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|---|---|
| INV-1 | No file under `skills/` states a package's duration, price or term | state | the test of D-8 | holds: "the package's duration"; breaks: "4–6 weeks, calendar-boxed" in a skill | create, update, replace, bulk or import: a skill file written; delete, internal: none | each path: `tests/test_no_package_facts.py`, which reads the whole tree, for durations and amounts; a term in words: the `@manual` review scenario (3.11) |
| INV-2 | The template's field list exists in one file | state | `offering-template.md` | holds: protocol says "the template's fields"; breaks: a skill lists the twelve fields | create, update, replace, bulk or import: a skill file written; delete, internal: none | each path: the same test, the field-line pattern |
| INV-3 | Every commercial fact in a produced proposal names its source | state | `commercial-offerings.md`, step 7 | holds: "price (source: <package>, reviewed <date>)"; breaks: an uncited price | internal: a skill run writes the draft; create, update, replace, delete, bulk or import: none | `@manual` "Every commercial fact in a proposal names its source" (4.1) |

## Error matrix

What a reader of a package meets (no location, no connector, two matches, a missing field, a retired
package, a contradiction, a discount, a bespoke offer) is delivered in `commercial-offerings.md`,
steps 1 to 6 and *When it goes wrong*. The rest:

| Failure | Detected by | Response | Fallback |
|---|---|---|---|
| Our estimate exceeds the document's price | effort check | quote the document; tell the owner | the owner decides |
| An example trips the test | test fails | placeholders | never an allow-list entry |
| The catalogue names no place for the package | step 2 | the user's or the session's place, else ask | stop, no draft |
| No bytes left (`sales-conversations`: 3.7, 3.12) | `prose_budget` | offset in the same PR | the owner decides |
| Unattended sales-agent run needs a fact | no one to ask | decision card | the deal waits |

## Risks / Trade-offs

- **RISK-1** Document 1 is not reachable. Likely: low; impact: high. Mitigation: ask or paste.
- **RISK-2, RISK-6, RISK-7** Collisions with R2 and `generic-task-test-profiles`; two price sources.
  Closed: both changes are archived, and the catalogue holds no price (D-10).
- **RISK-3** Closed by DEC-16: no real package is awaited.
- **RISK-4** The split is wrong for a later package. Likely: medium; impact: low. Accepted: rules
  are expected to grow.
- **RISK-5** Template fields do not fit a real package: placeholders cannot show it. Likely:
  medium; impact: low. Accepted: the owner's first runs after installing show it; a field change is
  then a direct PR.
- **RISK-8** `selling-method.md` cites price ranges the catalogue no longer holds. Certain; impact:
  medium. Mitigation: 3.7.
- **RISK-9** Closed by DEC-16: the placeholder packages state price and terms (D-9).
- **RISK-10** Eleven workflow phases name this EPIC as `none_yet`; `make lint` fails if it is archived
  while one still does. Accepted (owner, 2026-12-22): they stay as OT-1 to OT-11 of `tasks.md`, and
  the change stays open after stage 4 until those are done.
- **RISK-11** `docs/practice/` and the pipelines keep today's stage names. Accepted; follow-up when a
  second package is sold (D-6).

## Open Questions

The assumed answers listed in `inputs/portfolio-review-2026-12-22.md`, and DEC-16's assumption
that the offer catalogue is the configured place.
