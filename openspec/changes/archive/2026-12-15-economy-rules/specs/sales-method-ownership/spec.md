## MODIFIED Requirements

### Requirement: The offer profile has one owner
`proposal-writing` SHALL own the offer profile in a `## Review profile` section: what makes a
proposal and its statement of work succeed and fail, the reader's role (a sceptical buyer) and what
that reader attacks. The author SHALL take the criteria from that profile, adapted to the offer,
and frame the offer without waiting for a confirmation, and the sceptical-buyer reader SHALL read
the finished draft by the brief of `guardrails` before it is handed over. The `proposal-writer`
agent SHALL state the criteria it used when the caller passed none, SHALL draft, SHALL start the
reader itself and SHALL return the draft with the criteria and the reader's report; criteria the
caller passed SHALL be used as given (generic-task-test-profiles DEC-1, DEC-5, DEC-9; economy-rules
DEC-10).

#### Scenario: Dispatched without confirmed criteria
- **WHEN** a caller dispatches `proposal-writer` with complete requirements and no criteria
- **THEN** it states the criteria from the profile, drafts, has a sceptical-buyer reader read the draft, and returns the draft with the criteria and the reader's last report

#### Scenario: Dispatched with confirmed criteria
- **WHEN** a caller dispatches `proposal-writer` with the requirements and criteria
- **THEN** it drafts against those criteria, has a sceptical-buyer reader read the draft, revises on the reader's findings, and returns the draft with the reader's last report

#### Scenario: A one-shot session writes an offer
- **WHEN** a session with no owner present writes an offer through `proposal-writing`, taking the owner's answers as yes
- **THEN** it starts the sceptical-buyer reader before hand-over, or says first that the offer is unread

#### Scenario: Scope and price disagree
- **WHEN** the statement of work lists a deliverable that the price excludes, and a criterion says scope and price name the same deliverables
- **THEN** the reader raises a finding on that criterion and quotes both passages

### Requirement: Sales messages take the message profile
Sales emails and follow-ups to clients and partners SHALL take the message profile of
`executive-communication` (its `## Review profile` section): the reader's role (a busy recipient)
and what that reader attacks, with the criteria of a piece taken from `sales-conversations`'
acceptance criteria; `sales-conversations` SHALL hold no review profile of its own (design D-38,
the owner, 2026-11-16), and SHALL point each draft it makes to that profile in its after-meeting
step, naming no role of its own (DEC-18, design D-71). In an attended session and in a scheduled
run alike, the agent SHALL state the criteria without waiting for a confirmation and the reader
SHALL run by the brief of `guardrails` before a draft is presented as ready to send. A scheduled
run SHALL keep the reader's report with the draft in its run note, or mark the draft *unread* when
no reader starts; it SHALL start no other reviewer, since the sales agent's `Agent` is scoped to
the reader (design D-62), and its *Verification* SHALL say so. A draft picked up from a scheduled
run SHALL NOT be read again unless it is revised or a criterion is corrected. Sending SHALL stay
the owner's act (DEC-3, DEC-4, DEC-5, DEC-9; economy-rules DEC-10, DEC-11).

#### Scenario: A follow-up picked up from a scheduled run
- **WHEN** the owner opens a working session and asks the sales agent to finish the follow-up that yesterday's close-day run drafted and read
- **THEN** the agent presents the draft with its criteria and the reader's report; nothing is sent, and a new read starts only after a revision

#### Scenario: A follow-up written through sales-conversations
- **WHEN** a session asked for the follow-up to a first call loads `sales-conversations` and not `executive-communication`
- **THEN** the skill's after-meeting step leads it to `executive-communication`'s review profile, and before hand-over it starts the busy-recipient reader or says first that the draft is unread

#### Scenario: A scheduled run
- **WHEN** the close-day run drafts a follow-up
- **THEN** the run note holds the criteria and the busy-recipient reader's report, its *Verification* says no other reviewer ran, and nothing is sent

#### Scenario: A scheduled run where no reader starts
- **WHEN** the close-day run cannot start the reader
- **THEN** the draft is marked *unread* first in the run note and is not presented as ready to send

#### Scenario: Several drafts picked up together
- **WHEN** the owner picks up three read drafts in one working session
- **THEN** the agent presents the three with their criteria and reports in one message, and the owner corrects any criterion in one line
