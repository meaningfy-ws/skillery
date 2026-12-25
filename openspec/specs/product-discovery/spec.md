# product-discovery Specification

## Purpose
A business user's story becomes a live prototype on the model's example instances, held by three
gates, recorded as screen rows and handed to shaping as a seed.

## Requirements

### Requirement: The brainstorm writes nothing before the go
The `product-discovery` skill SHALL run the brainstorm with the question round, read-back and words
per role of `live-conversation`, citing it and restating none of them, and SHALL write the business
user's story, the use cases and the model with its example instances only after the user's explicit
go on the read-back (DEC-1).

#### Scenario: Nothing is written before the go
- **GIVEN** a brainstorm in which the user has not yet said go
- **WHEN** the change's folder is read
- **THEN** no file has been written or changed by the brainstorm

#### Scenario: The story lands after the go
- **WHEN** the user says go after the read-back
- **THEN** the story is written to the change's `inputs/` and read back to the user

#### Scenario: A go with a correction is not yet a go
- **WHEN** the user answers the read-back with a correction
- **THEN** only the corrected claim is confirmed again and nothing is written before the go

### Requirement: The prototype invents nothing
Each screen, field and action of the prototype SHALL trace to something the user said or approved
in the read-back; a gap SHALL be asked as a question, never filled by a guess (DEC-2).

#### Scenario: A gap becomes a question
- **GIVEN** a screen that needs a field the user has not mentioned
- **WHEN** the agent builds that screen
- **THEN** it asks the user about the field and does not add it unasked

### Requirement: One codebase, one interface per domain, two adapters
The skill's React template in its `assets/` SHALL give one React and TypeScript codebase in which each
domain has one TypeScript interface, an in-memory mock adapter and a live HTTP adapter; a build-time
switch SHALL pick one adapter, and both SHALL type-check against the interface (DEC-3). The switch
SHALL be generated from the domain folders, never hand-written, and a screen SHALL reach a domain only
through it, never by importing an adapter.

#### Scenario: A live build reads the live adapter
- **GIVEN** a prototype built in live mode and a backend that answers with its own rows
- **WHEN** a screen that lists them is opened
- **THEN** it shows the backend's rows and none of the mock rows

#### Scenario: A domain without a live adapter fails the type check
- **GIVEN** a domain folder that has an interface and a mock adapter only
- **WHEN** the strict type check runs
- **THEN** it fails and names the missing live adapter

#### Scenario: An operation that drops a parameter fails the type check
- **GIVEN** a live adapter whose operation ignores a parameter its interface declares
- **WHEN** the strict type check runs
- **THEN** it fails and names the live adapter's file

#### Scenario: A screen that imports an adapter fails lint
- **GIVEN** a screen that imports a domain's mock adapter directly
- **WHEN** the lint script runs
- **THEN** it fails and names that screen's file

#### Scenario: A mock adapter missing a field fails the type check
- **GIVEN** a mock adapter whose returned record lacks a field of its domain interface
- **WHEN** the strict type check runs
- **THEN** it fails and names the mock adapter's file

#### Scenario: A live adapter with a different signature fails the type check
- **GIVEN** a live adapter whose operation's signature differs from its interface
- **WHEN** the strict type check runs
- **THEN** it fails and names the live adapter's file

### Requirement: Mock data is the model's example instances
The prototype's mock data SHALL be the model's example instances, validated with `linkml-validate`
before conversion (JSON for React, `data.js` for a static mock) and prepared again after a model edit.
React's types SHALL come from `gen-typescript`, never by hand, and React SHALL load no other JSON.
The skill SHALL name the model's folder by citing its owner, never by a path (DEC-6).

#### Scenario: Hand-written JSON fails lint
- **GIVEN** a React prototype file that imports a JSON file the model step did not write, statically or
  dynamically
- **WHEN** the lint script runs
- **THEN** it fails and names the importing file

#### Scenario: A model edit shows in the running prototype
- **GIVEN** a prototype running on mock data
- **WHEN** an example instance is edited and the model step runs again
- **THEN** the open page shows the edited instance, a static page after a reload

#### Scenario: A failed preparation leaves no old data
- **GIVEN** data prepared earlier and an example instance that now breaks the model
- **WHEN** the mock data is prepared again
- **THEN** it fails and the earlier data is gone

#### Scenario: An instance that breaks the model is stopped before conversion
- **GIVEN** an example instance that breaks the model
- **WHEN** the mock data is prepared
- **THEN** validation fails, names the instance's file, and no data is written from it

### Requirement: The prototype lives in its own folder and leaves at exit
The prototype SHALL live in `prototype/` at the project root on the change's branch, and SHALL leave
it by the fate decision: deleted on discard or drop; on promotion deleted, or the part the technical
owner keeps named in the seed for a frontend EPIC (DEC-7).

#### Scenario: The prototype has one home
- **WHEN** a prototype is built for a change
- **THEN** its code is under `prototype/` at the project root on that change's branch

#### Scenario: A kept part is named
- **WHEN** a promotion keeps part of the prototype
- **THEN** the seed's fate decision names that part

### Requirement: Three gates guard the prototype code
The React prototype SHALL be guarded by its own scripts: a strict `tsc` type check, ESLint and
Playwright, with no `tiers.tsv` row; the skill SHALL cite `ui-testing` for Playwright craft. None of
the gates SHALL be passed by loosening `strict`, disabling a lint rule, skipping a test or typing a
value `any` (DEC-8). A static mock has no type check or lint; its browser test is its own
requirement.

#### Scenario: A lint violation fails lint
- **GIVEN** a React prototype file with a lint violation
- **WHEN** the lint script runs
- **THEN** it fails and names that file

#### Scenario: A disabled test fails lint
- **GIVEN** a Playwright test marked to be skipped or expected to fail
- **WHEN** the lint script runs
- **THEN** it fails and names the test's file

#### Scenario: A removed screen element fails Playwright
- **GIVEN** a screen element that the Playwright test expects has been removed
- **WHEN** the Playwright script runs on the mock build
- **THEN** it fails and names the test's file

#### Scenario: The clean template passes
- **WHEN** the three gates run on the clean template and on the clean fixture prototype
- **THEN** all three pass

### Requirement: Screens and UX decisions are records
The record schema in `quality/architecture-records/records.yaml` SHALL hold a screen kind: a
`screens.csv` table with ids `SC-<n>`, the common record fields and a relation `serves` to use cases,
which `check_records.py` checks and `render_records.py` renders. Each screen row SHALL cite at least
one use case id (`UC-W<n>`, `UC-B<n>.<m>`), not scenario ids; UX decisions SHALL be recorded as ADRs
(DEC-4, DEC-5).

#### Scenario: A screen citing an unknown use case is rejected
- **GIVEN** a screen row `SC-2` citing `UC-W9`, which no use case row carries
- **WHEN** `make check-records` runs
- **THEN** it fails and names the screens table's file and `SC-2`

#### Scenario: A screen citing a known use case passes
- **GIVEN** a screen row `SC-1` citing a use case id that a use case row carries
- **WHEN** `make check-records` runs
- **THEN** it reports no finding for `SC-1`

#### Scenario: A screen citing no use case is rejected
- **GIVEN** a screen row `SC-3` whose use case cell is empty
- **WHEN** `make check-records` runs
- **THEN** it fails and names the screens table's file and `SC-3`

#### Scenario: A screen renders as RDF
- **GIVEN** a screen row `SC-1` that passes the check and cites `UC-W1`
- **WHEN** `make records-rdf` runs
- **THEN** the Turtle holds one subject for `SC-1` with a triple to the IRI of `UC-W1`

### Requirement: A screen row's status follows approval and archive
A screen row SHALL be `draft` until a promotion at the fate decision and `planned` from then,
realised by the change that holds the seed and read by that user; approving the prototype alone
SHALL NOT change it. It SHALL become `present` at the archive of the change it names, and a change
that builds the screen SHALL NOT edit it.

#### Scenario: Approval makes the rows planned
- **GIVEN** two draft screen rows the user has read and agreed with
- **WHEN** the fate decision is promote, with both approvals
- **THEN** both are `planned`, with the change that holds the seed, the user's name and the date
- **AND** the record check reports no finding for them

#### Scenario: The archive makes a screen present
- **GIVEN** a planned screen row realised by a change that has just been archived
- **WHEN** the archive step for planned rows has run
- **THEN** the row is `present`

### Requirement: Architecture changes are logged and the page reading is asked
For each file it changes under `architecture/`, the skill SHALL write a line with a decision id and the file's
path to the change's `evidence/decisions-log.md`, for `readers.txt` also with the word `readers`. Where
the project records the reading of its architecture page, the skill SHALL ask the approving user to read
the page and SHALL record the reading only on their word.

#### Scenario: Each changed architecture file has its line
- **GIVEN** an approval that changed `screens.csv` and added the user to `readers.txt`
- **WHEN** the change's `evidence/decisions-log.md` is read
- **THEN** one line names a decision id and the full path of `screens.csv`
- **AND** another names a decision id, the full path of `readers.txt` and the word `readers`

#### Scenario: The page reading waits for the user
- **GIVEN** a project whose `Makefile` has the target `page-read`, and a user who approved the prototype
  but has not said that they read the architecture page
- **WHEN** the skill closes the approval
- **THEN** it asks the user to read the page and records no reading

### Requirement: A project without an architecture folder gets no records
In a project without an `architecture/` folder the skill SHALL create none and, on a promotion, SHALL
give the screens, each with its use case in words, and the UX decisions in the seed only, both headed
"no records at this tier".

#### Scenario: No architecture folder, no record
- **GIVEN** a Script-tier project without an `architecture/` folder
- **WHEN** the fate decision is promote, with both approvals
- **THEN** no `architecture/` folder is created
- **AND** the seed's screen and UX sections are filled in words, headed "no records at this tier"

### Requirement: A schema without a present table's class is a setup error
A schema that lacks the class of a table present SHALL be a setup error, exit 2.

#### Scenario: A schema older than the script is a setup error
- **GIVEN** a `screens.csv` and a schema without the screen class
- **WHEN** `make check-records` or `make records-rdf` runs
- **THEN** it exits 2 with one line that says to raise `QUALITY_VERSION`

### Requirement: An approved prototype becomes a seed
On a promotion the skill SHALL write `inputs/seeds/prototype.md`, which `epic-planning` reads,
holding: the approved story or its path; each screen with its `SC-` id and cited use case ids; the UX
decisions' `ADR-` ids; each domain interface with its operations.

#### Scenario: The seed holds every section
- **WHEN** the prototype is promoted
- **THEN** `inputs/seeds/prototype.md` exists and holds each of the listed sections

### Requirement: The seed also holds the model used, the gaps, the commit and the approval
On a promotion the skill SHALL write `inputs/seeds/prototype.md`, which `epic-planning` reads,
holding: the medium; the model classes and example instances used; each field the screens needed that
an imported model lacks, sent to the fit test (`skills/living-specification/SKILL.md#fit-test-and-ride-along`);
the prototype's commit and the pushed tag `prototype/<change id>` that keeps it; the fate decision
with its id, both approvals and the kept part; and the user's approval and date (DEC-10).

#### Scenario: The prototype commit outlives a squash merge
- **GIVEN** a promoted prototype whose pull request is merged by squash and whose branch is deleted
- **WHEN** someone looks up the commit that the seed names
- **THEN** the tag `prototype/<change id>` still leads to it

#### Scenario: A field the model lacks goes to the fit test
- **GIVEN** a model imported from another repository and a screen field that none of its classes carries
- **WHEN** the seed is written
- **THEN** the field is listed in the seed as sent to the fit test of `living-specification`

### Requirement: A wanted field is added only to the repository's own model
A model imported from another repository stays unchanged; a wanted field that a model of this
repository lacks, drafted or drafted onto, SHALL be added to that model with the user's quote, then
checked and shown in a new diagram.

#### Scenario: A repository's own model takes a wanted field
- **GIVEN** a model of this repository and a field the user wants on a screen that no model class carries
- **WHEN** the screen is built
- **THEN** the model gains the field with the user's quote, the draft trace check passes and the new diagram shows it
- **AND** the seed does not list it as sent to the fit test

### Requirement: The discovery is merged before shaping
The seed and the records SHALL be merged before the change has a `proposal.md`; a change that has one
SHALL NOT be used for a new discovery.

#### Scenario: Discovery is merged before shaping
- **GIVEN** a promoted prototype whose rows and seed are on the change's branch
- **WHEN** the user asks to shape the EPIC
- **THEN** the branch is merged first, without a `proposal.md`, and shaping starts on a new branch

### Requirement: The stack lives in one reference
The skill SHALL state each medium's stack in one file of its `references/`, not in its body: React
(with Vite, and components from the shadcn MCP server as an option, not a rule) in one, static pages
in another; the skill and its assets SHALL hold nothing project-specific and no design tokens,
palettes or component library of their own (DEC-11, No-gos).

#### Scenario: The body leaves the stack to its reference
- **WHEN** the skill's `SKILL.md` is read
- **THEN** it points to the stack references and does not itself state a stack

### Requirement: The UX designer role uses the skill
The UX designer row of `epic-delivery`'s `references/team-and-briefs.md` SHALL name
`product-discovery` in place of "the design skills", limited to the prototype loop on an approved seed,
with each gap, a new screen included, returned to the lead as a question and nothing written under
`architecture/`; no new agent SHALL be added, and the main session
runs the skill otherwise (DEC-12).

#### Scenario: The role names an existing skill
- **WHEN** the UX designer row of `team-and-briefs.md` is read
- **THEN** it names `product-discovery` and not "the design skills"

### Requirement: The session ends in the fate decision
Once the user has approved the screens and records, the skill SHALL ask for the fate decision, one of
discard the prototype, promote what was approved, or drop the idea, and SHALL record it with a
decision id. It SHALL promote only with the business user's approval of the content and the technical
owner's approval of the promotion, and SHALL set screen rows to `planned` only on a promotion.

#### Scenario: Discard
- **WHEN** the fate decision is discard
- **THEN** `prototype/` is deleted, the story stays, and no seed is written

#### Scenario: One approval is not a promotion
- **WHEN** the business user approves the content and the technical owner has not approved
- **THEN** no seed is written and no row becomes `planned`

### Requirement: Discovery is one session with one question round
The story, use cases, model and screens phases SHALL run as one session led by `product-discovery`:
one message holding every question about the story, the use cases and the model, then one read-back
of all three with the list of screens and the open items.

#### Scenario: One round before the first screen
- **WHEN** a person brainstorms a feature in a project with no model
- **THEN** one message asks about the story, the use cases and the model, one read-back confirms them,
  and the next message that waits for the person shows the first screen

#### Scenario: An unanswered question stays open
- **GIVEN** a round in which the person did not say what a rejected request looks like
- **WHEN** the read-back is given
- **THEN** that item is listed as open and is asked at the screen that needs it

#### Scenario: What is already recorded is not asked again
- **GIVEN** a project that already holds a model with example instances and a use case for the feature
- **WHEN** the round is asked
- **THEN** it asks only what they do not answer, and the read-back names the records it will use

### Requirement: The go writes the records without further questions
On the go the skill SHALL first write the confirmed read-back to the change's story file, then the
other records. Between the go and the first screen it SHALL ask nothing, except about a confirmed
claim that cannot be recorded as stated.

#### Scenario: Two confirmed values cannot both be recorded
- **GIVEN** a go on example values that contradict each other once written as instances
- **WHEN** the model check fails
- **THEN** the skill asks about that claim only and changes no other confirmed claim

### Requirement: An open item is never filled by a guess
An open item SHALL be asked at the screen that needs it, or inside the read-back when it leaves no
screen buildable.

#### Scenario: Nothing can be built yet
- **GIVEN** answers from which no screen can be listed
- **WHEN** the read-back is given
- **THEN** it asks only what the first screen needs

### Requirement: The one session writes the same records and passes the same checks
The session SHALL write each record in the form of its owning skill and SHALL pass the same checks:
the story; each use case's text and row; the model and example instances, the competency questions
with their agreed answers and the domain person's review; the screen rows; the UX decisions; the
three gates; the record check.

#### Scenario: A finished session leaves every record
- **WHEN** a session in a project with an `architecture/` folder reaches the approval
- **THEN** each record listed above exists and the record check reports no finding

### Requirement: Screens are shown and corrected one at a time
The skill SHALL show one screen, take the person's corrections and acceptance, and only then show the
next. A correction that proves a recorded claim wrong SHALL update that record in the same turn and
say which, with no new question round.

#### Scenario: One screen per turn
- **GIVEN** a confirmed list of three screens
- **WHEN** the first is ready
- **THEN** only that screen is shown for correction, as screen 1 of 3

#### Scenario: A screen correction reaches its record
- **WHEN** the person says on a screen that a step of the use case is wrong
- **THEN** the use case is updated in that turn and the message says so

### Requirement: Each pause says where the session stands
Every message of the session that waits for the person SHALL say where the session stands, what comes
next and the options the person has.

#### Scenario: Status at a screen
- **WHEN** the second of three screens is shown
- **THEN** the message says screen 2 of 3, what follows it, and that they may correct it, accept it or stop

#### Scenario: A resumed session
- **GIVEN** a session stopped after the first screen was accepted and its row written
- **WHEN** it is resumed
- **THEN** the first message says what is recorded, what comes next and the options, and asks no
  answered question again

### Requirement: Discovery offers two screen media
Before the first screen of a prototype the `product-discovery` skill SHALL ask which medium to use,
static pages or React, naming what each needs and recommending static unless the screens must run
against a real backend or the code is to be kept. `prototype/` SHALL hold one medium; a change of
medium SHALL be confirmed and SHALL keep the story, the screen rows and the example instances. After
each screen the skill SHALL say what was done, what comes next and the choices.

#### Scenario: The medium is asked, not assumed
- **GIVEN** a user who has named no medium
- **WHEN** the one question round is asked
- **THEN** both media are offered with a recommendation and nothing is installed before the answer

#### Scenario: A change of medium is confirmed
- **GIVEN** a static prototype
- **WHEN** the user asks for the screens against a real backend
- **THEN** the skill asks before it replaces `prototype/`, and the screen rows keep their ids

### Requirement: A static mock opens from disk
The static template SHALL be plain HTML and JavaScript that needs no package, build step or server
to open and loads nothing from another host. It SHALL show model data as text, never as markup, and
SHALL say that the model step must run when its data is missing.

#### Scenario: Data is shown from disk
- **GIVEN** a static prototype whose model step has run
- **WHEN** `index.html` is opened as a file
- **THEN** it shows the model's example instances

#### Scenario: Data not yet prepared
- **WHEN** the page is opened before the model step
- **THEN** it says that the model step must run

### Requirement: A static prototype has its own browser test
Each static prototype SHALL have a Playwright test of its own, with one test per screen that reads
the expected values from the prepared data, and a check that no data row shows when the data is
empty. Its packages SHALL be installed after the first screen has been seen, and the skill SHALL say
what it installs. A screen SHALL NOT be called ready or promoted while the test fails or has not run,
and no test SHALL be skipped to pass.

#### Scenario: A typed row fails the test
- **GIVEN** a static screen with a row typed into `app.js`
- **WHEN** the browser test runs
- **THEN** it fails and names the test

#### Scenario: A broken earlier screen fails the test
- **GIVEN** two static screens with their tests
- **WHEN** a change to the second removes content of the first and the test runs
- **THEN** it fails and names the first screen's test

#### Scenario: A test that cannot run is reported
- **GIVEN** a machine without Node
- **WHEN** the first static screen is shown
- **THEN** the skill says the screen is untested and what is needed

### Requirement: The static model step writes one file
In static mode the model step SHALL validate the instances as for the React prototype and write them
to `data.js` only; it SHALL change no other file, SHALL refuse another target name, and after a
failure SHALL leave no `data.js`.

#### Scenario: A broken instance leaves no data
- **GIVEN** an earlier `data.js` and an instance that now breaks the model
- **WHEN** the static model step runs
- **THEN** it fails, names the instance's file, and `data.js` is gone while its neighbours stay

#### Scenario: Another target is refused
- **WHEN** the static model step is given `index.html` as its target
- **THEN** it exits 2 and no file changes

### Requirement: The narrative is drafted into requirements and a model
The skill `product-discovery` SHALL draft, from the user's story, use cases, architecture drivers and
a model with example instances without asking the user to define terms one by one, and SHALL show the
draft in the read-back, before the go: terms in plain words, example records, the needs heard and a
diagram of the model. Nothing is written to the repository before the go.

#### Scenario: The draft is shown in the read-back
- **WHEN** the story and the round's answers have been drafted
- **THEN** the user reads terms, example records, needs heard and a diagram, with no LinkML, and the change's folder is still unchanged

#### Scenario: A need the story does not state is asked
- **WHEN** the story says nothing about who may see the data
- **THEN** no driver is written for it and the question goes into the session's question round

#### Scenario: A project without an architecture folder
- **WHEN** the go is given in a repository with no `architecture/` folder
- **THEN** no record row is written and the model stays inside `prototype/`

#### Scenario: The person knows where they are
- **WHEN** the draft is shown
- **THEN** the message says that it is unreviewed, what comes next and the options

### Requirement: The person corrects a diagram of the model
The diagram SHALL be generated from the model at every showing, never drawn or edited by hand, and a
correction SHALL change the model, pass the check and be shown in a new diagram.

#### Scenario: A correction at the read-back
- **WHEN** the person says that each request also has a due date
- **THEN** the model gains it, the check passes and the new diagram shows it, with only that claim confirmed again

#### Scenario: A removal reaches the diagram
- **WHEN** the person says that a thing in the diagram does not exist
- **THEN** the model loses it and the new diagram no longer shows it

#### Scenario: A screen correction changes the model
- **WHEN** a correction on a screen changes the model
- **THEN** that message shows the new diagram and asks no new question round

### Requirement: No drafted model element lacks the user's words
Every class, attribute, slot, enumeration and value the draft adds, except an identifier, SHALL carry
a `source` annotation quoting words the user typed, and the check SHALL fail otherwise.

#### Scenario: An invented field fails the check
- **WHEN** the draft holds an attribute with no `source`, or a quote that the user did not type
- **THEN** the check names the element and exits 1

#### Scenario: An existing model is left alone
- **WHEN** the project already had a model before the draft
- **THEN** only the elements added since then need a `source`

### Requirement: The drafted model stays a draft until the technical owner reviews it
At a promotion the technical owner SHALL review the drafted model's definitions before approving, and
the seed SHALL name the reviewer and the date.

#### Scenario: A promotion without the review
- **WHEN** the technical owner has not reviewed the drafted model
- **THEN** nothing is promoted
