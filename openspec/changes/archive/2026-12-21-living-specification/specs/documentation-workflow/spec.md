## ADDED Requirements

### Requirement: A writer takes terms from the glossary
`technical-writing` SHALL tell the writer to read the project's glossary and existing docs for its
terms, and SHALL NOT name a memory file as a source (living-specification DEC-8).

#### Scenario: The writer looks for a term
- **WHEN** a writer starts a page and needs the project's terms
- **THEN** `technical-writing` sends it to the glossary and existing docs, and its text names no `MEMORY.md`
