## MODIFIED Requirements

### Requirement: The installation's commercial facts live in its offer catalogue
Offerings and commercial structures SHALL be read from the vault note named by `offer_catalogue` in
`sales-config.yaml`, which lists each offer, its packages, where each package document lives and its
status. A price SHALL be read from the package document that note points to, and never
from the note. A price no package document states SHALL be ask-first, and no skill SHALL hold any of
these facts (DEC-3, DEC-14).

#### Scenario: A draft quotes a price
- **WHEN** a draft states a price that the package document does not state, or the offer has no
  package document
- **THEN** the draft is ask-first and carries a decision card

#### Scenario: A draft quotes the document's price
- **WHEN** a draft states the price the package document states
- **THEN** the price names the package document as its source and needs no approval of its own
