# sales-method-ownership Specification

## Purpose
One owner each for the commercial method facts the sales skills rely on: the offer ladder and its
names (`engagement-lifecycle`) and prospect qualification (`sales-qualification`), so no other skill
restates them. Established by `add-sales-bundle` (2026-10-27).

## Requirements

### Requirement: The general commercial rules have one owner
`semantic-consulting-coach/references/engagement-lifecycle.md` SHALL own the general commercial
rules; every other catalogue file SHALL cite it. A package's stage names SHALL come from its
document, and no text by which a skill or an agent advises, frames or writes an offer SHALL present
one package's ladder as the only offer. The former Light/Deep names SHALL NOT be used. Presale SHALL
remain the only free stage.

#### Scenario: A file uses a former name
- **WHEN** a file under `skills/`, `docs/`, `architecture/use-cases/` or `agents/` says "Light tier" or
  "Deep tier"
- **THEN** the file is out of conformance

#### Scenario: A file presents one package as the offer
- **WHEN** a skill describes the Proof of Value as Meaningfy's paid offer without naming it as one
  package's stage
- **THEN** the file is out of conformance and MUST point to the package in hand

#### Scenario: A pipeline tag names a stage
- **WHEN** a pipeline stage, its requirements text or an Odoo tag names the discovery workshop, the
  Proof of Value or Scaling
- **THEN** the file is in conformance, provided it states no duration, price or term

#### Scenario: A worked example or a practice document names a stage
- **WHEN** a worked example, or a document under `docs/modules/ROOT/pages/practice/` that describes the roles in today's
  package, names that package's stages
- **THEN** the file is in conformance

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

### Requirement: The offer profile has one owner
`proposal-writing` SHALL own the offer profile in a `## Review profile` section: what makes a
proposal and its statement of work succeed and fail, the reader's role (a sceptical buyer) and what
that reader attacks. The author SHALL take the criteria from that profile, adapted to the offer,
and frame the offer without waiting for a confirmation, and the sceptical-buyer reader SHALL read
the finished draft by the brief of `guardrails` before it is handed over.

#### Scenario: A one-shot session writes an offer
- **WHEN** a session with no owner present writes an offer through `proposal-writing`, taking the owner's answers as yes
- **THEN** it starts the sceptical-buyer reader before hand-over, or says first that the offer is unread

#### Scenario: Scope and price disagree
- **WHEN** the statement of work lists a deliverable that the price excludes, and a criterion says scope and price name the same deliverables
- **THEN** the reader raises a finding on that criterion and quotes both passages

### Requirement: The proposal writer states its criteria and starts the reader
The `proposal-writer` agent SHALL state the criteria it used when the caller passed none, SHALL
draft, SHALL start the sceptical-buyer reader itself and SHALL return the draft with the criteria and the reader's
report; criteria the caller passed SHALL be used as given (generic-task-test-profiles DEC-1, DEC-5,
DEC-9; economy-rules DEC-10).

#### Scenario: Dispatched without confirmed criteria
- **WHEN** a caller dispatches `proposal-writer` with complete requirements and no criteria
- **THEN** it states the criteria from the profile, drafts, has a sceptical-buyer reader read the draft, and returns the draft with the criteria and the reader's last report

#### Scenario: Dispatched with confirmed criteria
- **WHEN** a caller dispatches `proposal-writer` with the requirements and criteria
- **THEN** it drafts against those criteria, has a sceptical-buyer reader read the draft, revises on the reader's findings, and returns the draft with the reader's last report

### Requirement: Sales messages take the message profile
Sales emails and follow-ups to clients and partners SHALL take the message profile of
`executive-communication` (its `## Review profile` section): the reader's role (a busy recipient)
and what that reader attacks, with the criteria of a piece taken from `sales-conversations`'
acceptance criteria.

#### Scenario: Several drafts picked up together
- **WHEN** the owner picks up three read drafts in one working session
- **THEN** the agent presents the three with their criteria and reports in one message, and the owner corrects any criterion in one line

### Requirement: Sales conversations point to the message profile
`sales-conversations` SHALL hold no review profile of its own (design D-38,
the owner, 2026-11-16), and SHALL point each draft it makes to the message profile of
`executive-communication` in its after-meeting step, naming no role of its own (DEC-18, design D-71).

#### Scenario: A follow-up written through sales-conversations
- **WHEN** a session asked for the follow-up to a first call loads `sales-conversations` and not `executive-communication`
- **THEN** the skill's after-meeting step leads it to `executive-communication`'s review profile, and before hand-over it starts the busy-recipient reader or says first that the draft is unread

### Requirement: A sales draft is read before it is ready to send
In an attended session and in a scheduled run alike, the sales agent SHALL state the criteria of a
sales message without waiting for a confirmation and the busy-recipient reader SHALL run by the brief of `guardrails` before a draft is
presented as ready to send.

#### Scenario: A draft in an attended session
- **WHEN** the agent drafts a sales message in an attended session
- **THEN** it states the criteria without waiting for a confirmation, and the reader runs before the draft is presented as ready to send

### Requirement: Scheduled sales drafts and sending
A scheduled run SHALL keep the busy-recipient reader's report with the draft in its run note, or mark the draft *unread* when
no reader starts; it SHALL start no other reviewer, since the sales agent's `Agent` is scoped to
the reader (design D-62), and its *Verification* SHALL say so. A draft picked up from a scheduled
run SHALL NOT be read again unless it is revised or a criterion is corrected. Sending SHALL stay
the owner's act (DEC-3, DEC-4, DEC-5, DEC-9; economy-rules DEC-10, DEC-11).

#### Scenario: A follow-up picked up from a scheduled run
- **WHEN** the owner opens a working session and asks the sales agent to finish the follow-up that yesterday's close-day run drafted and read
- **THEN** the agent presents the draft with its criteria and the reader's report; nothing is sent, and a new read starts only after a revision

#### Scenario: A scheduled run
- **WHEN** the close-day run drafts a follow-up
- **THEN** the run note holds the criteria and the busy-recipient reader's report, its *Verification* says no other reviewer ran, and nothing is sent

#### Scenario: A scheduled run where no reader starts
- **WHEN** the close-day run cannot start the reader
- **THEN** the draft is marked *unread* first in the run note and is not presented as ready to send
