## MODIFIED Requirements

### Requirement: The repo work loop and the done-checklist are normative
The root `AGENTS.md` SHALL mandate the repo work loop — the change path (EPIC under `openspec/changes/` for a new, renamed, re-bounded or retired skill or agent; a direct PR from a feature branch for a change that moves no boundary), the branch flow (feature branch off `develop`, PR into `develop`), and the Definition of Done — and SHALL route to their substance rather than restate it. The Definition of Done SHALL exist as exactly one checklist, in `docs/development/README.md` §9; `CONTRIBUTING.md` SHALL link to it and SHALL NOT carry a second checklist.

#### Scenario: One checklist
- **WHEN** a contributor looks for what "done" means for a skill or agent change
- **THEN** `AGENTS.md` and `CONTRIBUTING.md` both route to `docs/development/README.md` §9, and no other file carries a done or submission checklist for changes to this repository's skills and agents (`docs/practice/ai-coding/` defines the product-project Definition of Done and is out of scope)

#### Scenario: The checklist matches the tooling
- **WHEN** the Definition of Done names a command
- **THEN** that command is a `make` target that exists
