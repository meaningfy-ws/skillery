## ADDED Requirements

### Requirement: A review reports what can be fixed
A reviewer SHALL report every Critical in full, at most five Warnings per lens, one line each, the
most serious first, and no Suggestion unless the brief asks for L5 refactoring. When it leaves
Warnings out it SHALL say how many, per lens. The result line SHALL keep its fields, its `findings`
counting what is reported. The cap SHALL be lifted when the brief says that the EPIC fixes every
accepted finding. `meaningfy-code-review` SHALL calibrate Critical with one example per lens: L1 a
guard that fails open; L2 behaviour that diverges from a spec scenario, an acceptance scenario with
no test, or a page that states wrong behaviour; L3 a broken layer rule or a contradicted decision
record; L4 and L5 a defect that loses data or hides an error (DEC-7, D-6).

#### Scenario: Twelve Warnings
- **WHEN** one lens finds two Criticals and twelve Warnings
- **THEN** the report holds both Criticals in full and five Warnings of one line, says that seven were left out, and ends in the unchanged result line with `findings=7`

#### Scenario: A grouped run
- **WHEN** an L3+L4+L5 run finds six Warnings in L3 and three in L4
- **THEN** it reports five for L3 and three for L4

#### Scenario: The cap is lifted
- **WHEN** the brief says that the EPIC fixes every accepted finding
- **THEN** every Warning and Suggestion is reported, one line each

### Requirement: A lens skips what a static check enforces
A lens SHALL NOT report a catalogue entry that a static check named in the brief enforces and that
passed in the stage's gate report. The brief SHALL list those checks. The L2 lens SHALL report, as a
Warning, a test that repeats an equivalence class or proves again at a higher tier what a lower one
proves, citing the `cosmic-python` testing checklist. The L1 lens SHALL cite
`AP-SPARQL-FROM-STRINGS` (DEC-8, D-6).

#### Scenario: Lint already covers it
- **WHEN** the brief lists import-linter as passed and the L3 lens reads its layer entries
- **THEN** it does not report on those entries and gives its time to the entries no check enforces

#### Scenario: A repeated test
- **WHEN** a stage adds three parametrised cases of one equivalence class
- **THEN** the L2 lens reports one Warning that cites the checklist rule

#### Scenario: A query built from strings
- **WHEN** the diff builds a SPARQL query with an f-string from a variable
- **THEN** the L1 lens reports it and cites `AP-SPARQL-FROM-STRINGS`

## MODIFIED Requirements

### Requirement: The default review is two grouped runs

`meaningfy-code-review` SHALL define a fixed set of **five lenses** — **L1 Security & safety**,
**L2 Spec correctness & tests**, **L3 Architecture conformance**, **L4 Principles & clean code**,
**L5 Fit, elegance & refactoring**. Each lens SHALL bundle its aspects and anchor them to existing
`cosmic-python` catalogue ids; the skill SHALL NOT mint new catalogue entries for the lenses. Inside
an EPIC the review set SHALL be the one the epic-delivery workflow file states: **one run, L2+L3**, per
stage; from MEDIUM up, at the epic end, **two grouped runs**, L2 and L3+L4+L5, and a third, L1, when
the EPIC touched a security surface. A standalone review outside an EPIC SHALL run the epic-end set.
Each run SHALL report its findings
per lens id so that a finding stays traceable to its lens. The **deep review** SHALL be four runs, L1,
L2, L3 and L4+L5, run only from LARGE up and only when the caller asks for it on a recorded risk: a
`RISK-` row of the PLAN that names the stage or its files, or a decision recorded under
`## Delivery decisions` in the change's `design.md`, cited in the brief; a MEDIUM change with a
recorded risk keeps its set, the risk named as a focus. The `code-reviewer` agent
SHALL accept a single lens or a group the review set names (L2+L3, L3+L4+L5, L4+L5), and SHALL
refuse any other several-lens brief that cites no recorded decision or active project rule,
including one that puts all five lenses in one run (DEC-3, D-4; delivery-economy DEC-6, D-5).

#### Scenario: A full standalone review

- **WHEN** a standalone review of a change outside an EPIC runs and the change touches no security surface
- **THEN** two subagent runs execute, L2 and L3+L4+L5, each reporting findings labelled by lens id, merged into one prioritised report

#### Scenario: A stage of an EPIC

- **WHEN** the `code-reviewer` agent is briefed with L2 and L3 for a stage of a LARGE EPIC
- **THEN** it reviews through both lenses and reports per lens id, no decision needed because the group is in the review set

#### Scenario: The epic end

- **WHEN** the last build stage of a MEDIUM EPIC that parses uploaded files is reviewed
- **THEN** three runs execute over the EPIC's whole diff, L2, L3+L4+L5 and L1

#### Scenario: A deep review on a recorded risk

- **WHEN** the caller asks for the deep review of a LARGE change and cites `RISK-2`, a row of the PLAN that names the stage's files
- **THEN** four subagents run, L1, L2, L3 and L4+L5, and the four reports are merged

#### Scenario: A MEDIUM change with a recorded risk

- **WHEN** the caller cites `RISK-2` for a MEDIUM change and asks for the deep review
- **THEN** the set of the MEDIUM appetite runs with the risk named as a focus, and the review says that the deep review applies from LARGE up

#### Scenario: A single-lens review

- **WHEN** the reviewer is asked to apply L1 Security only
- **THEN** exactly that lens runs as one subagent and reports only its findings

#### Scenario: Merged lenses with a recorded decision

- **WHEN** the `code-reviewer` agent is briefed with L1 and L2 as one group and the brief cites a `D-n` or an active project rule that authorises it
- **THEN** it reviews through both lenses and reports per lens id

#### Scenario: Merged lenses without a decision

- **WHEN** the `code-reviewer` agent is briefed with L1 and L4, a pair no review set names, and no recorded decision
- **THEN** it refuses with "a lens group of the review set (L2+L3, L3+L4+L5 or L4+L5), one lens, or the deep review as four runs"

#### Scenario: Five lenses in one run

- **WHEN** the `code-reviewer` agent is briefed with L1, L2, L3, L4 and L5 for one run
- **THEN** it refuses with the same message; the deep review is four runs

#### Scenario: Merged lenses for a SMALL EPIC

- **WHEN** the `code-reviewer` agent is briefed with lenses L2 and L3 for a SMALL EPIC
- **THEN** it reviews through both lenses, as the SMALL review set states

#### Scenario: Merged lenses for a MEDIUM EPIC

- **WHEN** the `code-reviewer` agent is briefed with L3, L4 and L5 for the epic end of a MEDIUM EPIC
- **THEN** it reviews through the three lenses, as the MEDIUM review set states

#### Scenario: Spec-correctness lens checks requirements, not the plan

- **WHEN** the L2 lens evaluates correctness
- **THEN** it checks conformance to the EPIC's requirements/specs and their acceptance criteria, not the implementation plan
