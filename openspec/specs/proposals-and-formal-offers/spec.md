<!-- generated from architecture/use-cases/proposals-and-formal-offers/spec.md sha256:92988d5d665b421a1ebafd6e43bf9684896046d50c03b3c87d137158241a79e1; edit the use case -->
# UC-W8 Proposals and formal offers

## Purpose

**Brief Description:**

Proposals and formal offers from client requirements, standard or bespoke: an assistant that asks the right questions and leads to a sendable PDF in company style, or a simpler proposal email. The `proposal-writer` agent drafts the proposal or email; the company-style PDF is not built yet. The agent and the skills named here are in the plugins `meaningfy-sales` and `meaningfy-consulting` of the marketplace `vaultsmith`, whose repository is private.

**Trigger:** a client states requirements and asks for an offer

**Stakeholders and Interests:**

- **The salesperson:** a sendable offer.
- **The client:** a clear scope and price.
- **The owner:** the margin and the commitments kept.

**Out of Scope:**

Pricing strategy and packaging (UC-W12), qualifying whether to bid at all (UC-W9, UC-W10), contract
drafting (UC-W16) and sending anything to the client.

**Artefacts:**

- The proposal draft (Markdown) or the proposal email text, in the caller's working folder.
- The open-questions list with recommended answers.
- Not built, and not planned in skillery: the company-style PDF rendered from the draft.

**Evidence:**

- The scenarios of the agent are kept in `vaultsmith`.
- The draft names its scope boundary, its estimate range and its assumptions (checked by reading).

**Feedback Loop:**

A proposal the owner rewrote, or a client question the agent should have asked, becomes a Defect
issue; it ends as a new question in `proposal-writing`'s checklist or a scenario row in the feature
file. Accepted proposals are kept as examples for the PDF template slice.

**Slices:**

1. Draft a proposal or email from stated requirements: served by `vaultsmith`, not by skillery
   (`proposal-writer`, `proposal-writing`, `estimation`).
2. Decision Phase offers: served by `vaultsmith`, not by skillery (`decision-package`).
3. The company-style PDF: not planned in skillery; it belongs to `vaultsmith`.

**Open Points:**

**Confidence:** high for slices 1 and 2 (the owner approved the sections on 2026-10-26); medium for
the PDF slice.

- Which PDF toolchain and template carry the company style (LaTeX, as UC-W16, or another)?
- Who may approve a price: the owner only, or the salesperson within a band?

## Requirements

### Requirement: UC-W8 Proposals and formal offers
The catalogue SHALL ensure that a sendable proposal exists, a PDF in company style or a simpler proposal email, built from the answers to the right questions.
**Level:** White · **Primary actor:** a Meaningfy salesperson or consultant · **Scope:** the catalogue

#### Scenario: UC-W8.MS Main success
- **GIVEN** The client's requirements are written down.
- **WHEN** 1. The caller passes the requirements and the form wanted (formal proposal or email).
- **AND** 2. The agent returns the open questions.
- **AND** 3. The caller answers them.
- **AND** 4. The agent estimates the effort.
- **AND** 5. The agent drafts the scope, the estimate and the executive summary.
- **AND** 6. The agent returns the draft and a recommendation to send it.
- **AND** 7. **[human]** The salesperson or the owner reviews the price and sends the proposal.
- **THEN** a sendable proposal exists, a PDF in company style or a simpler proposal email, built from the answers to the right questions

#### Scenario: UC-W8.E1a The requirements are only a conversation note
- **WHEN** at step 1 the requirements are only a conversation note
- **THEN** the agent returns the questions that turn them
  into stated requirements, and the use case restarts at 1.
- **AND** Nothing is sent and no price is committed without the owner; open questions are returned to the caller.

#### Scenario: UC-W8.E3a The caller cannot answer a pricing question
- **WHEN** at step 3 the caller cannot answer a pricing question
- **THEN** the agent drafts with a stated assumption and
  flags it in the executive summary.
- **AND** Nothing is sent and no price is committed without the owner; open questions are returned to the caller.

#### Scenario: UC-W8.E4a The work is a Decision Phase rather than a build
- **WHEN** at step 4 the work is a Decision Phase rather than a build
- **THEN** the agent drafts the Decision Package offer
  (`decision-package`) instead of a build estimate.
- **AND** Nothing is sent and no price is committed without the owner; open questions are returned to the caller.

#### Scenario: UC-W8.E7a The owner rejects the price
- **WHEN** at step 7 the owner rejects the price
- **THEN** the agent returns the trade-off (scope against price), never a
  silent discount.
- **AND** Nothing is sent and no price is committed without the owner; open questions are returned to the caller.
