## ADDED Requirements

### Requirement: The model check has a tier row
`tiers.tsv` SHALL hold a `make` row `model` for `check-models`: off at Script, enforced at Standard and
Critical.

#### Scenario: Two scaffolds
- **WHEN** one project is scaffolded at the Script tier and another at the Standard tier
- **THEN** `check-models` is in neither `CHECKS` nor `ADVISORY` of the first, and in `CHECKS` of the second
