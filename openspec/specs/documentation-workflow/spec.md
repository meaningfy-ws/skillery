# documentation-workflow Specification

## Purpose
When manuals and architecture pages are written, by whom and through which phases: the docs stage
of an epic session, owned by `technical-writing`, run after acceptance and before archive (or on
demand), and validated by the cold reader.

## Requirements

### Requirement: The docs stage runs on its condition
The documentation workflow, owned by `technical-writing`, SHALL run as the last stage of an epic
session, after acceptance and before archive, when the EPIC changed a use case, the architecture,
installation or user-facing behaviour, and MAY run on demand. It SHALL end in one PR reviewed with
the appetite's review set (lean-delivery DEC-9).

#### Scenario: The docs stage after acceptance
- **WHEN** a LARGE EPIC that changed installation is accepted
- **THEN** the lead runs the docs stage before archiving, and it ends in one PR

### Requirement: Five phases
The workflow SHALL run inventory (the pages owed: missing, false, stale), write, verify (snippets
run, the project's docs gate), cold-read and publish, in its own workflow file in `technical-writing`.

#### Scenario: The band in a docs stage
- **WHEN** the lead loads `technical-writing` in the docs stage
- **THEN** the band shows inventory, write, verify, cold-read and publish

### Requirement: Architecture pages are recorded as built, never re-decided
The docs stage SHALL bring C4 views and the architecture index page up to date as built through
`architecture`'s method, copying none of it, and SHALL NOT change an ADR's status or take a new
decision; an as-built fact that contradicts an ADR SHALL go to the lead as a finding.

#### Scenario: As built contradicts an ADR
- **WHEN** the docs stage finds the code departs from an Accepted ADR
- **THEN** it reports a finding to the lead and leaves the ADR unchanged

### Requirement: The cold reader runs where a page changed
The cold reader SHALL run on every task-oriented page (how-to, tutorial, installation manual) the docs
stage writes, and on any how-to or tutorial page a build stage changed; explanation and reference
pages SHALL get the lightweight clarity check.

#### Scenario: A reference page
- **WHEN** the docs stage updates a reference page
- **THEN** it applies the lightweight clarity check and no cold reader

### Requirement: Vale runs in the verify phase and does not block
`technical-writing` SHALL name Vale as a step of the `verify` phase, run by the writer beside the
project's docs gate from the project's fetched `.quality/` folder, naming the check in one sentence
and pointing to its row of `quality/README.md`, which SHALL state the command, when it runs, that
it does not block and what it costs (design D-40). The rules enabled SHALL be those the developer
marked against Meaningfy's voice (design D-39). Its findings SHALL be reported in the PR
description.

#### Scenario: Vale finds a problem in a how-to page
- **WHEN** the writer runs the `verify` phase on a project that fetched `.quality/` and has Vale installed, and Vale reports a finding
- **THEN** the finding is listed in the PR description, and the PR is not held back by it

#### Scenario: A project without Vale
- **WHEN** a project has not fetched `.quality/`, or has no Vale installed
- **THEN** the `verify` phase runs the snippets and the docs gate as before, and the step is skipped with a one-line note in the PR description

### Requirement: The Vale step leaves phases and gates as they are
The workflow's phases and gates, and the project's docs gate command, SHALL stay as
they are (activity-test-profiles DEC-4, DEC-8; design D-12).

#### Scenario: Phases and gates after the Vale step
- **WHEN** Vale is a step of the `verify` phase
- **THEN** the workflow's phases and gates and the project's docs gate command are unchanged

### Requirement: The docs stage checks for stale, unproven and unsafe pages
`technical-writing` SHALL hold three checks in `references/docs-checks.md`, each tied to the
recorded failure it would have caught, and each phase of the workflow table that runs one SHALL
point to it. *Old wording*, at `inventory`: when a change alters a rule, a behaviour or a command,
the writer searches the docs and the bindings for the old wording, and every page that still
holds it is owed (failures F-documentation-2 to 6).

#### Scenario: A renamed command
- **WHEN** a change renames a make target and the writer runs `inventory`
- **THEN** `docs-owed.md` lists every page and binding that still names the old target

### Requirement: The docs stage checks for unproven and unsafe pages
Of its three checks, `technical-writing` SHALL also hold these two. *A planted bad page*, at `verify`: once per
project, and again when its docs gate changes, the writer runs the gate on a page holding a broken
link and a stale fact; a gate that passes it is reported in the PR description (F-documentation-1,
5). *The scrub*, at `publish`: the writer reads each changed public page for a client, host,
address, person or secret path and replaces it before the PR (F-documentation-7).

#### Scenario: A gate that passes a broken link
- **WHEN** the planted page's link points into an archived change and the project's docs gate passes it
- **THEN** the writer reports it in the PR description

#### Scenario: A client name on a public page
- **WHEN** a changed page in a public repository names a client project
- **THEN** the writer replaces the name before opening the PR

### Requirement: No gate is added for the docs checks
No gate SHALL be added for any of the three docs checks (activity-test-profiles DEC-2, DEC-8; design D-12, D-14, D-65).

#### Scenario: A docs check gets no gate
- **WHEN** a docs check is run
- **THEN** no gate has been added for it

### Requirement: A writer takes terms from the glossary
`technical-writing` SHALL tell the writer to read the project's glossary and existing docs for its
terms, and SHALL NOT name a memory file as a source (living-specification DEC-8).

#### Scenario: The writer looks for a term
- **WHEN** a writer starts a page and needs the project's terms
- **THEN** `technical-writing` sends it to the glossary and existing docs, and its text names no `MEMORY.md`
