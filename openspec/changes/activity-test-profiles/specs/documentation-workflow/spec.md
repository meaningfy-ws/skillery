<!-- CONDITIONAL (design D-14): each requirement holds only if stage 1's decision table says
     `fill` for its check. A check that ends `accept` has its requirement deleted in stage 1's PR;
     a scenario that no longer fits the recorded failure is rewritten and signed off there. -->

## ADDED Requirements

### Requirement: Vale runs in the verify phase and does not block
`technical-writing` SHALL name Vale as a step of the `verify` phase, run by the writer beside the
project's docs gate from the project's fetched `.quality/` folder, naming the check in one sentence
and pointing to its row of `quality/README.md`, which SHALL state the command, when it runs, that
it does not block and what it costs (design D-40). The rules enabled SHALL be those the developer
marked against Meaningfy's voice (design D-39). Its findings SHALL be reported in the PR
description. The workflow's phases and gates, and the project's docs gate command, SHALL stay as
they are (activity-test-profiles DEC-4, DEC-8; design D-12).

#### Scenario: Vale finds a problem in a how-to page
- **WHEN** the writer runs the `verify` phase on a project that fetched `.quality/` and has Vale installed, and Vale reports a finding
- **THEN** the finding is listed in the PR description, and the PR is not held back by it

#### Scenario: A project without Vale
- **WHEN** a project has not fetched `.quality/`, or has no Vale installed
- **THEN** the `verify` phase runs the snippets and the docs gate as before, and the step is skipped with a one-line note in the PR description

### Requirement: The docs stage checks for stale, unproven and unsafe pages
`technical-writing` SHALL hold three checks in `references/docs-checks.md`, each tied to the
recorded failure it would have caught, and each phase of the workflow table that runs one SHALL
point to it. *Old wording*, at `inventory`: when a change alters a rule, a behaviour or a command,
the writer searches the docs and the bindings for the old wording, and every page that still
holds it is owed (failures F-documentation-2 to 6). *A planted bad page*, at `verify`: once per
project, and again when its docs gate changes, the writer runs the gate on a page holding a broken
link and a stale fact; a gate that passes it is reported in the PR description (F-documentation-1,
5). *The scrub*, at `publish`: the writer reads each changed public page for a client, host,
address, person or secret path and replaces it before the PR (F-documentation-7). No gate SHALL
be added for any of them (activity-test-profiles DEC-2, DEC-8; design D-12, D-14, D-65).

#### Scenario: A renamed command
- **WHEN** a change renames a make target and the writer runs `inventory`
- **THEN** `docs-owed.md` lists every page and binding that still names the old target

#### Scenario: A gate that passes a broken link
- **WHEN** the planted page's link points into an archived change and the project's docs gate passes it
- **THEN** the writer reports it in the PR description

#### Scenario: A client name on a public page
- **WHEN** a changed page in a public repository names a client project
- **THEN** the writer replaces the name before opening the PR
