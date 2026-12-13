<!-- 2026-11-15 (design D-30): this change lands first; `orchestrate-external-skills` also modifies
     this capability and is written on top of these two added requirements. -->

## ADDED Requirements

### Requirement: The offer profile has one owner
`proposal-writing` SHALL own the offer profile in a `## Review profile` section: what makes a
proposal and its statement of work succeed and fail, the reader's role (a sceptical buyer) and what
that reader attacks. The criteria SHALL be confirmed by the owner before the offer is framed, and
the sceptical-buyer reader SHALL read the finished draft by the brief of `guardrails` before it is
handed over. The `proposal-writer` agent, which cannot ask mid-run, SHALL return its proposed
criteria as an open question with a recommended answer when the caller passed none confirmed, and
SHALL draft only once they are passed back; it SHALL start the reader itself and return the
reader's report with the draft (generic-task-test-profiles DEC-1, DEC-5, DEC-9).

#### Scenario: Dispatched without confirmed criteria
- **WHEN** a caller dispatches `proposal-writer` with complete requirements and no confirmed criteria
- **THEN** it returns the proposed criteria as an open question with a recommended answer, and no draft

#### Scenario: Dispatched with confirmed criteria
- **WHEN** a caller dispatches `proposal-writer` with the requirements and the criteria the owner confirmed
- **THEN** it drafts, has a sceptical-buyer reader read the draft, revises on the reader's findings, and returns the draft with the reader's last report

#### Scenario: A one-shot session writes an offer
- **WHEN** a session with no owner present writes an offer through `proposal-writing`, taking the owner's answers as yes
- **THEN** it starts the sceptical-buyer reader before hand-over, or says first that the offer is unread

#### Scenario: Scope and price disagree
- **WHEN** the statement of work lists a deliverable that the price excludes, and a criterion says scope and price name the same deliverables
- **THEN** the reader raises a finding on that criterion and quotes both passages

### Requirement: Sales messages take the message profile
Sales emails and follow-ups to clients and partners SHALL take the message profile of
`executive-communication` (its `## Review profile` section): the reader's role (a busy recipient)
and what that reader attacks, with the criteria of a piece proposed from `sales-conversations`'
acceptance criteria; `sales-conversations` SHALL hold no review profile of its own (design D-38,
the owner, 2026-11-16), and SHALL point each draft it makes to that profile in its after-meeting
step, naming no role of its own (DEC-18, design D-71). In an attended session
the owner SHALL confirm the criteria and the reader SHALL run by the brief of `guardrails` before a
draft is presented as ready to send; this applies to a draft the owner picks up from a scheduled
run. A scheduled run SHALL ask for no confirmation of criteria and SHALL start no adversarial
reader; it SHALL start no other reviewer either, since the sales agent's `Agent` is scoped to the
reader (design D-62, which withdraws DEC-10's effect), so a scheduled run stays *unverified* as
before. Sending SHALL stay the owner's act (DEC-3, DEC-4, DEC-5, DEC-9).

#### Scenario: A follow-up picked up from a scheduled run
- **WHEN** the owner opens a working session and asks the sales agent to finish the follow-up that yesterday's close-day run drafted
- **THEN** the agent proposes the criteria, waits for the owner's confirmation, has a busy-recipient reader read the draft, and presents it with the reader's report; nothing is sent

#### Scenario: A follow-up written through sales-conversations
- **WHEN** a session asked for the follow-up to a first call loads `sales-conversations` and not `executive-communication`
- **THEN** the skill's after-meeting step leads it to `executive-communication`'s review profile, and before hand-over it starts the busy-recipient reader or says first that the draft is unread

#### Scenario: A scheduled run
- **WHEN** the close-day run drafts a follow-up
- **THEN** the run note holds no criteria confirmation and no adversarial reader's report, and its *Verification* says "unverified"

#### Scenario: Several drafts picked up together
- **WHEN** the owner picks up three drafts in one working session
- **THEN** the agent proposes the criteria of all three in one message, and the owner confirms or corrects each in one line
