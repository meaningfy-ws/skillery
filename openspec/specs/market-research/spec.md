<!-- generated from architecture/use-cases/market-research/spec.md sha256:82ff80272e403700629934684c4c620c64e6d521bfbca6aadb97c3af0b7c1cb3; edit the use case -->
# UC-W11 Market research

## Purpose

**Brief Description:**

Market research: identify a target market and its buyers, so commercial structures can target them.

**Trigger:** a new market is considered, or a commercial structure needs a target

**Stakeholders and Interests:**

- **The owner:** a market worth aiming at, chosen on evidence.
- **The salesperson:** a clear picture of who to approach and why.
- **The commercial structure (UC-W12):** a target and buyer descriptions to design the offer for.
- **Qualification (UC-W9):** Fit criteria grounded in the chosen market.

**Out of Scope:**

Designing the offer (UC-W12), qualifying individual leads and partners (UC-W9), daily pipeline work
(UC-W7) and tender watching (it exists outside the catalogue).

**Artefacts:**

- Planned: the market brief (target, buyer personas, sources, fit, risks), read by the owner and by
  UC-W12; where it lives is open.
- Planned: the `market-researcher` agent (`add-commercial-chain`).

**Evidence:**

- Planned: Gherkin scenarios and an outcome suite (`add-commercial-chain`).
- Every claim in the brief has a source or is marked as an estimate (checked by reading).

**Feedback Loop:**

A target that yields no qualified leads in UC-W9, or a buyer persona that sales conversations
contradict (UC-W10), is noted in the brief and becomes an issue; it ends as a revised brief or a
change to the research method.

**Slices:**

1. A market brief from one hypothesis: planned (`add-commercial-chain`).

**Open Points:**

**Confidence:** low. Only the goal and its place in the commercial chain are stated by the owner;
the steps, sources and artefact are a first guess.

- Which markets come first (sectors, B2B or B2G, geographies)?
- Where does the market brief live and in what form: Confluence, the vault, or Odoo?
- Which sources are allowed, given that paid data sources are excluded for the sales agent?

## Requirements

### Requirement: UC-W11 Market research
The catalogue SHALL ensure that a target market and its buyers are described well enough for a commercial structure to target them.
**Level:** White · **Primary actor:** the owner · **Scope:** the catalogue

#### Scenario: UC-W11.MS Main success
- **GIVEN** The owner has a market hypothesis: a sector, a geography or a kind of buyer, B2B or B2G. The agent
  can read Odoo's deal history, the company memory and public sources. The services catalogue is in
  `docs/modules/ROOT/pages/practice/ai-sales/semantic-layer-services.adoc`.
- **WHEN** 1. The owner states the market hypothesis and the question it must answer.
- **AND** 2. The agent asks the questions that sharpen it: segment, geography, buyer role, B2B or B2G.
- **AND** 3. The agent reads what Meaningfy already knows: past deals and contacts in Odoo, notes in Confluence
  and the vault.
- **AND** 4. The agent researches public sources: signals of the market's size, its buyers and their pains,
  competitors, public tenders.
- **AND** 5. The agent describes the target market and its buyer personas, each claim with its source and
  confidence.
- **AND** 6. The agent states the fit with Meaningfy's services and the open risks.
- **AND** 7. **[human]** The owner accepts the target, narrows it or drops it.
- **AND** 8. The agent files the market brief where the commercial structure (UC-W12) will read it.
- **THEN** a target market and its buyers are described well enough for a commercial structure to target them

#### Scenario: UC-W11.E3a Meaningfy has no history in the market
- **WHEN** at step 3 Meaningfy has no history in the market
- **THEN** the agent says so, and the brief rests on public
  sources only.
- **AND** Every claim carries its source, and an estimate without one is marked as such. Nothing is published,
  bought or sent.

#### Scenario: UC-W11.E4a A paid data source would help
- **WHEN** at step 4 a paid data source would help
- **THEN** the agent does not buy or sign up; it names the source and asks.
- **AND** Every claim carries its source, and an estimate without one is marked as such. Nothing is published,
  bought or sent.

#### Scenario: UC-W11.E7a The owner narrows the target
- **WHEN** at step 7 the owner narrows the target
- **THEN** the agent returns to 4 with the narrowed segment.
- **AND** Every claim carries its source, and an estimate without one is marked as such. Nothing is published,
  bought or sent.
