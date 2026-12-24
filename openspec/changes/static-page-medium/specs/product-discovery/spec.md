## ADDED Requirements

### Requirement: Discovery offers two screen media
Before the first screen of a prototype the `product-discovery` skill SHALL ask which medium to use,
static pages or React, naming what each needs and recommending static unless the screens must run
against a real backend or the code is to be kept. `prototype/` SHALL hold one medium; a change of
medium SHALL be confirmed and SHALL keep the story, the screen rows and the example instances. After
each screen the skill SHALL say what was done, what comes next and the choices.

#### Scenario: The medium is asked, not assumed
- **GIVEN** a user who has said go and has named no medium
- **WHEN** the screens are about to start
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

## MODIFIED Requirements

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

### Requirement: The stack lives in one reference
The skill SHALL state each medium's stack in one file of its `references/`, not in its body: React
(with Vite, and components from the shadcn MCP server as an option, not a rule) in one, static pages
in another; the skill and its assets SHALL hold nothing project-specific and no design tokens,
palettes or component library of their own (DEC-11, No-gos).

#### Scenario: The body leaves the stack to its reference
- **WHEN** the skill's `SKILL.md` is read
- **THEN** it points to the stack references and does not itself state a stack

### Requirement: The seed also holds the model used, the gaps, the commit and the approval
On a promotion the skill SHALL write `inputs/seeds/prototype.md`, which `epic-planning` reads,
holding: the medium; the model classes and example instances used; each field the screens needed that
the model lacks, sent to the fit test (`skills/living-specification/SKILL.md#fit-test-and-ride-along`);
the prototype's commit; the fate decision with its id, both approvals and the kept part; and the
user's approval and date (DEC-10).

#### Scenario: A field the model lacks goes to the fit test
- **GIVEN** a screen field that no model class carries
- **WHEN** the seed is written
- **THEN** the field is listed in the seed as sent to the fit test of `living-specification`
