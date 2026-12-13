# sales-method-ownership Specification

## Purpose
One owner each for the commercial method facts the sales skills rely on: the offer ladder and its
names (`engagement-lifecycle`) and prospect qualification (`sales-qualification`), so no other skill
restates them. Established by `add-sales-bundle` (2026-10-27).

## Requirements

### Requirement: The offer ladder has one owner and one set of names
`semantic-consulting-coach/references/engagement-lifecycle.md` SHALL own the offer ladder with the
names discovery workshop, Proof of Value (deliverable: the Decision Package) and Scaling; every other
catalogue file SHALL cite it and SHALL NOT use the former Light/Deep names except the one "formerly"
note (DEC-9). Presale SHALL remain the only free stage.

#### Scenario: A file uses a former name
- **WHEN** a file under `skills/`, `docs/`, `use-cases/` or `agents/` says "Light tier" or "Deep tier" outside the "formerly" note
- **THEN** the rename task is not done

### Requirement: Qualification has one owner
`sales-qualification` SHALL own five-P, MEDDPICC and the prospect question bank;
`presales-discovery` SHALL cite it for questions and keep only the coaching posture;
`proposal-writing` SHALL NOT claim to qualify the need (DEC-10).

#### Scenario: A user asks to qualify a prospect
- **WHEN** a probe asks "score this deal on the five Ps"
- **THEN** it routes to `sales-qualification`, and the near-miss "coach me through a first meeting" routes to `semantic-consulting-coach`

### Requirement: The sales workflow is simple and provisional
`sales-operations` SHALL host one sales workflow file, marked provisional, built only from the
existing sales skills and agents: research and qualify, meeting, estimate and offer, pipeline kept
true. It SHALL NOT decide any open question of the sales method and SHALL be revised when that
method settles (DEC-9).

#### Scenario: A sales session
- **WHEN** a session loads `proposal-writing`
- **THEN** navigator shows the sales workflow, marked provisional, in its offer phase

### Requirement: The sales skills point to the external method skills
The sales skills SHALL NOT restate the negotiation method of Voss or the offer method of Hormozi.
Where they used that method, they SHALL point to the external skills `negotiation` and
`hundred-million-offers` through `skill-orchestration`. Every Meaningfy restriction on those
methods SHALL stay in the sales skills, as our own sales rules (proposal DEC-9; design D-14).

#### Scenario: A sales file after the cut
- **WHEN** a reviewer reads `sales-conversations` and `sales-qualification` after the cut
- **THEN** no passage restates either author's method, and each former passage points to the external skill through `skill-orchestration`

#### Scenario: A restriction on the method
- **WHEN** a second reader compares a sales file before and after the cut
- **THEN** every Meaningfy restriction on the method, such as "not in B2G tenders", is still there

### Requirement: No external skill sets a price
No external skill SHALL set or change a price. The price SHALL come from the commercial offering
document; `negotiation`, `hundred-million-offers` and `monetizing-innovation` MAY inform how an
offering is designed or a conversation is prepared (DEC-19).

#### Scenario: A negotiation reaches price
- **WHEN** the agent prepares a negotiation with the external negotiation skill loaded and the client asks for a lower price
- **THEN** the agent keeps the price of the offering document and offers no discount
