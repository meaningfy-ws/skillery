# commercial-portfolio Specification

## Purpose

How the sales skills work from a commercial package: the general rules stay in the skills, each
package's prices and terms stay in its own document outside the repository, and every commercial
fact in an output names its source.

## Requirements

### Requirement: Skills work from a package document and the general rules
Each sales skill SHALL work from the user's context, the general commercial rules and the matching
package document. The sales skills are `semantic-consulting-coach`, `proposal-writing` and
`decision-package`. A sales skill SHALL NOT carry any one package's prices, terms or nuances in its
own text. Where the packages live SHALL come from the installation's configuration, and the skill
SHALL ask when the installation names no place.

#### Scenario: The user's context is the starting point
- **WHEN** a user starts work on a sale
- **THEN** the skill takes from the user whom the work addresses and what is being sold or proposed, before it reads any package

#### Scenario: A proposal for a named package
- **WHEN** the user asks for a proposal for a Luxembourg SME client and names the package to offer
- **THEN** the skill reads that package's document, and the offer, stages, prices and perks in the proposal come from it, with the general rules applied

#### Scenario: The installation names where the packages live
- **WHEN** the installation's offer catalogue names the place of the package the user asks for
- **THEN** the skill reads the package document from that place and does not ask where the packages live

#### Scenario: Where the packages live is unknown
- **WHEN** the skill needs a package and neither the installation nor the user names where the packages are kept
- **THEN** it asks the user where they live, or for the document itself, and invents no commercial terms

### Requirement: Every package document follows one light template
skillery SHALL hold one package template listing the fields every package document fills in, and
SHALL NOT hold any package's prices or terms. When a skill reads a package document, it SHALL name
any template field the document lacks instead of filling it in.

#### Scenario: A package without a price
- **WHEN** the package document the user names has no price and pricing basis
- **THEN** the skill reports the missing field and asks, and does not estimate a price

### Requirement: Every commercial fact names its source
A skill that writes a commercial fact into an output SHALL name its source: the package document
(its name and review date) or the general rules. A package fact that contradicts a general rule
SHALL be raised to the owner, not applied.

#### Scenario: A proposal states a price
- **WHEN** a proposal written from a package states a price
- **THEN** the price names the package document and its review date as its source

#### Scenario: A package offers a free deliverable
- **WHEN** the package document offers a deliverable free of charge outside presale
- **THEN** the skill stops and asks the owner, and applies neither the package nor the rule silently

### Requirement: The offer catalogue indexes the portfolio
The sales agent's offer catalogue SHALL list each offer, its packages, where each package document
lives and its status, and SHALL hold no price or price range (DEC-13).

#### Scenario: A price in the catalogue
- **WHEN** the offer catalogue template or its configuration names a price or a price range
- **THEN** it is out of conformance; the price belongs to the package document

### Requirement: No package's facts stay in skillery
No file under `skills/` SHALL state a package's durations, prices or terms; the name of a stage
alone is allowed. Today's package SHALL leave skillery only after the owner confirms its document
is placed where offerings live.

#### Scenario: A skill restates a duration
- **WHEN** a skill file states "4–6 weeks, calendar-boxed" or "1–2 day workshop" after the change
- **THEN** `make validate` fails on the no-package-facts test
