<!-- generated from architecture/use-cases/contracts-and-ndas/spec.md sha256:c791f35a8875f6c33c6eb491410b0f7fcf63102511abd9be984ab449107139a6; edit the use case -->
# UC-W16 Contracts and NDAs

## Purpose

**Brief Description:**

Tolic the lawyer (`lawyer`) drafts, revises and aligns contracts and NDAs with the owner, in a
session started in the owner's contract repository (`meaningfy-ws/legal-agreements` today). The
repository holds the clause library, the contracts and its own rules; Tolic follows them
(`corpus-repository`) and brings the legal judgement (`contract-practice`). Overleaf is reached
through its connector when installed, git otherwise.

**Trigger:** a contract or NDA is needed for a client or partner, or a counterparty sends its own draft

**Stakeholders and Interests:**

- **The owner:** a correct contract or NDA quickly, without drafting from a blank page.
- **The client or partner:** clear terms they can sign.
- **The company:** its liability, intellectual property and payment terms protected.

**Out of Scope:**

Negotiating the terms (UC-W13), the proposal and its price (UC-W8), collecting signatures, Odoo
access, HR contracts unless asked, and legal advice. Building the contract repository itself
is a software EPIC in that repository.

**Artefacts:**

- Branches and PRs in the contract repository, read by the owner.
- The open-point list and the qualified-lawyer list in each PR.
- The LaTeX source in the repository and, when the connector is installed, the contract's Overleaf
  project.

**Evidence:**

`tests/features/agents/lawyer.feature` (draft from a mission, revise a counterparty draft, propose
a clause from three overrides, and the refusals to send, to use Odoo and to touch HR contracts).
Released without a live trial (`named-workers-and-legal` DEC-17).

**Feedback Loop:**

What is off in real use comes back as a skillery issue through `skillery-feedback`; it ends as a fix
in `contract-practice` or the agent, or, when it is about the repository's rules, in the contract
repository.

**Slices:**

1. Draft, revise and align in the contract repository: released, no live trial yet (`lawyer`,
   `contract-practice`, `corpus-repository`).
2. The live trial on real contracts: planned.
3. Odoo data for deals: planned.

**Open Points:**

**Confidence:** medium. The method is written; the repository it works in is being built.

- Which gates and strict mode will the contract repository add to the contract workflow?

## Requirements

### Requirement: UC-W16 Contracts and NDAs
The catalogue SHALL ensure that the contract or NDA is drafted, revised or aligned in the contract repository on a branch with a PR, ready for the owner to review and sign.
**Level:** White · **Primary actor:** the owner · **Scope:** the catalogue

#### Scenario: UC-W16.MS Main success
- **GIVEN** The contract repository exists with an `AGENTS.md` that says how to work in it. The session is
  started in that repository. The deal is known: for a contract, usually the accepted proposal (UC-W8).
- **WHEN** 1. The owner names the document (NDA or contract type), the counterparty and the deal.
- **AND** 2. Tolic loads `contract-practice` and reads the repository's `AGENTS.md` and docs.
- **AND** 3. Tolic runs the intake interview and asks the open questions in one round.
- **AND** 4. **[human]** The owner answers them.
- **AND** 5. Tolic picks the skeleton and variants by the library's own guidance and drafts on a branch.
- **AND** 6. Tolic aligns the draft with its parent and back-to-back contracts and opens a PR listing every
  open point and every point for a qualified lawyer.
- **AND** 7. **[human]** The owner reviews the PR, with counsel where needed, merges it and sends the
  contract for signature.
- **THEN** the contract or NDA is drafted, revised or aligned in the contract repository on a branch with a PR, ready for the owner to review and sign

#### Scenario: UC-W16.E1a The contract follows an accepted proposal
- **WHEN** at step 1 the contract follows an accepted proposal
- **THEN** Tolic takes scope and price from it and asks only
  what it does not settle.
- **AND** Nothing is sent, signed or registered without the owner confirming that one action. No clause
  enters the library until the owner merges its PR. A value Tolic could not settle is marked to be
  confirmed, never guessed. The draft is not legal advice: it is for the owner and a qualified lawyer,
  and the points for that lawyer are listed. No Odoo access.

#### Scenario: UC-W16.E1b The counterparty sends its own draft
- **WHEN** at step 1 the counterparty sends its own draft
- **THEN** Tolic sorts each change by whether it changes
  legal effect, and proposes how to answer under the library's clause model.
- **AND** Nothing is sent, signed or registered without the owner confirming that one action. No clause
  enters the library until the owner merges its PR. A value Tolic could not settle is marked to be
  confirmed, never guessed. The draft is not legal advice: it is for the owner and a qualified lawyer,
  and the points for that lawyer are listed. No Odoo access.

#### Scenario: UC-W16.E5a The repository's check fails
- **WHEN** at step 5 the repository's check fails
- **THEN** Tolic stops and reports it; he never bypasses the check.
- **AND** Nothing is sent, signed or registered without the owner confirming that one action. No clause
  enters the library until the owner merges its PR. A value Tolic could not settle is marked to be
  confirmed, never guessed. The draft is not legal advice: it is for the owner and a qualified lawyer,
  and the points for that lawyer are listed. No Odoo access.

#### Scenario: UC-W16.E6a A figure differs from the parent or back-to-back contract
- **WHEN** at step 6 a figure differs from the parent or back-to-back contract
- **THEN** reported as an open point; neither
  number is changed.
- **AND** Nothing is sent, signed or registered without the owner confirming that one action. No clause
  enters the library until the owner merges its PR. A value Tolic could not settle is marked to be
  confirmed, never guessed. The draft is not legal advice: it is for the owner and a qualified lawyer,
  and the points for that lawyer are listed. No Odoo access.

#### Scenario: UC-W16.E7a The same clause was overridden in several contracts
- **WHEN** at step 7 the same clause was overridden in several contracts
- **THEN** Tolic opens a PR proposing a new version,
  naming the sources.
- **AND** Nothing is sent, signed or registered without the owner confirming that one action. No clause
  enters the library until the owner merges its PR. A value Tolic could not settle is marked to be
  confirmed, never guessed. The draft is not legal advice: it is for the owner and a qualified lawyer,
  and the points for that lawyer are listed. No Odoo access.
