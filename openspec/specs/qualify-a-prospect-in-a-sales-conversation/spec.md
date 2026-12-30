<!-- generated from architecture/use-cases/qualify-a-prospect-in-a-sales-conversation/spec.md sha256:f4bb49f2416f8fb4ea70b410a5651225ee7a2ce783c15ef8717d98c230ef9890; edit the use case -->
# UC-W10 Qualify a prospect in a sales conversation

## Purpose

**Brief Description:**

Qualify a prospect in a sales conversation: against a commercial structure, the domain and readiness to buy. The method, `sales-qualification`, is in the plugin `meaningfy-sales` of the marketplace `vaultsmith`, whose repository is private.

**Trigger:** a sales conversation with a prospect is under way or just ended

**Stakeholders and Interests:**

- **The salesperson:** a clear read of the prospect and the next move.
- **The prospect:** a next step that matches where they are, not a premature offer.
- **The owner:** the free and paid line held, and effort spent on prospects ready to buy.

**Out of Scope:**

Qualifying leads and partners before contact (UC-W9), daily pipeline grooming (UC-W7), writing the
offer (UC-W8), coaching the engagement design (`semantic-consulting-coach`, UC-W22) and negotiation
(UC-W13).

**Artefacts:**

- The assessment on the Odoo opportunity: five-P score, domain, readiness, gaps, next step; read by
  the sales team and the sales assistant.
- The next activity in Odoo.
- Planned: the agent and its skill (`add-commercial-chain`), reading the commercial structure
  (UC-W12).

**Evidence:**

- Planned: Gherkin scenarios built from recorded conversations, and an outcome suite
  (`add-commercial-chain`).
- The recorded next step matches the readiness stage named (checked by reading).

**Feedback Loop:**

A prospect who moved faster or slower than assessed, or a question the agent should have suggested,
becomes a Defect issue; it ends as a change to the qualification guidance or an Examples row.

**Slices:**

1. Assessment after the conversation: planned (`add-commercial-chain`).
2. Live support during the conversation: planned (`add-commercial-chain`).

**Open Points:**

**Confidence:** medium. The five-P score, Challenger selling and the two-way signal are decided in
`add-sales-bundle`, and the engagement stages exist; the steps and the live mode are extrapolated.

- Is this the same agent as UC-W9 (one qualification method, three variants) or a mode of the sales
  assistant (UC-W7)?
- Is live support during a call wanted, and from which transcript source?

## Requirements

### Requirement: UC-W10 Qualify a prospect in a sales conversation
The catalogue SHALL ensure that the prospect is assessed against the commercial structure, the domain and readiness to buy, and the next step is named.
**Level:** White · **Primary actor:** a Meaningfy salesperson · **Scope:** the catalogue

#### Scenario: UC-W10.MS Main success
- **GIVEN** The notes or the transcript of the conversation exist, and the prospect is in Odoo. The commercial
  structure (UC-W12) gives the offer to qualify against; until it exists, the agent uses the services
  catalogue `docs/modules/ROOT/pages/practice/ai-sales/semantic-layer-services.adoc` and the engagement stages in
  the engagement lifecycle of `semantic-consulting-coach` (plugin `meaningfy-consulting`).
- **WHEN** 1. The salesperson gives the notes or the transcript and names the prospect.
- **AND** 2. The agent reads the prospect's history in Odoo and the company memory.
- **AND** 3. The agent maps what was said to the five P and to the domain: which services or Semantic Layer
  building blocks the need touches.
- **AND** 4. The agent assesses readiness to buy: still presale, ready for Discovery & Onboarding (discovery workshop or
  Proof of Value), or direct to build.
- **AND** 5. The agent names the gaps and the questions or teaching point for the next conversation, in the
  Challenger manner.
- **AND** 6. The agent proposes the next step and whether the lead becomes an opportunity on the two-way
  signal.
- **AND** 7. **[human]** The salesperson accepts the assessment and the next step.
- **AND** 8. The agent records the assessment, the conversion if accepted, and the next activity in Odoo.
- **THEN** the prospect is assessed against the commercial structure, the domain and readiness to buy, and the next step is named

#### Scenario: UC-W10.E1a The conversation is still running
- **WHEN** at step 1 the conversation is still running
- **THEN** the agent returns only the next two or three questions;
  the full assessment follows after the call.
- **AND** Nothing is sent to the prospect. Odoo changes wait for the salesperson's acceptance. What the
  conversation did not reveal is marked unknown, not guessed.

#### Scenario: UC-W10.E3a The need is outside Meaningfy's domain
- **WHEN** at step 3 the need is outside Meaningfy's domain
- **THEN** the agent says so and proposes a referral or a drop.
- **AND** Nothing is sent to the prospect. Odoo changes wait for the salesperson's acceptance. What the
  conversation did not reveal is marked unknown, not guessed.

#### Scenario: UC-W10.E4a The talk has moved from "is this relevant?" to "what should we do?"
- **WHEN** at step 4 the talk has moved from "is this relevant?" to "what should we do?"
- **THEN** presale has reached its
  boundary, and the next step is a paid offer (UC-W8).
- **AND** Nothing is sent to the prospect. Odoo changes wait for the salesperson's acceptance. What the
  conversation did not reveal is marked unknown, not guessed.

#### Scenario: UC-W10.E6a The prospect refused explicitly
- **WHEN** at step 6 the prospect refused explicitly
- **THEN** the agent proposes marking the deal lost, with the reason.
- **AND** Nothing is sent to the prospect. Odoo changes wait for the salesperson's acceptance. What the
  conversation did not reveal is marked unknown, not guessed.
