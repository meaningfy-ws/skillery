# workflow-definitions Specification

## Purpose
How the workflows navigator follows are defined: data files that name phases, owning skills, expected skills, gates and variants, shipped by the skill that owns each process and overridable per repository. Archived from the `navigator` change (2026-11-09).

## Requirements

### Requirement: Workflows are data that cite their owning skills
A workflow file SHALL list phases, the owning skill of each phase, the skills expected to run, the
gates and, where it applies, the review set per appetite, naming skills and agents only by name; it
SHALL NOT restate rule text a skill owns (DEC-1); the review set of the build-tier file is owned by
that file itself. Every skill or agent a default workflow file names SHALL exist in
the catalogue or appear in the `skills:` list of a `dependencies.yaml` entry, checked by
`make validate` (DEC-14).

#### Scenario: A default file names a skill that does not exist
- **WHEN** a default workflow file names `epic-deliverie`
- **THEN** `make validate` fails, naming the file and the unknown name

### Requirement: Default workflow files live in their host skills
The nine default workflow files SHALL live in one host skill each, among them: epic-shaping in
`epic-planning`, epic-delivery (with the brownfield variant) in `epic-delivery`, architecting in `architecture`, modelling in
`conceptual-modelling`, release in `meaningfy-release`, DevOps (with interactive intervention,
incident, check-up and unattended variants) in `infrastructure-operations`, sales in
`sales-operations`.

#### Scenario: Looking up the DevOps workflow
- **WHEN** a contributor looks for the DevOps phases the navigator uses
- **THEN** `infrastructure-operations` points to its workflow file, which names `service-reliability` for incidents and unattended operations

#### Scenario: Looking up the shaping workflow
- **WHEN** a contributor looks for the shaping phases the navigator uses
- **THEN** `epic-planning` points to its workflow file, and `epic-delivery`'s file no longer holds them

#### Scenario: Looking up the modelling workflow
- **WHEN** a contributor looks for the modelling phases the navigator uses
- **THEN** `conceptual-modelling` points to its workflow file, and `architecture`'s file no longer holds them

### Requirement: Host skills point to their workflow files
The nine default workflow files SHALL live in one host skill each, also: documentation in `technical-writing` (DEC-13, DEC-8; lean-delivery DEC-9), and
contract in `contract-practice` (named-workers-and-legal D-10). Each host skill SHALL point to its
file. A skill that hosts a workflow is an activity skill; any other skill is a know-how skill
(named-workers-and-legal DEC-3).

#### Scenario: Looking up the documentation workflow
- **WHEN** a contributor looks for the docs-stage phases the navigator uses
- **THEN** `technical-writing` points to its workflow file, whose phases are inventory, write, verify, cold-read and publish

#### Scenario: Looking up the contract workflow
- **WHEN** a contributor looks for the contract phases the navigator uses
- **THEN** `contract-practice` points to its workflow file, whose phases are intake, draft, align,
  review, negotiate, sign and harvest, and which declares no gates

### Requirement: Repo workflow files override
A repository SHALL be able to add or override workflows with files in its own docs. A repo file with
a default's name SHALL replace that default; a repo file that extends a default SHALL replace only
the fields it gives; a malformed repo file SHALL be reported with its path and first error, never
silently ignored, and the default SHALL stay in force.

#### Scenario: A repo override
- **WHEN** a repo has its own `build-tier` workflow file
- **THEN** navigator uses it instead of the default

#### Scenario: A malformed repo file
- **WHEN** a repo workflow file is not valid
- **THEN** the navigator reports a warning naming the file and the error, and the default of that name is used

### Requirement: Work shaping, architecture, modelling and release have workflows
Each process SHALL have a default workflow file in its owning skill, with the phases the owner named
(DEC-1..DEC-5), among them: `epic-shaping` (explore, variants, decide, propose, design, revise) in
`epic-planning`; `epic-delivery` (ready, apply, accept, archive) in
`epic-delivery`; architecting (drivers, use cases, C4, decide, domain) in
`architecture`; modelling (elicit, model, generate, validate) in `conceptual-modelling`.

#### Scenario: A shaping session sees only shaping
- **WHEN** a session loads `epic-planning` and the change has no tasks yet
- **THEN** the navigator reports the six epic-shaping phases and none of ready, apply, accept or archive

#### Scenario: A delivery session on an unstarted PLAN does not ask for the clarity check again
- **WHEN** a fresh session opens on a change with a PLAN and no task ticked, and loads `epic-delivery`
- **THEN** the phase is placed in `ready`, then enters `apply` with no clarity warning, because the PLAN arrives gated

### Requirement: The release process has a default workflow
Each process SHALL have a default workflow file in its owning skill, with the phases the owner named (DEC-1..DEC-5), also:
release (branch, bump, validate, merge, publish, back-merge) in `meaningfy-release`.

#### Scenario: Looking up the release workflow
- **WHEN** a contributor looks for the release phases the navigator uses
- **THEN** the default workflow file in `meaningfy-release` lists branch, bump, validate, merge, publish and back-merge

### Requirement: Modelling owns the domain phase
Architecting's `domain` phase SHALL be owned by `conceptual-modelling`, so
**Next step** hands the session over to modelling (DEC-3). `verify` is replaced by `accept`
(lean-delivery DEC-13).

#### Scenario: Architecture hands over to modelling
- **WHEN** an architecture session reaches the `domain` phase and the person presses **Next step**
- **THEN** `conceptual-modelling` runs, and the navigator reports the modelling workflow from `elicit`

### Requirement: Release work always runs the release workflow
Release work SHALL always run the release workflow: the release commands
its workflow file lists (creating a `release/` or `hotfix/` branch, `gh release create`, pushing a
version tag) SHALL activate it whether or not `meaningfy-release` was loaded, and the navigator SHALL ask
for the skill while it is not (navigator-follows-the-work DEC-5, Q-19).

#### Scenario: Release commands start a release
- **WHEN** a session creates a `release/1.0.0` branch, runs `gh release create v1.0.0` or pushes a `v1.0.0` tag without loading `meaningfy-release`
- **THEN** the release workflow activates and the navigator warns that `meaningfy-release` is not loaded

#### Scenario: A local tag is not a release
- **WHEN** a session runs `git tag v1.0.0` without pushing it, or deletes a tag
- **THEN** the release workflow does not activate

#### Scenario: Ordinary work does not start a release
- **WHEN** a session tags a commit or pushes a `release/` branch without loading `meaningfy-release`
- **THEN** the release workflow does not activate

### Requirement: A passed file gate advances the phase
A file gate that a written file matches SHALL advance the phase the way a passed command gate does:
into the phase after the gate's phase, when that phase has no `enter`, never backwards, and never
selecting a workflow or ending a variant (DEC-6). No other engine change SHALL be needed for these
workflows.

#### Scenario: Writing the first ADR
- **WHEN** an architecture session in the `c4` phase writes `docs/adr/ADR-0001-storage.md`
- **THEN** the phase moves to `decide`, with the `adr` gate passed

#### Scenario: Editing an old use case
- **WHEN** an architecture session in `decide` edits `docs/use-cases/use-case-catalogue.adoc`
- **THEN** the phase stays `decide`

### Requirement: Every default workflow has one lead worker
Each default workflow file SHALL have exactly one lead worker: an agent whose primary skill is the
workflow's `owner` and whose type is `lead`, or `scheduled` with a human session among its inputs.
The lead worker SHALL be named in the workflow's `activate.agents`. A `lead` agent's primary skill
SHALL host a default workflow. `make validate` SHALL check both and name the file and the agents
on failure (named-workers-and-legal DEC-11, D-3, D-4).

#### Scenario: The release workflow and its lead
- **WHEN** the validator reads `release.workflow.json` (owner `meaningfy-release`)
- **THEN** it finds exactly one lead worker, `release-manager`, named in `activate.agents`

#### Scenario: A workflow with no lead worker
- **WHEN** a default workflow's owner is the primary skill of no `lead` agent and of no `scheduled`
  agent that offers a human session
- **THEN** `make validate` fails, naming the workflow file

#### Scenario: Two lead workers
- **WHEN** two `lead` agents have the same workflow-hosting primary skill
- **THEN** `make validate` fails, naming the file and both agents

#### Scenario: A scheduled agent leads sales
- **WHEN** the validator reads `sales.workflow.json`
- **THEN** `sales-agent` (scheduled, offers a human session, primary `sales-operations`) is its lead
  worker and no error is reported

#### Scenario: A lead with a know-how primary skill
- **WHEN** a `lead` agent's primary skill hosts no workflow
- **THEN** `make validate` fails, naming the agent

### Requirement: Repository events move the epic-delivery phase
The epic-delivery phase SHALL move on what happens to the followed change: all tasks ticked enters
`accept`; the followed branch's pull request merged, or the change folder moved into `archive/`,
enters `archive`. When the followed change becomes another change, the phase SHALL be placed from
the new change's files, with no leave or enter warnings, and the old change's gates and warnings
SHALL leave the view (navigator-follows-the-work DEC-5, DEC-6).

#### Scenario: A merged pull request
- **WHEN** the session runs `gh pr merge` and the followed branch's pull request is then merged
- **THEN** the phase is `archive`

#### Scenario: An archived change
- **WHEN** the followed change's folder is moved into `openspec/changes/archive/` on the followed branch
- **THEN** the navigator still follows that change and the phase is `archive`

#### Scenario: Moving to the next change
- **WHEN** the lead moves from a merged change to a worktree whose branch names `release-pipeline`, with 2 of 5 tasks ticked
- **THEN** the navigator follows `release-pipeline` in `apply`, reports none of the previous change's gates or warnings, and raises no leave or enter warning

### Requirement: A lead session shows its workflow
Every default workflow that names a lead worker SHALL activate when a session's first act is
loading that lead's primary skill (named-workers D-15; navigator-follows-the-work DEC-14, #188).

#### Scenario: A lead session
- **WHEN** a session runs a lead worker that owns a default workflow and the lead loads its primary skill
- **THEN** the navigator reports that workflow and a phase of it (the phase the workflow opens in, D-27)

### Requirement: Every workflow phase declares how it succeeds and fails
Each phase of a default workflow file SHALL carry `criteria` with two non-empty one-line strings,
`succeeds` and `fails`, naming the evidence; `make validate` SHALL fail on a default phase without
them. In a repository's override file `criteria` SHALL be optional, and the navigator SHALL accept
it and reject only a malformed value (test-strategy DEC-10, design D-5).

#### Scenario: A default phase without criteria
- **WHEN** the `decide` phase of `epic-shaping.workflow.json` has no `criteria`
- **THEN** `make validate` fails, naming the file and the phase

#### Scenario: A repository file without criteria
- **WHEN** a repository's own workflow file has phases without `criteria`
- **THEN** the navigator loads it with no error

#### Scenario: Malformed criteria in a repository file
- **WHEN** a repository's workflow file has `"criteria": {"succeeds": ""}`
- **THEN** the navigator reports the file and the phase as a schema error

### Requirement: State is derived, never written by the model
The command hooks SHALL derive the workflow state (phase, gates, mode, accepted deviations) from the
session's main transcript, the repository's files, the stored check results and the log of the
person's prompts, through the same signal reducer as the in-app module. The model SHALL have no
command that sets it.

#### Scenario: The cache is lost mid-session
- **WHEN** `test-driven-development` was loaded in phase `apply`, the cache file is then deleted and the model commits
- **THEN** the engine replays the whole transcript, the skill still counts, and the commit is allowed

### Requirement: The derived state is replayed
One transcript entry MAY give several signals, each with its own id. A cache of the replay SHALL be only a speed-up:
a missing, corrupt or foreign cache SHALL cause a full replay. A
half-written last entry SHALL be read at the next call.

#### Scenario: A corrupt cache
- **WHEN** the cache file does not parse, or records a size larger than the transcript
- **THEN** the engine ignores it and replays the whole transcript

### Requirement: Full and incremental replay agree
With the same repository reads, a full and an incremental replay SHALL give the same state; a full replay after later reads SHALL add no denial. An
unknown entry SHALL be skipped, never raise an error (design D-2, INV-3).

#### Scenario: Replay in parts
- **WHEN** a transcript is replayed in two parts split at any byte, and then replayed whole, with the same repository reads
- **THEN** both results are the same state, with no signal counted twice

#### Scenario: An unknown entry
- **WHEN** the transcript holds an entry of a kind the engine does not know
- **THEN** the entry is skipped and the replay continues

### Requirement: A gate passes on a result
A workflow file SHALL be able to declare a gate of kind `check` with `run` (the command), `inline`
(default false) and `timeout` (the kill limit in seconds, default 900).

#### Scenario: A typed command passes nothing
- **WHEN** the model runs `make validate` or `echo make validate`, whatever its exit
- **THEN** the `validated` gate does not pass, because only its runner records a result

### Requirement: A gate names the actions it guards
A `check` or `file` gate SHALL
be able to carry `guards`, a list of the actions it guards: ship, merge, publish, archive.
`workflowError` SHALL reject a `check` gate without a non-empty `run` and an unknown action. A gate
that guards an action SHALL be a `check` gate or a `file` gate.

#### Scenario: A malformed check gate
- **WHEN** a workflow file declares `{"kind": "check", "run": ""}`
- **THEN** `workflowError` reports the file, the phase and the gate

### Requirement: A check gate reads the result of a tree
A `check` gate SHALL be `ok` at a tree
when its result for that tree has exit 0, `fail` when that result has another exit, and `open` when
there is none. The tree SHALL be the git tree of the tracked content, so a check that ran before a
commit counts after a commit of exactly that content, and any later change makes it stale.

#### Scenario: A result for another tree
- **WHEN** `validated` passed at tree K and a tracked file is then edited and committed as tree L
- **THEN** the gate is `open` at L, and a guarded action that needs it is denied until the check runs again

#### Scenario: A check before the commit
- **WHEN** `full-gates` passes on uncommitted tracked changes and exactly those changes are then committed
- **THEN** the gate is `ok` at the new commit

#### Scenario: A failing result
- **WHEN** the stored result for the tree has exit code 2
- **THEN** the gate is `fail` and the denial names the exit code

### Requirement: Hand-over notes and file gates
The tree SHALL leave out `openspec/changes/*/handover.md`, so a hand-over note committed after the check keeps
the result. A `file` gate that guards an action SHALL pass when the file exists and is not empty, in any session.

#### Scenario: A hand-over note after the check
- **WHEN** `full-gates` passed at a commit and the next commit changes only `openspec/changes/release-pipeline/handover.md`
- **THEN** the gate is still `ok` at the new commit, and the merge is allowed

#### Scenario: A new session
- **WHEN** `evidence/acceptance.md` was written before `/clear` and the model then archives the change
- **THEN** the `acceptance` gate passes, because the file exists

### Requirement: Command gates only record and advance
A gate of kind `command` SHALL only record an event and advance the phase; it SHALL guard nothing and
SHALL match only the start of a shell segment outside quotes. A `check` gate that turns `ok` SHALL
advance the phase as a passed command gate does. The `criteria` text SHALL stay as the human-readable
statement of the gate (design D-3, D-5, DEC-7).

#### Scenario: A check moves the phase
- **WHEN** the release workflow is in phase `validate` and `validated` turns `ok`
- **THEN** the phase moves to `merge`

### Requirement: A check runs by its runner, within a time budget
The gate runner (`gate.mjs <workflow>/<gate>`) SHALL accept nothing but the name of a declared gate,
SHALL run that gate's `run` at the repository root, SHALL pass its output and exit code through, and
SHALL write the result by rename to the engine's store inside the git folder, under the workflow, the
gate and the tree.

#### Scenario: The runner accepts only a gate name
- **WHEN** the runner is called with a name that no resolved workflow declares
- **THEN** it runs nothing and writes no result

#### Scenario: The runner is killed during the write
- **WHEN** the runner is killed after writing its temporary file and before the rename
- **THEN** no result is recorded for that tree and an earlier one stays in force

### Requirement: The result store is shared
The store SHALL be the same for the runner, the hooks and every worktree. The
runner SHALL list untracked files, which the tree does not cover. A check that changes tracked files
SHALL be recorded as a failure `tree changed`, and one over its `timeout` as a failure `timeout`.

#### Scenario: A check that changes files
- **WHEN** `make generate-models` exits 0 and changed a tracked file
- **THEN** the result is the failure `tree changed`, and the check passes when run again after the commit

#### Scenario: A check times out
- **WHEN** a check runs longer than its `timeout`
- **THEN** the result is stored with exit `timeout` and the gate is `fail`

### Requirement: Inline gates run live
A gate marked `inline` SHALL be run live by the hook at each guarded action, for 10 seconds at most,
and never read from a stored result; any other check SHALL never run inside a hook, and the denial
SHALL name the runner command.

#### Scenario: An inline check reads remote state
- **WHEN** pull request 412 was approved, the approval is then dismissed, and the model runs `gh pr merge 412`
- **THEN** the hook reads the review decision again and denies the merge

#### Scenario: A long check is not run inline
- **WHEN** a guarded action needs a `check` gate that is not `inline` and has no result for the tree
- **THEN** the action is denied, and the reason names the full runner command

### Requirement: Placeholders in gate commands are filled safely
`{change}` and `{pr}` in a `run` or a `glob` SHALL be filled from the
followed change and the action's pull request, only with a safe name; one that cannot be filled SHALL
leave the gate `open` (design D-3, error matrix).

#### Scenario: A placeholder that cannot be filled
- **WHEN** `{change}` cannot be filled
- **THEN** the gate stays `open`

### Requirement: A phase can limit the tools of the model
A phase SHALL be able to carry `deny`, a list of rules `{"tools": [...], "paths": [...], "except":
[...]}`, validated by `workflowError`.

#### Scenario: A malformed rule
- **WHEN** a workflow file gives `deny` a rule with no `tools`
- **THEN** `workflowError` reports the file and the phase

### Requirement: Strict mode denies what a phase rule matches
In strict mode the engine SHALL deny a tool call that matches a
rule of the current phase, for paths inside the repository only, and SHALL give the phase and the
rule as the reason. All six phases of `epic-shaping` SHALL allow `Edit`, `Write` and `NotebookEdit`
only under `openspec/**` and `docs/**`; no other default workflow SHALL carry a `deny` rule in this
change.

#### Scenario: A file outside the repository
- **WHEN** an `epic-shaping` session writes a file in a temporary folder outside the repository
- **THEN** the call is allowed

#### Scenario: A source edit while shaping
- **WHEN** an `epic-shaping` session in a phase that carries the rule calls `Write` on `mods/navigator/lib/state.ts`
- **THEN** the call is denied, naming the phase and the rule

#### Scenario: A change file while shaping
- **WHEN** the same session calls `Write` on `openspec/changes/x/design.md`
- **THEN** the call is allowed

#### Scenario: Loose mode
- **WHEN** the same source edit is attempted in loose mode
- **THEN** the call is allowed

### Requirement: A re-gate does not restart shaping
Loading the clarity gate or the change-update skill SHALL NOT activate `epic-shaping` while
the followed change has a ticked task (design D-9).

#### Scenario: A re-gate during delivery
- **WHEN** 3 of 8 tasks are ticked, the lead loads `clarity-gate` and then edits a source file
- **THEN** the workflow stays `epic-delivery` and the edit is allowed

### Requirement: A repository opts out of strict mode in its workflow file
Every repository SHALL be strict by default. A repository SHALL be loose only when one of its own
workflow files declares `"mode": "loose"`, and the person's session switch SHALL override both for
the session; a default workflow file SHALL NOT declare a mode (DEC-3, DEC-5). A mode SHALL be read
only from a valid file: a malformed repository file SHALL NOT make the repository loose, and its
mode SHALL stay strict.

#### Scenario: A default file declares a mode
- **WHEN** a default workflow file declares mode loose or mode strict
- **THEN** `make validate` fails, naming the file

#### Scenario: A repository opts out
- **WHEN** a repository's own valid workflow file declares `"mode": "loose"`
- **THEN** the repository is loose and a commit that strict mode would block runs with a warning

#### Scenario: A repository with no mode
- **WHEN** a repository's workflow files declare no mode
- **THEN** the repository is strict

#### Scenario: A malformed file never loosens
- **WHEN** a repository's own workflow file is malformed and the text names `"mode": "loose"`
- **THEN** the file is reported with its path and first error, and the repository stays strict

### Requirement: The workflow schema is defined once in core
The shape of a workflow file SHALL be defined by one JSON Schema written in YAML,
`skills/guardrails/assets/schemas/workflow.schema.yaml`, and checked with the `jsonschema` package. `make validate` SHALL fail when a default
workflow file or a repository override in `docs/navigator/` does not validate against it (DEC-2,
DEC-11).

#### Scenario: A default file with an unknown key
- **WHEN** a default workflow file has a phase key the schema does not declare
- **THEN** `make validate` fails, naming the file, the JSON path and `SY-2`

### Requirement: The navigator validator is pinned to the schema
The navigator validator SHALL give the same verdict as the schema on every shape case of
`tests/fixtures/workflow-schema-cases.json`, and its accepted keys and enums SHALL equal those of
`tests/fixtures/workflow-schema-keys.json`, which SHALL equal the schema's. Rules the schema cannot state (lens groups, gate references, regular expressions, globs)
SHALL stay the navigator's (DEC-2).

#### Scenario: Schema and navigator drift apart
- **WHEN** the schema gains a phase key that the navigator validator does not accept
- **THEN** the pin test fails, naming the key

#### Scenario: An override with gates but no extends
- **WHEN** a repository override is `{name, gates}`, without `extends`
- **THEN** the schema and the navigator both reject it (DEC-21)

#### Scenario: A full repository workflow without extends
- **WHEN** a repository file defines a whole new workflow (`name`, `title`, `owner`, `activate`,
  `phases`) with no `extends`
- **THEN** the schema and the navigator both accept it

### Requirement: Every workflow phase states its iteration contract
Every phase of a default workflow file SHALL state `loads`, `proponent`, `opponent` and
`next`, and no `model`: it is the one of the `proponent` role; its goal and done condition SHALL be its
`criteria.succeeds`. A `next` trigger SHALL be one
of `continue`, `developer`, `merge`, `ci`, `schedule`, `webhook` or `none` (DEC-3 to DEC-8, DEC-13).

#### Scenario: A phase without an opponent
- **WHEN** the lint runs on a default workflow file in which one phase names no opponent
- **THEN** the lint reports the file, the phase and `SK-5`, as a note while the check is advisory
  and as a failure once it is blocking

### Requirement: Every workflow reference resolves
Each `loads` entry SHALL name a skill or a file inside one; `proponent` and an opponent role SHALL
be roles of `role-inventory.json`; each `next` phase SHALL exist; a `none_yet` opponent SHALL name
a change folder or an epic id of `openspec/roadmap.yaml` (DEC-3, DEC-5, DEC-20).

#### Scenario: A role that does not exist
- **WHEN** a phase's opponent names the role `tester`, which `role-inventory.json` does not hold
- **THEN** the lint reports the file, the phase, the reference and `SK-4`

### Requirement: A phase loads only what its bundle installs
A `loads` skill SHALL sit in the bundle of the workflow's owning skill, in `meaningfy-core`, in a
bundle that bundle requires, or be an external of `dependencies.yaml` whose `bundle`, if any, is
one of those, so installing the bundle installs what its phases load (SK-4, DEC-19).

#### Scenario: A phase loads a skill of a bundle not required
- **WHEN** a phase of `sales.workflow.json` loads `cosmic-python` (`meaningfy-building`) and
  `meaningfy-sales` does not require `meaningfy-building`
- **THEN** the lint reports the file, the phase, the skill, its bundle and `SK-4`

### Requirement: Repository overrides need not carry the phase contract
In a repository override the keys of the phase contract and `decisions` SHALL be optional, and the
navigator SHALL check only their shape (DEC-6).

#### Scenario: A repository override without the new keys
- **WHEN** a repository's own workflow file has phases with no `loads`, `next` or `opponent`
- **THEN** the navigator loads it with no error

### Requirement: Every workflow states its decision policy
Every default workflow file SHALL carry `decisions.escalate`, a non-empty list of what waits for the
owner (scope change, breaking change to a public interface, and the workflow's irreversible steps);
everything else is decided by recommendation and recorded (R1, DEC-9).

#### Scenario: A workflow without a decision policy
- **WHEN** a default workflow file has no `decisions`
- **THEN** the lint reports the file and `SK-6`

### Requirement: Identical review entries are written once
A review entry MAY be `{"same_as": "<appetite>"}`; the navigator SHALL expand it to a copy of the
named full entry after any `extends` merge and before validation, so every reader sees one full
entry per appetite. An alias that names another alias or an entry absent from the file's resulting
`reviews` SHALL be an error (DEC-10).

#### Scenario: VERY LARGE reuses LARGE
- **WHEN** `epic-delivery.workflow.json` has `"VERY LARGE": {"same_as": "LARGE"}`
- **THEN** the navigator's review set for a VERY LARGE change equals the LARGE entry, and the six
  appetites stay listed

#### Scenario: An alias of an alias
- **WHEN** `"HUGE": {"same_as": "VERY LARGE"}` and `VERY LARGE` is itself an alias
- **THEN** the navigator reports the file and `reviews.HUGE` as an error and keeps the default

#### Scenario: An override aliases an entry it does not carry
- **WHEN** a repository override sets `"reviews": {"VERY LARGE": {"same_as": "LARGE"}}` with no
  `LARGE` of its own
- **THEN** the navigator reports the file and `reviews.VERY LARGE` as an error, because the shallow
  merge replaces the whole `reviews` object, and keeps the default

### Requirement: Every phase of the five default workflows names a real opponent
Each phase of the five default workflows SHALL name an `opponent` that is a `role` of
`role-inventory.json` or a `human`, never `none_yet` (DEC-6, DEC-11); the five are `release`,
`documentation`, `devops`, `architecting` and `modelling`. A phase whose output a later read of the same workflow sees SHALL name that read's opponent, and each of
these workflows SHALL add at most one new agent read to a run (DEC-6, DEC-13).

#### Scenario: A placeholder is left
- **WHEN** the data test reads `release.workflow.json` and the phase `bump` names
  `{"none_yet": "phase-opponents"}`
- **THEN** the test fails, naming the file and the phase

### Requirement: A phase read is placed by its owning skill
A default workflow whose phases, other than documentation's `cold-read`, name `cold-reader` SHALL
have, in its owning skill's `SKILL.md`, exactly one line that places the read at the exit of one of
those phases (DEC-13, DEC-15).

#### Scenario: A phase covered by a later read
- **WHEN** the data test reads `documentation.workflow.json`, whose `inventory` and `write` name
  `{"role": "cold-reader"}`
- **THEN** it passes only if `skills/technical-writing/SKILL.md` holds one line placing the read at
  the exit of `write`

#### Scenario: A paper opponent
- **WHEN** `modelling.workflow.json` names `{"role": "cold-reader"}` for `model` and `generate` and
  `skills/conceptual-modelling/SKILL.md` places no read
- **THEN** the data test fails, naming the workflow and the missing line

### Requirement: An opponent is fresh and read-only
In every default workflow, a phase's opponent role SHALL differ from its proponent role, and the
role's `tools.allow` in `role-inventory.json` SHALL exist and hold no `Edit`, `Write` or
`NotebookEdit` (R2, DEC-8).

#### Scenario: The proponent opposes itself
- **WHEN** a phase with proponent `lead` names `{"role": "lead"}` as its opponent
- **THEN** the data test fails, naming the file, the phase and the role

#### Scenario: An opponent that can write
- **WHEN** a phase names `{"role": "builder"}` as its opponent
- **THEN** the data test fails, naming the role and the write tool it holds

### Requirement: The release and documentation criteria name their recorded failures
The `fails` line of release `bump` SHALL also name a changelog line that states a behaviour the
release's merged changes do not have, or that another line of its section contradicts (FC-2). The
`fails` line of documentation `write` SHALL also name a page listed in `evidence/docs-owed.md` that
still states the behaviour the change replaced (FC-3, DEC-12).

#### Scenario: A false highlight fails the bump
- **WHEN** a release's changelog section says delivery runs one session per EPIC while its merged
  changes and another line say one session per stage
- **THEN** the `bump` phase's own `fails` line names that defect

#### Scenario: A stale passage in a listed page fails the write
- **WHEN** `docs-owed.md` lists a page as updated and the page still says a stage merge offers no
  fresh session after the change made it offer one
- **THEN** the `write` phase's own `fails` line names that defect

### Requirement: The file gates fit the scaffold
In a scaffolded project the architecting gate `drivers` SHALL pass on a write of the drivers table, the
gate `c4` on a write of the architecture page, and the modelling gate `examples` on a write of an
instance file in the model's folder. A write of another record table SHALL pass none of the three.

#### Scenario: The drivers table
- **WHEN** an architecture session in phase `drivers` writes
  `architecture/modules/architecture/examples/drivers.csv`
- **THEN** the phase becomes `use-cases`

#### Scenario: A record table is no model example
- **WHEN** a modelling session in phase `generate` writes
  `architecture/modules/architecture/examples/drivers.csv`
- **THEN** the phase stays `generate`
