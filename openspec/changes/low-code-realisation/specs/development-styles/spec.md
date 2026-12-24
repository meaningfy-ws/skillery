## MODIFIED Requirements

### Requirement: Each phase names its owner or is marked planned
Every style SHALL list its phases, the first being project setup, and each phase SHALL name the one
existing skill that owns it or be marked planned. The interview SHALL list the phases of the chosen
style, each with its owner or marked planned, and an agent that reaches a planned phase SHALL stop and say so.

#### Scenario: A planned phase stops the work
- **WHEN** a repository reaches a phase that is marked planned
- **THEN** the agent says that no skill owns the phase yet and does not improvise a method

#### Scenario: A phase has one owner
- **WHEN** a phase that is not planned is read
- **THEN** it names exactly one skill, and the skill `development-style` restates none of that skill's rules

#### Scenario: The low-code path has no planned phase
- **WHEN** the phases of `low-code` are read
- **THEN** every one names a skill

## ADDED Requirements

### Requirement: Low-code screens and workflows are built on the platform
In `low-code`, screens and workflows SHALL be built and approved one by one on the platform during the
build, under `product-discovery`'s rule that nothing is invented, with no separate prototype.

#### Scenario: Discovery ends
- **WHEN** a `low-code` repository finishes its model and examples
- **THEN** the next step is platform setup, and no `prototype/` folder is created

### Requirement: The person always knows where they are
In a `low-code` repository every message that waits for the person SHALL end with where they are,
what is done, what is next and the options, produced from the phase data and the stored progress.

#### Scenario: A new session
- **WHEN** a session opens in a repository whose stored phase is the platform build
- **THEN** the first waiting message shows that phase, the next one and the options
