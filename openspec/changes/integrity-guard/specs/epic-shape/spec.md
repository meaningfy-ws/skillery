## MODIFIED Requirements

### Requirement: The PLAN is derived and gated while shaping
Deriving and gating the PLAN SHALL be part of the shaping session, in one workflow owned by
`epic-planning`: seeds, EPIC, PLAN, gate. A shaping session SHALL end with each EPIC's PLAN gated,
not "shaped, not planned". Shaping and planning SHALL run in one session at every appetite. At the
shape-to-plan boundary, and between the EPICs of an initiative, the planner SHALL ask the owner to
`/compact` with the focus line `Focus: <id>: DEC-1..n, open questions; next: <phase>`, and SHALL NOT
compact or reset the session itself. A hand-over note on `epic-delivery`'s template SHALL be written
only when the owner leaves.
The developer SHALL NOT be asked to sign off the scenarios (R-0033; integrity-guard DEC-1).
At `TINY` to `MEDIUM` the planner SHALL write the spec deltas, run the attack and run the gate
inline; at `LARGE` and above it SHALL send one subagent for the attack and gate run 1 and one for
all deltas, and gate run 2 SHALL run inline on the listed gaps. A change shaped under
the old split and half-way through SHALL be read by the same phases (lean-delivery DEC-19 and D-17; D-8, DEC-3, DEC-4; lean-shaping-planning DEC-2; D-8).

#### Scenario: A shaping session ends
- **WHEN** a shaping session finishes an EPIC
- **THEN** its PLAN is derived and gated; the session does not end "shaped, not planned"

#### Scenario: The proposal is saved
- **WHEN** the planner saves `proposal.md` of change `x`
- **THEN** it asks the owner to `/compact` with the focus line naming `x`, its DEC list and its open questions, and does not compact or reset the session itself

#### Scenario: The second EPIC of an initiative
- **WHEN** EPIC `b` follows EPIC `a`, whose PLAN is gated
- **THEN** the planner asks the owner to `/compact` with a focus line for `b` and continues in the same session

#### Scenario: A reset between EPIC and PLAN
- **WHEN** the owner ends the session before the PLAN is gated
- **THEN** a hand-over note with the standard headings carries the work to the next session

#### Scenario: No scenario sign-off at the gate
- **WHEN** a PLAN passes its clarity gate in shaping
- **THEN** the developer is not asked to sign off its scenarios

#### Scenario: A change half-way through the old split
- **WHEN** a change was shaped under the old split and has an EPIC but no PLAN
- **THEN** the shaping phases derive and gate the PLAN, and delivery does not

#### Scenario: Deltas and gate scale with the appetite
- **WHEN** a `LARGE` EPIC reaches its PLAN
- **THEN** one subagent runs the attack and gate run 1, one writes every delta, and gate run 2 runs inline on the listed gaps
- **AND** a `SMALL` EPIC at the same point does all of it inline, with no subagent

### Requirement: Planning closes with one decision round
Planning SHALL close with one decision round to the developer holding everything delivery would
otherwise ask: the gate's gaps when below 9, each `RISK-` to accept, the merge policy when the
repository names none, and each external-library choice already known; in the question format of
`epic-delivery`. After it, delivery SHALL ask only what `epic-delivery` allows (flow-delivery DEC-5,
D-3; integrity-guard DEC-1).

#### Scenario: A PLAN passes the gate
- **WHEN** a PLAN passes its clarity gate in a repository that names no merge policy
- **THEN** the planner's closing round asks for the risks to accept and the merge policy, each with a recommendation, and no scenario sign-off
