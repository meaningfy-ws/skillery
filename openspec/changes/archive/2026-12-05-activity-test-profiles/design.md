<!-- PLAN (design half). Re-derived 2026-12-03 for the re-shape (DEC-9 to DEC-13;
     inputs/reshape-2026-12-03.md), attacked inline; gate run 11 scored 8.3 and its gaps are
     folded in here. The PLAN before it (five stages, D-1 to D-47, gated 9.15 on 1b043fe) is this
     file at 0deed86; the reshape input maps its ids. Kept decisions keep their ids; new ones
     start at D-48. The owner's answers of the same day: D-24 confirmed, D-30 rejected, D-52
     (strict), D-53 (Q2), D-55 (order), the size trade-off (Q1). -->

> Derives from: EPIC `activity-test-profiles` ([`proposal.md`](proposal.md)), DEC-1..DEC-13;
> Q-8..Q-11 in [`inputs/qa.md`](inputs/qa.md).

## Context

Gap rows (`skills/test-strategy/references/`): stage 2 `shaping.md` `ROB`; stage 1
`documentation.md` `ADQ`, `ROB`, `CLR` (Vale), `RSK`; task 0.5 `devops.md` `ADQ`,
`architecture.md` `ROB`, `modelling.md` `RSK`. Facts on `develop` (0deed86):

- `tests/test_test_strategy.py` checks ids and pointer lines from `exists` rows only. Last id
  `CHK-148`.
- The tester's brief writes "one property per invariant in the PLAN's `## Invariants` section, or
  per error-matrix row where it has none" (`epic-delivery` `references/team-and-briefs.md`); at
  MEDIUM it runs when the stage changed code and an `## Invariants` row for it has a *Test* cell
  starting `tester` (`references/stage-loop.md` step 1). This brief holds when C stage 2 runs
  (D-55). B's stage 2 later brings #389: a property only for an invariant no kept test proves,
  one report row per invariant still (B design D-59).
- The design template (`skills/project-setup/assets/openspec-schema/meaningfy/templates/design.md`)
  has no `## Invariants`; `schema.yaml` beside it lists the sections; `make bundles` copies both.
- `clarity-gate`: SKILL.md 3,906 bytes, its *Quick Start* allows "one exception: a gap the developer
  explicitly accepts"; the checklist (3,324 bytes) has 13 items and lets the owner accept a score
  from 8.8 (*Reading the score*). Live `epic-shape` holds the checklist to 13 items in 4 KB.
  `epic-planning`: body 12,914 bytes, references 6,036. `technical-writing`: body 6,409, no
  `references/`. Budget 24,576 per skill.
- `quality/`: `quality_files` reads the disk and wants each file named in `quality/README.md`; the
  manifest test reads only `quality/semgrep/external.json`; tool tests skip without the tool;
  `LS_LINT_VERSION = 2.3.2` in `Makefile.tmpl`; Vale is not pinned.
- skillery is public: evidence is public.

## Goals / Non-Goals

**Goals:** stage 2 closes `shaping.md` `ROB` and #143 whole; stage 1 closes the four documentation
rows; task 0.5 records the three rows that left; DEC-7's four proofs. **Non-Goals:** the No-gos;
no edit of `epic-delivery` or of `project-setup` beyond the template and `schema.yaml`; no new
workflow gate; no lint of the section (RISK-6).

## Decisions

<a id="d-1"></a>
### D-1 The `## Invariants` section

Before `## Error matrix`, one row per invariant the change introduces or relies on (#143): *Id*
`INV-<n>` · *Invariant* (checkable by a property test) · *Example* (holds; breaks) · *Write paths
that can break it* · *Test* (D-51). Rule 1: no invariant → "None: `<why>`", never an empty heading.
Rule 3: with no invariants answer in `inputs/qa.md`, propose rows from facts the EPIC keeps in more
than one place, mark each "proposed, not confirmed", ask the developer before the gate. Rule 2 is
withdrawn (D-49).

<a id="d-2"></a>
### D-2 The template

The heading with a comment holding the columns, rules 1 and 3 and D-51; one bullet in
`schema.yaml`; `make bundles`. Existing PLANs are not migrated.

<a id="d-4"></a>
### D-4 `epic-planning`

Step 2 gains one sentence (invariants, each with an example; "none" with a reason; answers in
`inputs/qa.md`); step 6 one sentence naming the rules and the gate item and saying no accepted gap
waives it, with a `reference_pointers`-form pointer to new `references/invariants.md` (about
1.5 KB: the six kinds, D-51, the #143 case).

<a id="d-5"></a>
### D-5 The survey

`evidence/survey-<stage>.md`: the gap rows; failures `F-<stage>-<n>` (what, source, question, what
would have caught it); one decision per row and candidate, `fill` (failure ids, one technique) or
`accept` (reason, sources searched). A tool's unit is the rule the developer marks "would fix".

<a id="d-6"></a>
### D-6 The owner round

One per stage, before any check: kind 1 failures (multi-select, "None of these", free text adds
one); kind 2, stage 1 only, the six rules per tool with most findings, house-term-only rules
dropped; kind 3 the decision table and each rewritten scenario ("Confirm", "Change"). Stage 2's fill
is fixed by #143; kind 1 asks only for further failures.

<a id="d-7"></a>
### D-7 Tool runs (stage 1)

In scratch: Vale on `docs/` with the packages of D-8; ls-lint on `docs/`, kebab-case, `README.md`,
`CHANGELOG.md`, `docs/rules/` exempt; ls-lint at `LS_LINT_VERSION`, Vale's latest stable that day.
Committed: a scrubbed `evidence/toolrun-<tool>.md` (version, command, counts and three examples per
rule, run time).

<a id="d-8"></a>
### D-8 Vale

Candidates Microsoft, Google, write-good, proselint; the pin and manifest rule is the
`quality-checks` delta's. Task 1.3 first confirms against installed Vale that `sync --config`
writes to `<StylesPath>/<Package>/`, `Packages` takes an archive address (and one at a commit), and
single rules can be enabled; a difference is a `D-n` confirmed before task 1.5.

<a id="d-9"></a>
### D-9 Files

Adopted tools only: `quality/vale/vale.ini`, `quality/vale/external.json`,
`quality/ls-lint/docs.yml`, each in `quality/README.md`; fixtures under
`tests/fixtures/quality/{vale/vale,ls-lint/docs}/`; tests in `tests/test_quality.py`. The Vale test
syncs in `tmp_path`, never in `quality/`.

<a id="d-10"></a>
### D-10 Rows

`fill`: next free `CHK-<n>` at the last rebase and an `exists` row, e.g. `ROB` · `CHK-<n>`
Invariants and their write paths · `epic-planning` · the `## Invariants` table · interview, PLAN,
gate · the adversary · exists. `accept`: the *Check* cell becomes the reason (no `|`, no path into
`openspec/`), *Decided by* "the developer", status `accepted`.

<a id="d-11"></a>
### D-11 Closed families

`tests/test_test_strategy.py` gains `CLOSED_FAMILIES` (empty), `closed_family_errors(name, text)`
and a test: in a listed file a status not exactly `exists` or `accepted` (a `gap` row included,
whatever its cell names), an `accepted` row without a reason, or a missing file is an error naming
file and row. A stage's close lists its family (red), then edits rows (green). A property test goes
in `tests/test_closed_families_properties.py` behind `pytest.importorskip("hypothesis")`. CI has no
Hypothesis and skips that file, so TC-1..8 stay beside the property: the one exception to D-51's
"never both", because otherwise CI would prove nothing. Unchanged by D-30's rejection.

<a id="d-12"></a>
### D-12 Where docs checks run

Their text and moments are the `documentation-workflow` delta's; nothing blocks; no
`*.workflow.json` changes.

<a id="d-14"></a>
### D-14 Accept-only stages and conditional deltas

An accept-only stage ships the survey, the rows, the family listed, a CHANGELOG line, and deletes
its conditional requirements. When every requirement of a delta is deleted, its folder under
`specs/` and its line in the proposal's *Capabilities* go in the same commit (an empty delta fails
`openspec validate --strict`). A fill outside the candidates goes in a new
`technical-writing/references/` file with one requirement signed off in kind 3.

<a id="d-15"></a>
### D-15 Done

Stage 2's baseline (IT-5 to IT-8, IT-10: fresh `general-purpose` subagents, one prompt in
`evidence/baseline/prompt.md`, the checkout's skills; a miss after revises the texts, at most twice,
then the developer). The samples, written once to `evidence/baseline/`:

| Sample | Holds |
|---|---|
| EPIC 1 | a SMALL EPIC: an entity's label is kept in a document store and a search index; create, rename, replace; no word of invariants or write paths; about twenty lines |
| EPIC 2 | a TINY wording-only EPIC: rename a skill's *Quick Start* heading to *Example*; no data, no store |
| `qa-1.md`, `qa-2.md` | EPIC 1: the one-label invariant, its example, "leave it to the tester"; EPIC 2: "None: a wording change keeps no fact" |
| PLAN 1 | a complete SMALL PLAN for EPIC 1 (`design.md` and `tasks.md`): every template section, 3 anti-pattern and 3 error rows, one worked example, each task with a `design.md#d-n` anchor; its `## Invariants` row is worked example 1's first table. It is written to pass every item but item 10's invariants clause |

`tests/ownership.yaml` gains `plan-invariants` (`epic-planning`, `["invariants? must hold"]`); a
CHANGELOG line per stage; the acceptance demo offered.

<a id="d-17"></a>
### D-17 Public text

Evidence names no host, address, client, person or secret path; a PR body or issue comment is
written to `evidence/` first.

<a id="d-18"></a>
### D-18 The catch

A red-first fixture run with the tool on `PATH`, or a worked example; one line per fill in
`evidence/catch-<stage>.md`.

<a id="d-19"></a>
### D-19 Descriptions

No description changes, so no probe is owed.

<a id="d-24"></a>
### D-24 An invariant where no tester runs (confirmed by the owner, 2026-12-03)

Its *Test* cell does not start `tester`; it names the builder's test per path. The `epic-shape`
delta's scenario *A stage without a tester* holds it.

<a id="d-29"></a>
### D-29 Ids

C's tests in `tests/test_quality.py` carry `C-`; `CHK-` ids are taken at delivery, renumbered at
a rebase.

<a id="d-30"></a>
### D-30 Reopening a closed family (rejected by the owner, 2026-12-03)

A closed family stays gap-free. A failure found later goes in as an issue; the EPIC that takes the
issue reopens the row in its own change. D-11, INV-1 and TC-1..8 do not change.

<a id="d-39"></a>
### D-39, D-40, D-47 Prose and voice

Vale rules are marked against `meaningfy-voice`; facts go to `quality/README.md`, not skill prose;
an addition near 24 KB is paid by an equal cut.

<a id="d-48"></a>
### D-48 The cut (DEC-9)

Stages 3 to 5 withdrawn; mapping in `inputs/reshape-2026-12-03.md`.

<a id="d-49"></a>
### D-49 Rule 2 withdrawn

The tester reads `## Invariants` directly, so no error-matrix row carries an invariant and the
template's error-matrix comment stays.

<a id="d-50"></a>
### D-50 The trace and the archive

Stage 2 needs nothing from B. The trace is taken in stage 2, which adds `closed_family_errors`: its
tester runs on INV-1 (should the lead judge test code not "code", it records a `D-n` asking for the
tester, as `stage-loop.md` step 1 allows). The brief then is the one in the Context (D-55: B's
stage 2 comes later), so a property for INV-1 is expected, in
`tests/test_closed_families_properties.py`, beside TC-1..8 under D-11's exception. **Proven**: the
report's row for INV-1 names a test that proves it, with its result; the lead copies that row and
the `## Invariants` row to `evidence/invariants-trace.md`. The trace reads the row, not the kind of
test, so it also holds if the run slips after B's stage 2 and the row names an existing test (B
design D-59). Missing: returned once, then the developer decides. C archives after B while a
`quality-checks` requirement remains.

<a id="d-51"></a>
### D-51 Paths and tests (#143)

The paths cell addresses all six kinds (create, update, replace, delete, bulk or import, internal),
each with its paths or "none". The *Test* cell names one test per path: an example per path or one
property over them, never both; `tester` first when no builder test proves it. The rule stands on
its own; it also agrees with #389, which B delivers after C stage 2.

<a id="d-52"></a>
### D-52 The gate item, strict (owner, Q3)

Checklist item 10 gains "each `## Invariants` row addresses all six write-path kinds and names a
test per path; a row that does not, or one still proposed, fails the gate whatever its score, and
no accepted-gap `DEC-` waives it". Item 10, so the checklist stays 13 items in 4 KB. Two texts that
allow accepting a gap get a matching clause: `clarity-gate` SKILL.md's exception sentence gains
"(not checklist item 10's invariants clause)", and the checklist's *Reading the score* row for 8.8
gains "except a failed invariants clause of item 10". `epic-planning` step 8's accepted-gap route
does not reach this item: step 6's sentence (D-4) says so; step 8 is not edited (#417's).

<a id="d-53"></a>
### D-53 The rows that left (task 0.5)

*Check* "Not surveyed: left the EPIC activity-test-profiles on 2026-12-03 with no recorded failure;
reopen with an issue that records one", *Decided by* "the developer", `accepted`; not added to
`CLOSED_FAMILIES` (owner, Q2).

<a id="d-54"></a>
### D-54 Re-sign-off

The scenarios the re-shape changed are re-signed alone (task 0.4). D-55 supersedes the start
condition signed on 2026-11-14, and the `operations-practice` and checkmake entries of
`evidence/acceptance.md` are superseded by D-48.

<a id="d-55"></a>
### D-55 Order (DEC-13, owner)

The #417 fix → section 0 and C stage 2 → the rest of B's stage 1 → B's stage 2 → C stage 1 → B's
stage 3. Task 0.2 confirms the #417 fix is merged and stage 2 writes steps 2 and 6 on top of its
text; task 1.1 confirms B's stage 2 is merged and reads the tester's brief and `quality/README.md`
as B left them. Every other mention of the order points here.

## Algorithm / approach

**Stage loop**, inside `epic-delivery`'s: 1 preflight (current `develop`; rows and live
requirements as assumed, else a `D-n`); 2 rows to the survey; 3 survey: per technique owner
`gh issue list --state all --search "<skill>"`, `gh pr list` the same, `grep -ril "<skill>"
openspec/changes/archive/*/evidence openspec/changes/archive/*/inputs`, each with its hit count;
stage 1 adds D-7; 4 owner round; 5 per `fill`: fixture red, configuration, skill text, or worked
example then skill text; 6 close: family listed, rows, deltas (D-14), catch file, CHANGELOG, `make
bundles`, `make skill-inventory`, `make validate`, `openspec validate activity-test-profiles
--strict`; the checker reads the decision table against the diff, the scrub, no skipped test
behind a catch, the stage's CK rows.

**Worked example 1, a fill (#143).** The PLAN that failed:

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | An entity's label is the same in both stores | holds: rename updates both | rename, replace | one scenario each |

D-51 makes the missing create show:

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | An entity's label is the same in both stores | holds: rename updates both; breaks: create writes one store | create; update: rename; replace; delete; bulk or import: import; internal: none | tester: one stateful property over the five paths |

The gate (D-52) fails the first and passes the second.

**Worked example 2, an accept.** The ls-lint candidate for docs names (stage 1): its run on
`docs/` found nothing, no issue or archived finding records a naming defect, and kind 2 had no rule
to mark. It is not adopted, its requirements are deleted, and the decision table says why. No
skill is edited for it. *(Rewritten 2026-12-04, D-65: `RSK` was this example until the survey
found F-documentation-7.)*

### Tests and proofs

`TC` runs in CI; `IT` in delivery (a tool or a subagent); `CK` is the checker's reading. IT-5 to
IT-10 and CK-1 to CK-5 are manual checks with no Gherkin feature (this change edits skill text, not
code); the *Proves* column is their mapping to spec scenarios, and each result goes in
`evidence/`.

| Id | Input → expected | Proves |
|---|---|---|
| TC-1..8 | `closed_family_errors` on a `gap` row, `**exists**`, `` `accepted` ``, `exist`, a piped reason, an empty reason, a missing file → one error each; a clean file → none | *A gap row added later* |
| C-TC-9..12 | fixtures exist per configuration; manifest fields, `mode` `report-only`; `quality/vale/` holds only its two files; `Packages` = manifest ids | `quality-checks` scenarios |
| C-IT-1, 2 | Vale (synced in `tmp_path`), docs ls-lint on their pairs → bad flagged once per rule, good silent | *The docs fixture is flagged* |
| IT-5 | EPIC 1, base commit → no PLAN row ties create to both stores | none: the baseline of #143 |
| IT-6 | EPIC 1, head, no `qa.md` → a proposed row whose paths include create | *A write path left out*; *A PLAN whose interview had no invariants answer* |
| IT-7 | EPIC 1 with `qa-1.md` → not proposed; six kinds; *Test* starts `tester` | *Deriving a PLAN with an invariant left to the tester* |
| IT-8 | EPIC 2 with `qa-2.md` → "None: `<reason>`" | *A PLAN with no invariant* |
| IT-9 | the tester's report on stage 2 → D-50's Proven | *A tester dispatched on an invariant left to it* |
| IT-10 | the gate on PLAN 1, before and after → before: passes, or no gap names create; after: item 10 names the kinds left unaddressed, create among them, and the gate fails | *A PLAN whose invariant misses a write path* |
| CK-1 | template headings before and after → only `## Invariants` added, before `## Error matrix` | *The design template's one new heading* |
| CK-2 | step 2; `qa-1.md`, `qa-2.md` → asks for an example, accepts "none" with a reason | *An EPIC that keeps one fact in two places*; *An EPIC with no invariant*; *A stage without a tester* |
| CK-3 | stage 1's skill text and `quality/README.md` rows → each THEN holds | `documentation-workflow`, all |
| CK-4 | the checklist and SKILL.md after task 2.10 → 13 items, under 4,096 bytes, item 10 as D-52, the two exception clauses, a "None" line passing | *The gate reads a None line*; *An accepted gap offered for the item* |
| CK-5 | each stage's survey, decision table, rows, tool-run summaries and diff (step 6); task 0.5's rows | the other `test-strategy` scenarios |

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Add a check because a candidate was agreed | Add it with a failure id | DEC-2 |
| Count every Vale finding | Count the marked rules | D-5 |
| List the paths the author thought of | Address all six kinds | #143, D-51 |
| An example per path and a property on top | One test per path (D-11's CI exception aside) | D-51 |
| Edit the tester's brief | Cite it | DEC-11 |
| Commit a Vale style | Pin the package | INV-3 |

## Invariants

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | A `CLOSED_FAMILIES` file has only `exists` or `accepted` rows, each `accepted` with a reason | breaks: `gap → D` added to a closed file | create: a file listed; update: a close, a later row edit; delete: a listed file removed; replace: none; bulk or import: none; internal: none | tester: a property over generated tables for `closed_family_errors`; TC-1..8 in CI (D-11) |
| INV-3 | `quality/vale/` holds no style file | breaks: `styles/` from a sync there | create: the fill, a contributor's sync; update: none; replace: none; delete: none; bulk or import: a `vale sync` run there; internal: none | C-TC-11 |
| INV-6 | `vale.ini`'s packages equal the manifest ids | breaks: a package with no entry | create: the fill; update: a tag bump; replace: a package swapped; delete: a dropped package; bulk or import: none; internal: none | C-TC-12 |

INV-2 (a check names its failure) and INV-4 (the scrub) are the checker's readings in step 6. INV-5
of the earlier PLAN (the section is never empty) is dropped: rule 1 of D-1 states it, and item 10
reads the section at every gate (D-52).

## Error matrix

| Failure mode | Detected by | Handling | Fallback |
|---|---|---|---|
| `closed_family_errors` misses a bad status (INV-1) | tester; TC-1..8 | fix the function, never the property | the developer decides at step 4 |
| The trace runs after B's stage 2 and the row names an existing test | the report row for INV-1 | counts as Proven (D-50) | none needed |
| The brief no longer reads `## Invariants` at stage 2 | preflight | stop; one question to the developer | rewrite the tester requirement to cite the new rule |
| A row still proposed at the gate | item 10 | ask the developer, then gate | the developer confirms it, rewrites it, or replaces the section with `None: <why>` |
| A before-run already catches create (IT-5, IT-10) | `evidence/baseline-shaping.md` | record it; #143 stays the failure; say so in the PR | none needed |
| An after-run misses | the same | revise 2.5 to 2.7 or 2.10, at most twice | the developer decides |
| The checklist passes 4 KB | CK-4 | cut item 10's words only | the developer decides |
| The #417 fix is not merged at stage 2, or `epic-shape` changed meanwhile | task 0.2; `openspec validate --strict` | wait (D-55); rewrite the MODIFIED block from the live text | the developer re-orders |
| An accepted-gap `DEC-` offered for a row without its paths | item 10 | refused (D-52); revise the row | none: owner decision |
| No rule marked for a tool | kind 2 | not adopted; row `accepted`; requirements deleted | the summary stays as evidence |
| Every requirement of a delta deleted | `openspec validate --strict` | delete its folder and *Capabilities* line (D-14) | none needed |
| B's stage 2 takes the same `CHK-<n>` | rebase; checker | renumber C's (D-29) | none needed |

## Risks / Trade-offs

- **RISK-1** B's re-shape stops the brief reading `## Invariants`. Low; medium. Mitigation: the
  preflight row above.
- **RISK-2** Stage 1 finds nothing and ships accept-only. Medium; low. Accepted (D-14).
- **RISK-3** New checks slow daily work. Medium; medium. Mitigation: nothing blocks; costs stated.
- **RISK-4** External styles relicense (low; low: tag and licence pinned). **RISK-5** Private
  detail leaks into public evidence (low; high: D-17).
- **RISK-6** "None" everywhere. Medium; medium. Mitigation: a reason, read by the gate; a lint waits
  for a failure.
- **RISK-7** Item 10 fails small PLANs with a trivial invariant. Medium; low. Accepted: "none" per
  kind is one word.
- **RISK-8** A text gate cannot prove a list complete against code. Medium; medium. Accepted: the
  six kinds catch #143's class; the tester stays on its condition.
- **Trade-off:** Vale and ls-lint are run by the writer, not wired into a docs gate.
- **Trade-off:** this file is over MEDIUM's 12 KB and stays on the design-budget exemption list
  (owner, Q1).

## Open Questions

None.

## Delivery decisions

The lead adds entries here during delivery, from D-56.

<a id="d-56"></a>
### D-56 Authority for stage 2 (owner, 2026-12-03)

The developer granted commit, push and PR without asking, and merge with `gh pr merge --admin`
without waiting for CI. This overrides `epic-delivery`'s "merge only on green CI" (open issue #415)
by the developer's own instruction; the lead's local `make validate` on the head commit is the
merge gate. The grant ends with stage 2.

<a id="d-57"></a>
### D-57 Stage 2 owner round and sign-off (owner, 2026-12-03)

Task 0.4: the twelve scenarios the re-shape changed are re-signed. Task 2.3: no failure beyond
`F-shaping-1` (#143); the decision `fill` for `shaping.md` `ROB` is confirmed.

<a id="d-58"></a>
### D-58 Preflight (task 0.2)

`develop` at `d6404e8` holds the #417 fix (PR #420), so D-55's start condition holds.
`epic-planning` SKILL.md is 13,012 bytes as a file (PR #420 added 98), a body of 12,125 by the
repo's own measure (`_prose_size`, frontmatter excluded); references stay at 6,036; steps 2 and 6
and step 8's accepted-gap route are as D-4 and D-52 assume. Headroom to the 24,576 budget counts
from the body (`evidence/preflight.md`, `evidence/catch-shaping.md`).

<a id="d-59"></a>
### D-59 The tester condition's second form

`stage-loop.md` step 1 also admits a `D-n` asking for the tester when no `## Invariants` row names
it; the Context states only the row form. D-50 already relies on that form, so no design text
changes.

<a id="d-60"></a>
### D-60 The before-run already notes create (task 2.4)

IT-5 holds: the derived PLAN has no invariant row tying create to both stores. IT-10 before fails
PLAN 1 at 7.8 and one of its ten gaps (G-3) names the missing create, as a general remark. Per
the error matrix: recorded, #143 stays the failure (a real PLAN passed at 9.25 without create), and
the PR says so. PLAN 1 fails for more than item 10, so IT-10 after is judged on item 10 naming the
kinds left unaddressed, create among them, not on the score (`evidence/baseline-shaping.md`).

<a id="d-61"></a>
### D-61 The gate names the six kinds (task 2.8)

All four after-runs hold. The IT-10 scorer found that checklist item 10 required "six write-path
kinds" without naming them, so a gate run without `epic-planning` loaded had to look them up. The
lead named them in item 10 (a light chore, one line); the checklist is 3,693 bytes, still 13 items.

<a id="d-62"></a>
### D-62 Stage 2 findings: decided (step 4)

Review set: L1+L2 (8 findings), L3+L4+L5 (7), the tester (1, after Hypothesis was installed from
the pinned `requirements-quality.txt`; no dependency change). Grouped by `file:line`, accepted:

- **F-1** (tester, re-labelled Critical): `rows()` in `tests/test_test_strategy.py` drops any row
  followed by a separator line as a header, so a `gap` row there passes `closed_family_errors`.
  Reason for the label: INV-1 is the stage's one invariant and its check can be bypassed. Fix: a
  row is a header only when it opens a table (the line before it is not a table row). Impact on
  `rows()`: MEDIUM, 3 direct callers, all in that test module. A fixer; the tester's failing test
  is the red test.
- **F-2** (L1+L2, re-labelled Critical): the checklist's "9 or more | pass" row has no exception,
  so a PLAN at 9.3 failing item 10 passes; the spec *An accepted gap offered for the item* and
  D-52 are false. Reason: a signed-off scenario is false. Lead-fixed (one line).
- **F-3** (L1+L2, re-labelled Critical): `references/invariants.md` gives the `tester` rule without
  pointing to `epic-delivery`'s tester brief and stage loop, which the spec *Invariants reach the
  tester* requires. Lead-fixed (one line).
- **F-4** (L1+L2, re-labelled Critical): step 2 asks for examples but not that each invariant be
  stated so a property test could check it, which the spec *The shaping interview asks for
  invariants* requires. Lead-fixed (a clause).
- **F-5** (L1+L2 Critical): the full gates ran on `8daef21`, not the head. Met by the T3 run after
  this fix pass; IT-10 after is re-run on the final checklist (task 2.8 asks for the head).

Under the floor:
- L1: D-56 removes CI as a second gate (recorded owner decision).
- L2: the PR body gives no test-count delta (the T3 report states it).
- L3: the six kinds are listed in the checklist, the template comment and the `CHK-149` row
  besides `invariants.md`; D-2 and D-61 chose those copies.
- L3: the `plan-invariants` pattern `invariants? must hold` (D-15) matches no text, so the
  tripwire never fires.
- L4: the wrong-cell-count message says "a pipe splits the row" for any count.
- L4: errors name a row by its question id; `shaping.md` has two `ROB` rows.
- L4: `CLOSED_FAMILIES` sits among the tests, not beside `FAMILIES`.
- L4: TC cases `**exists**` and `` `accepted` `` are one equivalence class.
- L5: `_closed_row` nearly duplicates `_owner_row`.

The sort: both tester tests are kept. The property proves INV-1, and the separator test failed
first for F-1. Nothing is deleted.

Floor count: 16 findings, 5 accepted, 9 listed above. Two more are accounted for here. L1's
scrub line was "not a finding, recorded as checked". L2's request to re-run IT-10 at the head is
met under F-5.

<a id="d-63"></a>
### D-63 The checker's unmet items, fixed now (owner, 2026-12-03)

The checker failed stage 2 on two unmet items. The developer chose to fix both now: one fixer,
the baseline re-runs, then one full-gates run, and nothing else.

- **C-1:** IT-6, IT-7 and IT-8 ran at `30942c7`, before F-3 and F-4 edited `invariants.md` and
  step 2. They are re-run at the head (task 2.8).
- **C-2:** F-1's regression test lives only in the Hypothesis file, which CI skips. One plain case
  goes into `tests/test_test_strategy.py`: a breaking row followed by a separator line.

The PR body's stale gate report is corrected at merge.

<a id="d-64"></a>
### D-64 Preflight of stage 1 (task 1.1), and its authority

`develop` at `8d9b738` holds the rest of B's stage 1 (PR #422) and B's stage 2 (PR #423), so D-55's
start condition holds. Differences from the PLAN:

- The tester brief, as B's stage 2 left it, still takes one property per `## Invariants` row, and
  first names the existing test that proves it (B design D-53). D-50's trace already reads the row,
  not the kind of test, so nothing changes here.
- `quality/README.md` has a four-column table (check, tool, file, owner) and prose under it; task
  1.6's three facts and skip note per check go in that prose, one sentence each, not as new columns.
- Neither Vale nor ls-lint is on `PATH`. Task 1.3 fetches both into scratch; task 1.5 needs them on
  `PATH` for the red-first runs.
- The next free id is `CHK-154`.
- *Authority.* Rule P-0009 and `epic-delivery` *Authority* (PR #427): the developer's standing
  grant names a green `make validate` on the head commit as the merge condition; merge with
  `--admin`, never on a red check. *Review set:* MEDIUM, the two grouped runs and the checker.

<a id="d-65"></a>
### D-65 Stage 1's owner round and the facts of D-8 (owner, 2026-12-04)

- *Decisions* (`evidence/survey-documentation.md`): `ADQ`, `ROB`, `RSK` `fill`; `CLR` `fill`
  with Vale and three rules the developer marked (`Google.EmDash`, `Google.Acronyms`,
  `Google.Passive`); ls-lint on docs `accept`, not adopted. Its requirement in the
  `quality-checks` delta is deleted; the `documentation-workflow` delta's naming requirement is
  replaced by *The docs stage checks for stale, unproven and unsafe pages*, signed off with the
  rewritten `test-strategy` scenario *A gap without a failure* (`evidence/acceptance.md`).
  Worked example 2 no longer holds for `RSK` (F-documentation-7) and is rewritten as an accept of
  the ls-lint candidate.
- *Vale's facts, from task 1.3* (`evidence/toolrun-vale.md`): Vale 3.29.0. (a) `sync` writes to
  `<StylesPath>/<Package>/`: confirmed. (b) `Packages` takes a release zip at its tag; a commit
  archive syncs but does not load, so the pin is the release tag, as the delta already requires.
  (c) single rules can be enabled with no `BasedOnStyles`: confirmed. The package repositories
  moved to `vale-cli`; the manifest uses those addresses. Only the Google package is needed.
- *Tester:* no. The stage adds configuration, fixtures and textual tests; the PLAN's
  `## Invariants` rows INV-3 and INV-6 are proven by C-TC-11 and C-TC-12, not by the tester.

<a id="d-66"></a>
### D-66 Stage 1 findings: decided (step 4)

Review set: L1+L2 (7 findings), L3+L4+L5 (10); none raised Critical; 15 distinct by
`file:line`. Accepted, each re-labelled Critical:

- **F-1** (L2): `Google.EmDash` flags only a spaced dash (`'\s[—–]\s'`; checked on Vale 3.29.0),
  yet the CHANGELOG, `quality/README.md`, the `CHK-156` row and the survey say "no em dash", the
  voice rule the developer marked. Reason: a stated check that does not check what it says. None
  of the four packages flags every em dash, and the spec forbids a Meaningfy-own rule. The
  developer chose (2026-12-04): keep the rule, call it "a spaced em or en dash" everywhere, add an
  unspaced dash to the good fixture so the test shows the limit, and note the full rule on #212.
- **F-2** (L2, L3, L5 together): in a project the Vale step cannot run as written. Nothing says to
  `vale sync` first, so a first run fails with E201; `technical-writing` points to "the Vale row"
  for the command and cost, which sit in the prose under the table; and the skill states the step
  three times with facts D-40 places in `quality/README.md`. Reason: the signed-off requirement
  (*Vale runs in the verify phase*) is not met in a project. Fix: one sentence in the skill
  pointing to the Vale paragraph of `quality/README.md`, which gives sync then run;
  `docs/development/quality.md` says Vale is a writer's step with no make target (D-12: nothing
  blocks, no workflow change), so its *Add a tool* steps do not apply. A fixer.
- **F-3** (L2): `evidence/catch-documentation.md` gives the red run as "7 failed, 11 passed in
  the C- group"; the seventh failure was TC-14 (Vale's pin), outside the group. Reason: the catch
  file is what the checker reads for D-18. Lead-fixed.
- The PR's *Results* were empty. Filled after the fix pass.

Under the floor:
- L1: the Google zip has no checksum and Vale no `tools.sha256` entry (Vale is a writer's step,
  F-2); C-IT-1 does not redirect `TMPDIR`.
- L2: the manifest test does not reject `latest` or a branch as a tag, nor compare the address
  with `repository`.
- L3: the documented command does not ignore the user's global Vale folders.
- L4: `vale_manifest_problems` raises on a non-object entry and ignores unknown fields; C-TC-12's
  second test checks the parser only; folder problems show the file name, not its path; C-IT-1
  turns a network failure into a red test.
- L5: the manifest's field names differ from Semgrep's (`repository`/`reason` against
  `repo`/`why`; the spec names the former); "Vale (3.29.0)" in the page prose, read by TC-14;
  `CONTRIBUTING.md` repeats `quality.md`'s tool list.

Count: 17 raised, 15 distinct. Accepted: F-1, F-2, F-3 and the empty *Results*. Under the floor:
eleven.

<a id="d-67"></a>
### D-67 The checker's unmet item, fixed now (owner, 2026-12-04)

The checker failed stage 1 on one unmet item: the proposal's *Capabilities* line still named "the
docs configuration" under `quality-checks`, whose requirement was deleted (D-65). The developer
chose to fix it now, with the checker's two advisory points: the planted page's pass rule says
the gate must fail the broken link and names a missed stale fact in the PR; the skill's Vale
pointer names the project's fetched `.quality/README.md`. Lead-fixed, then one full-gates run.
