## MODIFIED Requirements

### Requirement: The default review is two grouped runs

`meaningfy-code-review` SHALL define a fixed set of three lenses: `correctness`, `design` and `security`. Inside an EPIC the review set SHALL be the one the epic-delivery workflow file states: one run, `correctness`+`design`, per stage, none for a small stage the file allows; from MEDIUM up, at the epic end, two runs, `correctness` and `design`, over what no stage's review saw. A standalone review outside an EPIC SHALL run `correctness` and `design`, and `security` as a third run when the caller names a security surface or a recorded risk. Each run SHALL report its findings per lens id (review-restructure DEC-2, DEC-3, DEC-6, D-4, D-7; delivery-economy DEC-14, DEC-18, D-5, D-14).

#### Scenario: A full standalone review

- **WHEN** a standalone review of a change outside an EPIC runs and the caller names no security surface and no risk
- **THEN** two subagent runs execute, `correctness` and `design`, each reporting findings labelled by lens id, merged into one prioritised report

#### Scenario: A standalone review of a security surface

- **WHEN** the caller of a standalone review says the change parses uploaded files
- **THEN** three runs execute, `correctness`, `design` and `security`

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

## ADDED Requirements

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
