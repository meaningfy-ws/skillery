# pr-review-modes Specification

## Purpose

Define the two modes of a Meaningfy PR review (standalone vs interactive), where each runs, how
interactive mode is entered, and the fit-and-refactoring investigation that both modes perform. The
review remains read-only; refactoring output is recommendations only.

## Requirements

### Requirement: The review skill defines two modes with distinct homes

`meaningfy-code-review` SHALL define exactly two review modes — **standalone** and **interactive** —
and SHALL state where each runs: standalone is performed by the `code-reviewer` agent (a read-only
subagent that runs to completion), and interactive is performed in the **main thread** where a
back-and-forth with the developer is possible. The skill SHALL NOT require the `code-reviewer`
subagent to hold a conversation (DEC-1).

#### Scenario: Standalone is the default

- **WHEN** a review is requested and the developer has not started discussing the PR code
- **THEN** the standalone mode runs to completion via the `code-reviewer` agent and returns prioritised findings without dialogue

#### Scenario: Interactive runs in the main thread

- **WHEN** the developer starts discussing the PR code or the returned findings
- **THEN** the review continues in interactive mode in the main thread, not inside the `code-reviewer` subagent

### Requirement: The review analysis always runs in isolated subagents

The standalone review analysis SHALL always be triggered as subagent execution(s), isolated from the
implementation/main context. The review MUST NOT be run inline in the implementation context. Only
aggregation of returned findings and the interactive discussion of them occur in the main thread
(DEC-8).

#### Scenario: Review is requested

- **WHEN** a standalone review is triggered
- **THEN** the analysis runs in one or more subagents, never inline in the implementation context

#### Scenario: Findings return to the main thread

- **WHEN** the subagent passes complete
- **THEN** their findings are aggregated and surfaced in the main thread, where interactive discussion may continue

### Requirement: Three lenses and the review set inside an EPIC

`meaningfy-code-review` SHALL define a fixed set of three lenses: `correctness`, `design` and `security`. Inside an EPIC the review set SHALL be the one the epic-delivery workflow file states: one run, `correctness`+`design`, per stage, none for a small stage the file allows; from MEDIUM up, at the epic end, two runs, `correctness` and `design`, over what no stage's review saw.

#### Scenario: A stage of an EPIC

- **WHEN** the `code-reviewer` agent is briefed with `correctness` and `design` for a stage of a LARGE EPIC
- **THEN** it reviews through both lenses and reports per lens id, no decision needed because the group is in the review set

#### Scenario: The epic end

- **WHEN** the last build stage of a MEDIUM EPIC of three stages is reviewed
- **THEN** two runs execute, `correctness` and `design`, over the last stage's own diff, the files listed by at least two of the EPIC's pull requests, the stages whose review was skipped, the docs and the spec deltas

#### Scenario: A deep review on a recorded risk

- **WHEN** the caller asks for the deep review of a LARGE change and cites `RISK-2`, a row of the PLAN that names the stage's files
- **THEN** three subagents run, `correctness`, `design` and `security`, and the three reports are merged

#### Scenario: A MEDIUM change with a recorded risk

- **WHEN** the caller cites `RISK-2` for a MEDIUM change and asks for the deep review
- **THEN** the set of the MEDIUM appetite runs with the risk named as a focus, and the review says that the deep review applies from LARGE up

#### Scenario: A single-lens review

- **WHEN** the reviewer is asked to apply `security` only
- **THEN** exactly that lens runs as one subagent and reports only its findings

#### Scenario: Merged lenses with a recorded decision

- **WHEN** the `code-reviewer` agent is briefed with `security` and `correctness` as one group and the brief cites a `D-n` or an active project rule that authorises it
- **THEN** it reviews through both lenses and reports per lens id

#### Scenario: Merged lenses without a decision

- **WHEN** the `code-reviewer` agent is briefed with `security` and `design` as one group and no recorded decision
- **THEN** it refuses with "one lens, the group correctness+design, or the deep review as three runs"

#### Scenario: Five lenses in one run

- **WHEN** the `code-reviewer` agent is briefed with L1, L2, L3, L4 and L5, or with all three new lenses, for one run
- **THEN** it refuses with the same message, adding the map for the retired ids; the deep review is three runs

#### Scenario: A retired lens id

- **WHEN** the `code-reviewer` agent is briefed with lenses L2 and L3
- **THEN** it answers with "L1 is `security`; L2 is `correctness`; L3, L4, L5 and any group of them are `design`; L1+L2 is `correctness`, plus `security` only on a named surface or risk; L2+L3 is `correctness`+`design`" and the accepted groups, and reviews nothing until briefed again

#### Scenario: Merged lenses for a SMALL EPIC

- **WHEN** the `code-reviewer` agent is briefed with `correctness` and `design` for a SMALL EPIC
- **THEN** it reviews through both lenses, as the SMALL review set states

#### Scenario: Merged lenses for a MEDIUM EPIC

- **WHEN** the `code-reviewer` agent is briefed with `correctness` and `design` for a stage of a MEDIUM EPIC
- **THEN** it reviews through both lenses, as the MEDIUM review set states

#### Scenario: Spec-correctness lens checks requirements, not the plan

- **WHEN** the `correctness` lens evaluates the change
- **THEN** it checks conformance to the EPIC's requirements/specs and their acceptance criteria, not the implementation plan

#### Scenario: A fully checked entry leaves the region

- **WHEN** the "Checked by" value of `PR-COMPONENT-FIRST` names an import-linter contract with no partial clause
- **THEN** the `design` region of `meaningfy-code-review` no longer names `PR-COMPONENT-FIRST`, and `make validate` stays green

#### Scenario: A partially checked entry stays in the region

- **WHEN** the "Checked by" value of `AP-LOGIC-IN-EDGES` names a Ruff pass with a partial clause
- **THEN** the `design` region still names `AP-LOGIC-IN-EDGES`

#### Scenario: A contract entry partly checked

- **WHEN** the "Checked by" value of `AP-CONTRACT-WEAKENED` names `mfy-contract-violation-caught` with a partial clause
- **THEN** the `design` region still names `AP-CONTRACT-WEAKENED`, as its contract placement coverage requires

### Requirement: The standalone review set outside an EPIC

A standalone review outside an EPIC SHALL run `correctness` and `design`, and `security` as a third run when the caller names a security surface or a recorded risk.

#### Scenario: A full standalone review

- **WHEN** a standalone review of a change outside an EPIC runs and the caller names no security surface and no risk
- **THEN** two subagent runs execute, `correctness` and `design`, each reporting findings labelled by lens id, merged into one prioritised report

#### Scenario: A standalone review of a security surface

- **WHEN** the caller of a standalone review says the change parses uploaded files
- **THEN** three runs execute, `correctness`, `design` and `security`

### Requirement: Each run reports per lens id

Each run SHALL report its findings per lens id (review-restructure DEC-2, DEC-3, DEC-6, D-4, D-7; delivery-economy DEC-14, DEC-18, D-5, D-14).

#### Scenario: A run of two lenses reports

- **WHEN** a review run of `correctness`+`design` reports its findings
- **THEN** each finding stands under its lens id

### Requirement: Interactive mode is a thinking-partner protocol

In interactive mode `meaningfy-code-review` SHALL act as a thinking partner: explaining findings,
weighing trade-offs against the cited principles, and co-designing fixes with the developer. It SHALL
remain read-only — it MUST NOT modify code — and SHALL leave application of accepted changes to the
`implementer` (DEC-2, DEC-3).

#### Scenario: Developer engages with a finding

- **WHEN** the developer questions or pushes back on a finding in interactive mode
- **THEN** the review responds with reasoned, principle-cited discussion and proposes options, without editing any file

#### Scenario: A fix is agreed in interactive mode

- **WHEN** the developer and the review agree on a fix
- **THEN** the review records the recommendation and defers the edit to the `implementer`, making no change itself

### Requirement: Both modes perform a fit-and-refactoring investigation

Both modes SHALL assess whether the change fits the existing code and honours the architecture and
named principles (`cosmic-python` layering, SOLID, KISS/DRY — cited by id, not restated), and SHALL
propose how the new code and the existing code it touches could be refactored toward a more elegant,
crisp, effective solution. The investigation SHALL produce **recommendations only** and SHALL NOT
edit code (DEC-3, DEC-4).

#### Scenario: New code that fits poorly

- **WHEN** the new code is a near-duplicate of a sibling or breaks a layer boundary
- **THEN** the review reports the misfit citing the relevant catalogue id and recommends a concrete refactor toward a better fit

#### Scenario: Touched existing code can be improved

- **WHEN** the change touches existing code that could be simplified or consolidated for a crisper result
- **THEN** the review recommends the refactor of that existing code as part of the investigation, without applying it

### Requirement: Refactor recommendations carry gitnexus blast radius

For every refactoring candidate, the review SHALL report the upstream blast radius
(`impact … direction: upstream`) from the result the caller's brief carries — the lead runs it once
at stage start and pastes it, at most ten lines per task — and SHALL report HIGH/CRITICAL risk with
the recommendation. The review SHALL run no `gitnexus` tool itself.

#### Scenario: High blast radius refactor

- **WHEN** the brief's impact result marks a refactor candidate's upstream impact HIGH
- **THEN** the recommendation reports that risk so the developer can weigh it before accepting

#### Scenario: The L5 lens does not re-run impact

- **WHEN** a `design` run, which holds the former L5 region, reaches a refactoring candidate named in the brief's impact result
- **THEN** it reads the radius from the brief and makes no `impact` call of its own

### Requirement: A review says when the blast radius was not computed

When the brief carries no impact result, the review SHALL say that the blast radius was not computed and proceed with the rest of
the review (DEC-4, DEC-11, D-7).

#### Scenario: gitnexus unavailable

- **WHEN** a standalone review is briefed without an impact result because the gitnexus index was unavailable
- **THEN** the review states that the blast radius was not computed and proceeds, calling no `gitnexus` tool

### Requirement: Cited catalogue ids are preserved with brief glosses

`meaningfy-code-review` SHALL keep citing `cosmic-python` catalogue entries by their stable ids
(`AP-*`, `PR-*`, `BP-*`) and SHALL keep a brief human gloss alongside each cited id. It SHALL NOT
restate the rule text nor relocate any catalogue entry; the four intake anti-patterns
(`AP-IO-IN-MODELS`, `AP-FREESTR-ANYLAYER`, `AP-DICT-AS-MODEL`, `AP-DUP-CONST`) already live in the
catalogue and stay there (DEC-5, DEC-6).

#### Scenario: A checklist line cites an id with a gloss

- **WHEN** the checklist references an architecture or code-quality rule
- **THEN** it shows the cited id plus a one-line gloss and does not copy the catalogue's rule text

#### Scenario: No catalogue relocation

- **WHEN** the change is validated against single-source-of-authority
- **THEN** no `cosmic-python` catalogue entry has been moved, renamed, or restated, and `make validate` stays green

### Requirement: A review reports what can be fixed
A reviewer SHALL report every Critical in full, at most five Warnings per lens, one line each, the
most serious first, and no Suggestion unless the brief asks for refactoring. When it leaves
Warnings out it SHALL say how many, per lens. The result line SHALL keep its fields, its `findings`
counting what is reported; a grouped run SHALL write one result line per lens id, with the same fields. The cap SHALL be lifted when the brief says that the EPIC fixes every
accepted finding.

#### Scenario: Twelve Warnings
- **WHEN** one lens finds two Criticals and twelve Warnings
- **THEN** the report holds both Criticals in full and five Warnings of one line, says that seven were left out, and ends in the unchanged result line with `findings=7`

#### Scenario: A grouped run
- **WHEN** a `correctness`+`design` run finds six Warnings in `design` and three in `correctness`
- **THEN** it reports five for `design` and three for `correctness`

#### Scenario: The cap is lifted
- **WHEN** the brief says that the EPIC fixes every accepted finding
- **THEN** every Warning and Suggestion is reported, one line each

### Requirement: Critical is calibrated per lens
`meaningfy-code-review` SHALL calibrate Critical with one example per lens:
`security` a guard that fails open; `correctness` behaviour that diverges from a spec scenario, an
acceptance scenario with no test, or a page that states wrong behaviour; `design` a broken layer
rule, a contradicted decision record, or a defect that loses data or hides an error
(review-restructure DEC-7, D-7).

#### Scenario: A guard that fails open
- **WHEN** the `security` lens finds a guard that fails open
- **THEN** it rates the finding Critical

### Requirement: A lens skips what a static check enforces
A lens SHALL NOT report a catalogue entry that a static check named in the brief enforces and that
passed in the stage's gate report. The brief SHALL list those checks. The `correctness` lens SHALL
report, as a Warning, a test that repeats an equivalence class or proves again at a higher tier
what a lower one proves, citing the `cosmic-python` testing checklist.

#### Scenario: Lint already covers it
- **WHEN** the brief lists import-linter as passed and the `design` lens meets a layer question
- **THEN** it does not report on the entries import-linter enforces and gives its time to what no check enforces

#### Scenario: A repeated test
- **WHEN** a stage adds three parametrised cases of one equivalence class
- **THEN** the `correctness` lens reports one Warning that cites the checklist rule

### Requirement: The security lens always checks queries built from strings
The `security` lens and the security checklist the tester receives SHALL include
`AP-SPARQL-FROM-STRINGS`, and SHALL NOT skip
it on a Semgrep pass, since that check sees only f-strings (review-restructure DEC-7, D-7).

#### Scenario: A query built from strings
- **WHEN** the diff builds a SPARQL query with an f-string from a variable and the `security` lens runs
- **THEN** it reports it and cites `AP-SPARQL-FROM-STRINGS`

### Requirement: A review run is diff-driven
A lens run SHALL read the diff, the specs and the stage's gate report, look for defects in what the
diff changed, and cite a `cosmic-python` catalogue id where one applies. Its lens region SHALL
decide which findings are its own; the run SHALL NOT be required to check every entry of the
region one by one, and SHALL stay silent where nothing is wrong (delivery-economy DEC-15, D-6).

#### Scenario: A defect outside the obvious entries
- **WHEN** a `design` run finds a function that swallows an error and the brief lists no check for it
- **THEN** it reports the defect with the catalogue id it reads up for it, without walking the rest of the region first

#### Scenario: A clean diff
- **WHEN** a `correctness` run finds the diff agrees with every scenario it touches
- **THEN** it reports no findings and its result line says `findings=0`

### Requirement: The design and correctness regions cover contracts and properties
The `design` region SHALL cover contract placement: the four contract entries of
`design-by-contract`, and a defensive re-check of a precondition inside a contracted function. The
`correctness` region SHALL cover property quality: a property that a plausible wrong implementation
would also pass is a finding. Both SHALL cite the ids and SHALL NOT restate the rules. No lens SHALL
be added (contracts-in-code DEC-10; seed WP 11).

#### Scenario: A misplaced contract
- **WHEN** a `design` run reviews a stage whose model validator checks an invariant that spans two aggregates
- **THEN** it reports a finding under `design`, citing `BP-INVARIANT-IN-MODEL`

#### Scenario: A re-checked precondition
- **WHEN** a `design` run reviews a function whose body tests again the precondition its contract states
- **THEN** it reports a finding under `design`

#### Scenario: A property without teeth
- **WHEN** a `correctness` run reviews a property that asserts only that a result is not empty
- **THEN** it reports a finding under `correctness`, naming a wrong implementation the property would pass

### Requirement: The three lenses cover specs, design and security

`correctness` SHALL cover that the specs, tests and docs agree with the code, `design` architecture conformance, principles and clean code, fit and refactoring, and `security` security and safety (lean-shaping-planning DEC-6; D-5).

#### Scenario: A lens named by its coverage

- **WHEN** a reviewer is asked which lens checks that the specs and the code agree
- **THEN** the answer is `correctness`

### Requirement: Each lens anchors its region to catalogue ids

Each lens SHALL anchor its region to existing catalogue ids, those of `cosmic-python` and the contract entries of `design-by-contract`. Together the regions SHALL cover the entries of both that no gating check fully enforces. A region SHALL NOT name an entry whose "Checked by" value is a gating check with no partial clause, and the skill SHALL NOT mint new catalogue entries for the lenses (contracts-in-code DEC-10; rules-to-checks DEC-5, DEC-21).

#### Scenario: A region names only existing ids

- **WHEN** the regions of the three lenses are read
- **THEN** every id they name is an entry of `cosmic-python` or `design-by-contract`

### Requirement: The deep review is three runs on a recorded risk

The deep review SHALL be three runs, `correctness`, `design` and `security`, run only from LARGE up and only when the caller asks for it on a recorded risk: a `RISK-` row of the PLAN that names the stage or its files, or a decision recorded under `## Delivery decisions` in the change's `evidence/decisions-log.md`, cited in the brief. A MEDIUM change with a recorded risk keeps its set, the risk named as a focus.

#### Scenario: A deep review without a recorded risk

- **WHEN** the caller asks for the deep review of a LARGE change and cites no `RISK-` row and no decision
- **THEN** the set of the appetite runs, not the deep review

### Requirement: The code-reviewer agent refuses unrecorded lens groups

The `code-reviewer` agent SHALL accept a single lens or the group `correctness`+`design`, and SHALL refuse any other several-lens brief that cites no recorded decision or active project rule, including one that puts all three lenses in one run. A brief that names a retired lens id (L1 to L5) SHALL be answered with the map to the new ids and the accepted groups.

#### Scenario: All three lenses in one run

- **WHEN** the `code-reviewer` agent is briefed with `correctness`, `design` and `security` for one run and no recorded decision
- **THEN** it refuses with "one lens, the group correctness+design, or the deep review as three runs"
