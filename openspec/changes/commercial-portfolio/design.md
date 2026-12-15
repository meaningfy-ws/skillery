<!-- PLAN (design half), derived 2026-12-05; the owner's answers to Q-1 to Q-6 folded in the same
     day (DEC-12 to DEC-14). Gate run 1 failed (8.5/10); its gaps fixed. OPEN: only the Luxembourg
     SME package (D-9). -->

> Derives from: the EPIC [`proposal.md`](proposal.md) (`commercial-portfolio`), DEC-1 to DEC-14.
> Readiness check, drift and the owner's question round: [`inputs/planning-2026-12-05.md`](inputs/planning-2026-12-05.md).

## Context

On `develop` `5d636db` (detail and drift: the inputs file):

- The coach's `engagement-lifecycle.md` mixes general rules with the current package (two depths,
  1–2 days, 4–6 weeks, the Decision Package); `engagement-model.md` coaches the Proof of Value by
  name. The coach (32,838 bytes) is `over_budget`; `skill-budget.yaml:7` gives "the commercial
  engagement model cited by about 20 docs, 6 sales skills and 4 specs" as the reason, and
  `lean-skills` D-24 names this EPIC as its next cut.
- `proposal-writing` (body, both templates) frames only the Proof of Value, priced by `estimation`;
  `decision-package` R6 lives only inside it.
- 35 files cite `engagement-lifecycle.md`; `pipelines.yaml` restates "4–6 week" three times.
- The sales agent's offer catalogue (`sales-operations`) holds approved price ranges (DEC-13).
- R2 (parked) adds pointer lines and a `sales-method-ownership` requirement; no order (DEC-12).
- Claude Code only (P-0008): one CLI, whatever connector the session has.

## Goals / Non-Goals

**Goals:** the coach holds only the general rules; the template and the reading protocol exist
once (DEC-7); `proposal-writing` and `decision-package` work from the package in hand (DEC-1,
DEC-5); today's package leaves skillery as a document without changing today's position (DEC-2);
two packages run through the skills and the template holds both.

**Non-Goals:** everything in the EPIC's No-gos; the sales skills' Voss and Hormozi text and the
orchestrator (R2's); the design of an offer (UC-W12); linking an offering to Odoo (Q-5).

## Decisions

<a id="d-1"></a>
### D-1 Where the three pieces live

- **General rules:** `semantic-consulting-coach/references/engagement-lifecycle.md`, same file name,
  so the 35 citers keep their path; its heading and opening say "general commercial rules".
- **Reading protocol:** a new reference `semantic-consulting-coach/references/commercial-offerings.md`
  (target ≤ 3 KB): the steps of the algorithm below, the error rows a reader meets, the source-citing
  rule. `proposal-writing` and `decision-package` name `semantic-consulting-coach` and say when to
  load it; no link (`cross_skill_paths`, D-11). `meaningfy-sales` requires `meaningfy-consulting`.
- **Template:** `semantic-consulting-coach/assets/offering-template.md`, the EPIC's twelve fields,
  one line each, placeholders only. An asset, so the owner copies it into wherever offerings live.

Rejected: the template in `sales-operations` (D-10: the index lists, the coach holds the shape); a
new skill (No-go "no skill per package"); the protocol in each skill (three copies of one fact).

<a id="d-2"></a>
### D-2 The split of today's text (owner confirmed, Q-4)

Each passage goes to one side; the row-by-row table is
[`inputs/split-2026-12-05.md`](inputs/split-2026-12-05.md). **General:** presale is the only free
stage; execution is a separate engagement; direct-to-build without a gate; the safeguard of a
fixed-frame stage (three options, never a silent overrun); the Semantic Layer and its six blocks;
repeat clients; the coaching states, signals and posture; Known gaps. **Package:** the two depths and
their names (discovery workshop, Proof of Value, Scaling); 1–2 days, 4–6 weeks, fixed price and
duration, not man-day priced; the Decision Package as the Proof of Value's deliverable; the
keystone section of `engagement-model.md`, rewritten as "the paid decision stage of the package in
hand".

<a id="d-3"></a>
### D-3 Price: the document sets it (DEC-10, DEC-14)

The price and its basis come only from the package; its own basis wins, and R2's effort frame
applies only to `estimation`'s numbers. Missing → name the field and ask; never estimate a price.
`estimation` runs where the basis needs effort or the owner asks for an effort check; its number
never replaces the document's price. A bespoke offer: effort from `estimation`, price from the
owner, output marked "no package".

<a id="d-4"></a>
### D-4 `proposal-writing` after the change

Description and body say "the offer of the package in hand" where they say "the Proof of Value".
Workflow: confirm the paid boundary → read the package (protocol) → frame its offer → write the
proposal + SoW. The scope-boundary discipline and "SoW out list = estimate exclusions" stay.
Templates: Proof of Value headings become slots filled from the package's fields; the stop/extend
section cites the general safeguard rule and is dropped when the package is not fixed-frame. The
Quick Start uses placeholders, never real figures.

<a id="d-5"></a>
### D-5 `decision-package` after the change

It produces the deliverable when the package in hand names one (DEC-6). R6 becomes "only inside a
paid stage whose package names a decision deliverable; presale never". The five parts, the
discovery flow and the golden-thread root stay. The description loses "of a … Proof of Value" as the
only home and keeps its trigger words.

<a id="d-6"></a>
### D-6 Specs

- New `commercial-portfolio`: the two shaped requirements plus source citing, the catalogue index
  (D-10) and no package facts in skillery.
- `engagement-model` (written 2026-12-05): req 2 RENAMED and MODIFIED to "A fixed-frame stage has a
  safeguards mechanism", duration removed; req 5 MODIFIED: general rules in the lifecycle
  reference, package facts in package documents; req 1, 3, 4 unchanged; Purpose line at archive.
- `sales-method-ownership` (written 2026-12-05): "The offer ladder has one owner and one set of
  names" RENAMED and MODIFIED to "The general commercial rules have one owner"; ladder names come
  from a package. R2's ADDED requirements stay R2's; whichever change archives second rebases
  (DEC-12, RISK-2).

<a id="d-7"></a>
### D-7 Today's package becomes document 1

At stage 1 the moved passages are written into the template's fields as `offering-current.md` in
the session's scratchpad, never in the repository; fields skillery has no source for (price,
currency, terms, proof) read "MISSING: owner to fill". The owner places it where offerings live
(DEC-9) and says so. Only then does stage 2 delete the passages from skillery (checkpoint C-1).
`pipelines.yaml` keeps its stages and only loses the restated duration, replaced by a pointer.

<a id="d-8"></a>
### D-8 Checks that move

- `tests/ownership.yaml` is advisory and reads only `SKILL.md` (`ownership_claim_report`), while
  the moved facts sit in `references/`: it cannot carry INV-1 or INV-2. Its tag `offer-ladder` is
  **retired** in stage 2 (repointing would flag `decision-package`); the test below carries it.
- New blocking test `tests/test_no_package_facts.py` (test-first in 1.4; `xfail` until 3.1 ends):
  walks every file under `skills/`; fails on a number of days or weeks within five words of a
  **stage or frame word** (workshop, Proof of Value, Discovery, Scaling, stage, tier, frame, pilot)
  or a currency amount (€, EUR, $) within five words of a **package word** (package, offer,
  offering, stage, workshop, Proof of Value); and on the field line "Price and pricing basis"
  outside `offering-template.md`. One list in the test; 1.4's regression cases pin it. Stage names
  alone are allowed. Lane: pytest in `make validate`, CI.
  *Amended 2026-12-14 (task 1.4):* `stage` and `tier` are package words for amounts only; for
  durations they matched a CRM stage's cadence and an alert tier, so the duration rule does not use
  them. Detail: the drift note in `tasks.md`.
- `tests/trigger_probes.yaml`: the Proof of Value probes stay; one positive and one near-miss per
  changed description; line 9 retargeted (`inputs/attack-2026-12-05.md` #9). Lane: probe
  structure in `make validate`; routing in the local eval.
- `skill-budget.yaml`: the coach's reason rewritten, or removed under 24 KB; never a new entry.

<a id="d-9"></a>
### D-9 The second package is an input, never content (date OPEN)

Stage 4 reads the Luxembourg SME package as the owner supplies it. Nothing of it is written
anywhere beyond field names present or missing and the verdict. Until it arrives, stage 4 waits;
its placeholder is `<LUX-SME PACKAGE: OPEN, owner supplies>`. The "no decision deliverable" case
of 4.2 uses a placeholder package built from the template, kept in the scratchpad.

<a id="d-10"></a>
### D-10 The offer catalogue becomes the portfolio index (DEC-13)

`offer-catalogue.example.md` keeps Offerings (offer, package, where its document lives, status),
Commercial structures and Materials; "Approved price ranges" goes. `configuration.md` and
`docs/environment/sales-agent.md` follow: a price comes from the package document; none → *ask
first*, as today. The `sales-agent` feature file changes only if a scenario names a range.

<a id="d-11"></a>
### D-11 Attack by subagent, 2026-12-05

Ten findings, each folded as a task, an error row or a RISK; the table is
[`inputs/attack-2026-12-05.md`](inputs/attack-2026-12-05.md). `build-lifecycle` spec line 34 is a
follow-up issue, not this EPIC.

## Algorithm / approach

The reading protocol (`commercial-offerings.md`), run each time a skill needs a commercial fact:

1. **Context.** Take from the user whom the work addresses and what is sold (DEC-5). Missing →
   ask once; never choose the package.
2. **Location.** Use the place the user or session names; unknown → ask where offerings live, or
   for the document itself (spec).
3. **Read.** Through the connector the session has (Drive, Confluence, a file path in an offerings
   repository) or the pasted text. No connector and no paste → say so and stop.
4. **Match.** The named package only. Two candidates → list them and ask.
5. **Check.** Each of the template's fields present? Name every missing one; ask for those the work
   needs (a proposal needs price, included, terms). Status not "active" → say so and ask.
6. **Apply.** General rules first, then the package's facts. A package fact that contradicts a
   general rule (a free deliverable, a discount) → stop and ask the owner; neither wins silently.
7. **Cite.** Every commercial fact in the output names its source: the package document (name,
   review date) or "general rule".

Idempotent: read-only, nothing stored (No-go); a rerun differs only if the document changed, which
step 7 shows.

**Examples (shape only).**

1. Terms missing: "Proposal for <client>, selling <package>; offerings in <folder>" → "Terms:
   missing from <package>, reviewed <date>"; stages and price cited from the document.
2. Price missing: the same request, no "Price and pricing basis" → "Price: missing from
   <package>; I need it before the proposal". No call to `estimation` for a price; no draft.
3. Contradiction: <package> offers <stage> free of charge → "<package> offers <stage> free;
   the general rule makes presale the only free stage. Which holds?" Nothing is written.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Fill a missing price | Name the field, ask | DEC-10 |
| A "typical package" example | Placeholders | No-go |
| The protocol in each skill | One reference | single source |
| Delete before document 1 is placed | C-1 first | DEC-2 |
| Rename `engagement-lifecycle.md` | Keep the path | 35 citers |
| Change pipeline stages | Pointer only | No-go |
| Pick the package by sector | Ask | DEC-5 |

## Invariants

Confirmed by the owner (Q-6, 2026-12-05).

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | No file under `skills/` states a package's duration, price or term | holds: "the package's duration"; breaks: "4–6 weeks, calendar-boxed" in a skill | create, update, replace: any skill edit; delete, bulk or import, internal: none | `tests/test_no_package_facts.py`, one property over every file under `skills/` (D-8) |
| INV-2 | The template's field list exists in one file | holds: protocol says "the template's fields"; breaks: a skill lists the twelve fields | create, update: skill edits; others none | the same test, the field-line pattern outside `offering-template.md` |
| INV-3 | Every commercial fact in a produced proposal names its source | holds: "price (source: <package>, reviewed <date>)"; breaks: an uncited price | internal: each skill run; others none | `@manual` scenario in stage 4's acceptance |

## Error matrix

| Failure | Detected by | Response | Fallback |
|---|---|---|---|
| Location unknown | step 2 | ask where, or for the document | no answer: stop |
| No connector | tool absent | ask for a paste | none: stop |
| No package named | step 1 | ask; never choose | no answer: stop |
| Two documents match | step 4 | list; ask | no answer: stop |
| Field missing | step 5 | name it; ask; no estimate | no answer: no draft |
| Package retired or draft | status | say so; ask | no yes: stop |
| Package contradicts a general rule | step 6 | stop; ask the owner | no answer: nothing written |
| Old catalogue holds ranges | sales agent | document wins | card to the owner |
| External skill suggests a discount | conversation | document price stands | owner decides |
| Bespoke offer, no package | step 3 | owner prices; "no package" | no price: draft held |
| Passage moved before C-1 | C-1 unsigned | stage 2 waits | revert the passage |
| Citer missed | the test, link check, 3.1's list | fix in the same PR | follow-up issue |
| An example trips the test | test fails | placeholders | never an allow-list entry |
| R2 lands first in a moved passage | rebase conflict | keep R2's line (DEC-12) | the coordinator decides |
| Coach still over 24 KB | `prose_budget` | rewrite the reason | the owner decides |
| No bytes left (`sales-operations`) | `prose_budget` | offset in the same PR | the owner decides |
| Unattended sales-agent run needs a fact | no one to ask | decision card | the deal waits |

## Risks / Trade-offs

- **RISK-1** Knowledge loss: the skills lose today's package if document 1 is not placed or not
  reachable. Likely: medium; impact: high. Mitigation: C-1, document 1 drafted from the exact moved
  text, the ask-or-paste path.
- **RISK-2** Collision with R2 on the coach, `proposal-writing` and `sales-method-ownership`.
  Likely: high; impact: medium. Mitigation: the file split of DEC-12; no R2 pointer line here.
- **RISK-3** The Luxembourg package never arrives. Likely: medium; impact: the EPIC cannot close.
  Mitigation: stages 1–3 deliver value alone; stage 4 parks with a hand-over note.
- **RISK-4** The split is wrong for a later package. Likely: medium; impact: low. Accepted: rules
  are expected to grow.
- **RISK-5** Template fields do not fit the second package. Likely: medium; impact: low. Mitigation:
  stage 4 revises fields from evidence, owner approves.
- **RISK-6** The offer catalogue and the documents drift apart (two price sources). Likely: low
  after D-10; impact: medium. Mitigation: D-10 removes the ranges.
- **RISK-7** `generic-task-test-profiles` edits the same checklist and workflow and its attack
  assumes a fixed frame. Likely: high. Agreed order: it lands first; this EPIC rebases D-4 and the
  checklist, and "fixed frame" applies only where the package states one.
- **RISK-8** R2's `selling-method.md` (lines 44, 65) cites the price ranges. Likely: high; impact:
  low. Coordination item for R2 (DEC-12); not edited here.

## Open Questions

Only the Luxembourg SME package's date (D-9, task 0.2). Q-1 to Q-6 answered:
[`inputs/planning-2026-12-05.md`](inputs/planning-2026-12-05.md).

## Delivery decisions

### Stage 1

Results: `accepted=0` (no Critical finding, so no fix pass and no gate re-run); checker verdict pass;
14 findings under the floor (6 from L1+L2, 8 from L3+L4+L5), listed below.

**Under the floor** (not fixed in stage 1; each is cheap to take up at the named task):

- N-1 `tests/test_no_package_facts.py:107`: `TEXT_SUFFIXES` covers `.md`, `.yaml`, `.yml`, while INV-1 says "every file". Recorded in `deviations.md`; carry the wording into the spec at 3.1 and 3.3.
- N-2 `:148`: the hard-coded `len(fields) == 12` fails confusingly when a field is added.
- N-3 `:44-50`: INV-1 patterns miss "a fortnight workshop", "half-day", "quarter", CHF and SEK, and indented tables; no hit in the tree today. Add regression cases at 3.1.
- N-4 `tasks.md:57`: C-1 records two location classes ("a resource or a project"); the 3.4 pointer needs one, or a configuration that names it.
- N-5 `commercial-offerings.md:5-6` names `engagement-lifecycle.md`, which still states package facts (lines 32, 33, 43) until 2.1 and 3.1; `SKILL.md` points to the new file at 2.1. Transient; the strict xfail guards the hand-off.
- N-6 The feature scenario "A package offers a free deliverable" cites `engagement-lifecycle.md`, looser than example 3 above. Acceptable for a `@manual` scenario.
- W-1 `:28-29` and the amendment at line 126 say `stage` and `tier` stay package words for amounts, but `PACKAGE_WORDS` (line 31) holds `stage` only. Add `tier` or correct the comment.
- W-2 `:59-65` builds `"line N: ..."` strings and parses the number back out. Sort `(line, message)` tuples.
- W-3 `:78-86` hold the literal `"Field"` and the count 12. Name `HEADER_CELL` or assert `>= 3`.
- S-1 `:77` and `:93` duplicate the row-cell regex. Use one `ROW` and one helper.
- S-2 `:13-14` and `:140` re-declare `REPO`, `SKILLS` and an `rglob` walk, as at least five sibling tests do. Lift a `skill_text_files` fixture into `conftest.py` when the next text-guard test arrives.
- S-3 `:46-48` `_near` matches by prefix ("frame" matches "framework"). State it or use `\b...s?\b`.
- S-4 `:42-44` `_window` ignores line and paragraph boundaries; the effect shows at the first xfail run at 3.1.
- S-5 The three examples live in the reference, the feature file and this file; this file is a third copy that can drift after the archive.

**Impact check.** `detect_changes` with scope `all`: one changed section (`Verification` in `tasks.md`), no affected symbol, risk low. With `base_ref: develop` it reports critical (222 symbols, 172 files); that is develop drift, not this stage. The branch's merge base is `44d84334`, develop's tip is `3d708afd`, and the count includes generated bundle copies and `agents/code-reviewer.md` from develop. The stage's own diff is nine files and touches no indexed code symbol. Undo: none needed.

**D-12 Document 1 location (C-1).** The owner confirmed on 2026-12-14 that document 1 is placed in the vault files; the placement date was not stated. Skillery holds only a pointer configuration (D-4, task 3.4). Undo: reopen task 1.6.
