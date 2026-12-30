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
part to engineered realisation, or carry on. The decision of a harden SHALL name the parts it covers and
the checks it adds; where it names no parts, the owner SHALL be asked once and the answer recorded in it.

#### Scenario: A named moment is reached
- **WHEN** a `low-code` repository reaches a named moment of its gate
- **THEN** the re-assessment is one of harden, hand a part to engineered realisation, or carry on

#### Scenario: A change outside the hardened parts
- **WHEN** the decision of a harden names stored data and a label on a page changes
- **THEN** the change goes through the change cycle and the end-to-end checks, without the added checks

### Requirement: The EPIC method does not run in a low-code repository
In a `low-code` repository `epic-planning` and `epic-delivery` SHALL say that they do not apply, start
no EPIC or stage and follow `development-style`, unless the repository's `AGENTS.md` records the
owner's decision to keep the EPIC method.

#### Scenario: An EPIC is asked for in a low-code repository
- **WHEN** a session loads `epic-planning` or `epic-delivery` in a `low-code` repository with no such decision, for a change on the platform
- **THEN** it names `platform-realisation` and starts no EPIC or stage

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
The scaffold SHALL record a style other than `engineered` in `skillery-conf.toml`
(`repository-settings`), with one entry per gate passed, SHALL never overwrite that file, and SHALL
install a check that `make check-all` runs at every tier. The check SHALL fail when `AGENTS.md`
names another style than the settings give, or exists and names none while the style is not
`engineered`.

#### Scenario: A lighter style scaffolded
- **WHEN** a repository is scaffolded with `--style low-code`
- **THEN** the settings hold `low-code` with one `setup` entry and `make check-all` runs the style check

#### Scenario: A re-run does not rewrite the record
- **WHEN** the scaffold runs again with `--force`
- **THEN** the settings file is unchanged

#### Scenario: A misnamed settings file
- **WHEN** a low-code repository's file is named `skillery_conf.toml` and `AGENTS.md` names `low-code`
- **THEN** the style check exits 1 with one line saying that `AGENTS.md` names `low-code` and the record holds `engineered`

#### Scenario: A promoted repository keeps its entries
- **WHEN** the settings hold a `setup` and a `promote` entry and no `style` line
- **THEN** the style check exits 0 and the style reads `engineered`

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

### Requirement: Engineered realisation starts from what is already recorded or told
After a promotion, the engineered phases SHALL start from what discovery recorded. Engineered
realisation SHALL NOT ask the person for what a record or the person has already answered, and a
recorded fact SHALL be cited, not written again.

#### Scenario: Shaping after a promotion
- **WHEN** a promoted project is shaped and a record or the person already answers what shaping would ask, such as a need named in discovery
- **THEN** the answer is taken from there and the person is not asked to tell it again

#### Scenario: The architecture page meets a recorded fact
- **WHEN** the architecture page is written and the purpose or what is out of scope is already recorded
- **THEN** the page points to the record and does not write the fact again

#### Scenario: A recorded no-go
- **WHEN** the work is shaped and something left out of it is already recorded
- **THEN** the shape cites the record and writes out only what is new

### Requirement: A waiting message asks only what is new and says what comes next
Discovery SHALL NOT ask the person for what they have already told or confirmed, and a message of
discovery or shaping that waits for the person SHALL say what comes next.

#### Scenario: A topic already told
- **WHEN** discovery sends its question round and the person has already told one of its topics
- **THEN** that topic is not asked and is shown as a claim to confirm

#### Scenario: A claim already confirmed
- **WHEN** discovery comes to the fate question and the person has confirmed a claim or accepted a screen
- **THEN** they are not asked about it again, and both promotion approvals are still asked

#### Scenario: A waiting message while shaping
- **WHEN** shaping waits for the person
- **THEN** the message says where the work stands, what comes next and the options

### Requirement: Architecture records are current after each delivered change
In a repository that keeps architecture records, each delivered change SHALL leave them claiming
nothing that is not built and missing nothing built that they cover.

#### Scenario: A delivered change
- **WHEN** a change that adds or removes something the records cover is delivered
- **THEN** the records say so once it is delivered

#### Scenario: A module with no record
- **WHEN** a change is delivered and a top-level module of the product has no record, even an empty one or the start command
- **THEN** the change adds its component record

#### Scenario: An interface with no specification
- **WHEN** a change is delivered and the product serves an HTTP interface that has no specification of its own
- **THEN** the records still hold that interface
