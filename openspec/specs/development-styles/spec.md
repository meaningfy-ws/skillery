# development-styles Specification

## Purpose

A repository takes one development style, a path through discovery and realisation. This capability
holds the layers, the styles, their phases and owners, the choice at setup, and the promotion gate,
the only way a style ends or changes.

## Requirements

### Requirement: Two layers and three styles as paths through them
The skill `development-style` SHALL define two layers, discovery and realisation, realisation being
either engineered realisation or platform realisation, and SHALL define exactly three development
styles as paths through them: `engineered` (engineered realisation), `prototype-first` (discovery,
then the promotion gate) and `low-code` (discovery, then platform realisation).

#### Scenario: A prototype medium is not a style
- **WHEN** a person asks for a React prototype or for static pages
- **THEN** the style is `prototype-first` and the medium is a property of its discovery, never a fourth style

### Requirement: The layers and the styles are held once
The discovery phases SHALL be one list shared by every style that has them. No other skill SHALL
restate the layers or the styles.

#### Scenario: Two styles share the discovery phases
- **WHEN** the phases of `prototype-first` and of `low-code` are read
- **THEN** their discovery phases are the same list, held once

### Requirement: A repository takes one style at setup
A repository SHALL have exactly one development style at a time. The setup interview SHALL propose
the style from three yes or no questions (is a business user steering the work live; is the first
goal to learn what to build, more than to build it; will the result run on a low-code platform the
organisation operates), all no giving `engineered`, and SHALL record the style only after the person
confirms it. A repository with no recorded style SHALL be read as `engineered`.

#### Scenario: All no gives the engineered style
- **WHEN** the three questions are answered no
- **THEN** the interview proposes `engineered` and scaffolds as it did before this change, apart from the style record and its check

#### Scenario: A mixed product is two repositories
- **WHEN** a product has a low-code front and an engineered backend
- **THEN** each repository records its own style, and neither records two

#### Scenario: The style is not recorded without the person's yes
- **WHEN** the interview has proposed a style and the person has not confirmed it
- **THEN** no style is written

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

### Requirement: A style ends or changes only through the promotion gate
A repository's style SHALL change only through the promotion gate, with a decision id. For
`prototype-first` the gate SHALL be the fate decision, one of discard the prototype, promote what was
approved, or drop the idea; a promotion SHALL need the business user's approval of the content and
the technical owner's approval of the promotion, and SHALL hand over the seed in `product-discovery`'s
seed form.

#### Scenario: A build is asked for before the fate decision
- **WHEN** a `prototype-first` repository with a prototype is asked to start building and no fate decision is recorded
- **THEN** the agent asks for the fate decision first and builds nothing

#### Scenario: A build is asked for with no prototype
- **WHEN** a `prototype-first` repository with no prototype is asked to start building
- **THEN** the agent asks what the tool is for, stays in discovery and builds nothing

#### Scenario: A promotion with one approval
- **WHEN** the business user has approved the content and the technical owner has not approved the promotion
- **THEN** the style does not change

#### Scenario: A style edited without a decision
- **WHEN** the recorded style differs from the last one a decision id names
- **THEN** a check reports it

### Requirement: The low-code gate is a re-assessment
For `low-code` the gate SHALL be a re-assessment at named moments, one of harden, hand a
part to engineered realisation, or carry on.

#### Scenario: A named moment is reached
- **WHEN** a `low-code` repository reaches a named moment of its gate
- **THEN** the re-assessment is one of harden, hand a part to engineered realisation, or carry on

### Requirement: No prototype code enters engineered realisation undecided
Code written during discovery SHALL NOT enter engineered realisation without a recorded promotion
decision, and code in engineered realisation SHALL follow that realisation's rules in every style.

#### Scenario: Kept prototype code follows the engineered rules
- **WHEN** a promotion keeps part of a prototype
- **THEN** that part is held to the layers and the tests of engineered realisation from then on

### Requirement: A style gives the default assurance tier
Each style SHALL name its default assurance tier, and a repository whose tier is Critical SHALL take
the `engineered` style unless a decision id says otherwise.

#### Scenario: A Critical repository asks for a lighter style
- **WHEN** the tier questions give Critical and the style questions give `low-code`
- **THEN** the interview proposes `engineered` and names the decision id a lighter style would need

### Requirement: The style is recorded in one file and held by a check
The scaffold SHALL record the style in `development-style.toml` at the repository root, with one
entry per gate passed, SHALL never overwrite it, and SHALL install a check that `make check-all` runs
at every tier.

#### Scenario: A lighter style scaffolded
- **WHEN** a repository is scaffolded with `--style low-code`
- **THEN** the record holds `low-code` with one `setup` entry and `make check-all` runs the style check

#### Scenario: A re-run does not rewrite the record
- **WHEN** the scaffold runs again with `--force`
- **THEN** the record is unchanged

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
