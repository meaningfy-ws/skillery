<!-- Re-shape 2026-12-03 (design D-49 to D-52): the write paths address six kinds; an invariant
     reaches the tester through the `## Invariants` section itself, not an error-matrix row; the
     gate checks the list (#143). Re-signed in task 0.4 (D-54): *A write path left out*, *Deriving
     a PLAN with an invariant left to the tester*, *A tester dispatched on an invariant left to
     it*, and the three scenarios of *The gate checks every write path*. The other scenarios are as
     signed off on 2026-11-14. -->

## ADDED Requirements

### Requirement: The shaping interview asks for invariants
`epic-planning`'s test-scenario interview SHALL ask which invariants must hold, each stated so that
a property test could check it and each with an example; "none" SHALL be a valid answer recorded
with its reason. The answers SHALL be recorded with the interview, in the change's `inputs/qa.md`,
where PLAN derivation reads them (activity-test-profiles DEC-5; design D-4).

#### Scenario: An EPIC that keeps one fact in two places
- **WHEN** the developer says a label is held in two stores
- **THEN** `inputs/qa.md` records the invariant "the label is the same in both stores" with an example that holds and one that would break it

#### Scenario: An EPIC with no invariant
- **WHEN** the developer answers that a wording-only change has no invariant
- **THEN** the answer is recorded as "None" with that reason

### Requirement: The PLAN records invariants
A PLAN's `design.md` SHALL hold an `## Invariants` section directly before `## Error matrix`: a
table with one row per invariant the change introduces or relies on, each with an id `INV-<n>`, the invariant, an example, the write paths that can break it and the
test that proves it on each path, or one line "None" with the reason. The write-path cell SHALL
address each of six kinds (create, update, replace, delete, bulk or import, internal), with that
kind's paths or "none". The test cell SHALL name one test per path, an example per path or one
property over the listed paths, never both. The section SHALL NOT be empty. Where the interview
holds no answer to the invariants question, PLAN derivation SHALL propose invariants from the EPIC,
mark each "proposed, not confirmed" and put them to the developer before the gate, and SHALL NOT
write "None". A PLAN derived before the template held the section need not gain it
(activity-test-profiles DEC-5, DEC-12; design D-1, D-2, D-51).

#### Scenario: A write path left out
- **WHEN** `epic-planning` derives the PLAN of an EPIC that keeps one label in two stores and offers create, rename and replace
- **THEN** the PLAN ties create to both stores, because the write-path cell must address create, update, replace, delete, bulk or import and internal

#### Scenario: A PLAN whose interview had no invariants answer
- **WHEN** `epic-planning` derives the PLAN of an EPIC shaped before the invariants question existed, which keeps one label in two stores
- **THEN** the section holds the one-label invariant marked "proposed, not confirmed", and it is put to the developer before the gate

#### Scenario: A PLAN with no invariant
- **WHEN** `epic-planning` derives the PLAN of a change for which the interview recorded "None"
- **THEN** the section holds the one line "None" with the reason, not an empty heading

### Requirement: Invariants reach the tester
An invariant left to the adversarial tester SHALL have a test cell that starts with `tester`. Which
properties the tester takes, and when it runs, are the rules of the tester's brief and the stage
loop in `epic-delivery`; `epic-planning` SHALL point to them and SHALL NOT restate them. Where no
tester runs on the stage, the test cell SHALL NOT start with `tester`: it SHALL name the builder's
test or scenario that proves the invariant on each write path; the developer confirmed this on
2026-12-03 (activity-test-profiles DEC-5, DEC-7, DEC-11; design D-24, D-49, D-50).

#### Scenario: A tester dispatched on an invariant left to it
- **WHEN** the tester is dispatched on a stage whose PLAN holds `INV-1` with a test cell starting with `tester`
- **THEN** the tester's report has a row for `INV-1` naming the test that proves it, new or existing, with its result

#### Scenario: A stage without a tester
- **WHEN** `epic-planning` derives the PLAN of an EPIC whose stage changes no code, so no tester runs on it, and the PLAN holds an invariant
- **THEN** the invariant's test cell names the builder's test for each write path and does not start with `tester`

#### Scenario: Deriving a PLAN with an invariant left to the tester
- **WHEN** `epic-planning` derives a PLAN after the developer answered "leave it to the tester" for an invariant
- **THEN** the row is not marked proposed, its write-path cell addresses all six kinds, and its test cell starts with `tester`

### Requirement: The gate checks every write path
`clarity-gate`'s checklist SHALL ask, within its existing item on placed test cases, that every
row of a PLAN's `## Invariants` section addresses the six write-path kinds and names a test for
each path; a PLAN with a row that does not, or with a row still marked "proposed, not confirmed",
SHALL NOT pass the gate, whatever its score. No accepted-gap decision SHALL waive this item: the
route by which the developer accepts a gap and lets a PLAN proceed below 9 SHALL NOT apply to it,
and the PLAN SHALL be revised until every row passes. The checklist SHALL keep its 13 items
(activity-test-profiles DEC-12; design D-52; issue #143).

#### Scenario: A PLAN whose invariant misses a write path
- **WHEN** the gate scores a PLAN whose invariant row lists only rename and replace for a label held in two stores
- **THEN** the gate names the kinds left unaddressed, create among them, and the PLAN does not pass

#### Scenario: An accepted gap offered for the item
- **WHEN** the developer offers to accept, by a decision, an invariant row that lists no create path
- **THEN** the gate still does not pass, and the row is revised to address create

#### Scenario: The gate reads a None line
- **WHEN** the gate scores a PLAN whose section holds "None" with a reason
- **THEN** the item passes on that line

## MODIFIED Requirements

### Requirement: The EPIC and PLAN templates speak plain language
The `meaningfy` schema's instructions and its `proposal`, `design` and `tasks` templates SHALL state
their guidance in common, precise words, without method jargon such as "golden thread", "spine",
"altitude", "bet", "Shape-Up" or lists of acronyms; their files and headings SHALL stay as they are (DEC-12),
except that the `design` template gains the one heading `## Invariants` (activity-test-profiles DEC-5).
`epic-planning` SHALL have no second EPIC template (DEC-13).

#### Scenario: The parent citation is asked for in plain words
- **WHEN** a reader opens the `design` or `tasks` template
- **THEN** it asks them to name the EPIC the plan derives from, without the term "golden thread"

#### Scenario: Headings are unchanged
- **WHEN** the rewritten proposal template is compared with the previous one
- **THEN** its `##` headings are identical

#### Scenario: The design template's one new heading
- **WHEN** the design template is compared with the one before activity-test-profiles
- **THEN** its `##` headings are identical except for `## Invariants`, placed before `## Error matrix`
