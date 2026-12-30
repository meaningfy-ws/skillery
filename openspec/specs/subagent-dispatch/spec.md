# subagent-dispatch Specification

## Purpose
How a coordinating agent uses subagents as cheaply as the work allows: it spawns
one only when it pays, starts it fresh from a brief, picks the agent and model, takes back the base
report, and has finished work checked by a second, fresh subagent.

## Requirements

### Requirement: The coordinator decides whether a subagent pays
Before dispatching a subagent, the coordinating agent SHALL judge whether the work is independent and
parallel, would flood its own context with reads, or needs an unanchored second read; it SHALL do the
work inline when it is a lookup of a few calls, a step that depends on another in sequence, or a
parallel task that would touch the same files as another (DEC-2). The judgement SHALL count the
setup cost each spawn pays, multiplied by the fan-out.

#### Scenario: A short lookup is not delegated
- **WHEN** the answer needs reading one known file and one search
- **THEN** the coordinator does it inline and spawns no subagent

#### Scenario: Parallel tasks that share files are serialised
- **WHEN** two ready tasks would both edit the same file
- **THEN** the coordinator runs them one after the other, not as parallel subagents

### Requirement: A subagent starts fresh from a brief
A subagent SHALL start from a written brief, not from a copy of the coordinator's conversation; a copy
(a fork, where the CLI offers one) SHALL be used only for a short task whose need is nuance from the
conversation that would cost more to write down (DEC-1), and its prompt SHALL state that need on a line
`fork-reason:`.

#### Scenario: A fork states its reason
- **WHEN** the lead forks itself for a short task
- **THEN** the fork's prompt holds a `fork-reason:` line that names the nuance the fork needs

### Requirement: A brief states what the subagent needs
The brief SHALL state the goal and why, the
inputs as paths rather than pasted content, what is already decided or ruled out — including
decisions made only in conversation — the scope and no-gos, and the report expected; where a written
artifact already holds the context, the brief SHALL point to it.

#### Scenario: A decision taken only in chat reaches the subagent
- **WHEN** the owner decided in conversation that a file is out of scope, and the task file does not
  say so
- **THEN** the brief states that decision

#### Scenario: Context already written down is pointed to
- **WHEN** the task, its design and its scenarios are in files
- **THEN** the brief names their paths and does not paste their content

### Requirement: A catalogue agent preloads one skill
A catalogue agent SHALL preload
one skill its role needs under `skills:` in its definition: builder `cosmic-python`, reviewer
`meaningfy-code-review`, verifier `stage-check`. This sentence applies in this change to the
delivery workers (`implementer`, `code-reviewer`, `verifier`); the other catalogue workers follow
once their floors are measured.

#### Scenario: The implementer's definition
- **WHEN** `agents/implementer.md` is read
- **THEN** `skills:` lists `cosmic-python`; when 1.4 selected the no-Skill variant, `tools:` holds no `Skill`; when 1.4 selected exact names, `tools:` holds no `mcp__serena__*` and the six Serena essentials and `ast-grep.find_code` are named one by one

### Requirement: The measured variant decides how an agent names its tools
Whether the agent lists the `Skill` tool, and whether its MCP tools are named exactly or by wildcard, SHALL follow the variant task 1.4 selects,
the one measured under 40 k tokens at start (D-3).

#### Scenario: The variant is applied
- **WHEN** task 1.4 has selected a variant
- **THEN** the agent's `Skill` tool and the naming of its MCP tools follow that variant

### Requirement: Exact-name agents name their tools one by one
When the exact-name variant is selected, builder and fixer SHALL name the six Serena essentials `serena.get_symbols_overview`, `find_symbol`,
`find_referencing_symbols`, `replace_symbol_body`, `insert_after_symbol`, `get_diagnostics_for_file` and
`ast-grep.find_code`;
reviewers the Serena read tools and `get_diagnostics_for_file` only. For every subagent, GitNexus tools SHALL be on the lead only. `ToolSearch` stays
for the rare tool outside the list.

#### Scenario: A reviewer's tool list
- **WHEN** the exact-name variant is selected and a reviewer's definition is read
- **THEN** it names the Serena read tools and `get_diagnostics_for_file` only, and no GitNexus tool

### Requirement: A read-only verifier checks finished work
A read-only catalogue agent `verifier` (Read, Grep, Glob, Bash; role `verifier`; `stage-check` preloaded), the agent `checker` renamed, SHALL check finished work;
this rename takes effect in stage 3 of `stage-sessions` (tasks 3.1 to 3.5), and until then the
agent `checker` runs the verifier's procedure (DEC-7, D-12).

#### Scenario: The checker is read-only
- **WHEN** (stage 3) a `verifier` agent (the renamed `checker`) is dispatched on a finished task
- **THEN** it has Read, Grep, Glob and Bash only, preloads `stage-check` and edits no file

### Requirement: Builder and fixer briefs use the builder card
Builder and fixer briefs SHALL
use the builder card
`epic-delivery/assets/templates/builder-brief.md` (at most 2 KB: task, design anchor, scenario
file, gate command, worktree path, rules, report shape), cite `cosmic-python` principles by id, and
carry Serena's six essential tool names; a subagent SHALL NOT call `initial_instructions`.

#### Scenario: A fixer brief
- **WHEN** the lead briefs a fixer for finding F-3
- **THEN** the brief follows the builder card, cites `PR-SRP` by id rather than the catalogue, names Serena's six essentials, and the fixer calls no `initial_instructions`

### Requirement: The task definition bounds a run
No budget or turn limit SHALL be imposed, and no stop rule beyond the card's one stop line (no new
passing test after `fixer_max_red_runs` gate runs in a row); the task definition bounds the run
(DEC-3, DEC-5, DEC-13, D-3, D-15; `agent-runtime` D-10; `role-rules` DEC-7).

#### Scenario: A long run
- **WHEN** a builder's run is long and its gate runs keep adding passing tests
- **THEN** no budget or turn limit stops it

### Requirement: The subagent's agent and model are the cheapest that fit
The coordinator SHALL use a catalogue agent when one fits the task (DEC-7).

#### Scenario: A mechanical search runs on a cheaper model
- **WHEN** the task is to list every file that mentions a term
- **THEN** the coordinator dispatches an `explorer` and passes the model the inventory gives that role

### Requirement: The role inventory states each role's model once
The model and, where one is set, the effort per role SHALL be stated once, in `skills/guardrails/assets/role-inventory.json`, for the
roles `lead`, `planner`, `builder`, `fixer`, `reviewer-single`, `reviewer-merged`, `checker`,
`cold-reader`, `explorer`, `attack`, `gate-run-1`, `gap-check`, `spec-delta`,
`watch`, `proposal` and `sales`; the last two serve the agents of the plugin `meaningfy-sales`
(marketplace `vaultsmith`).

#### Scenario: A role's model is looked up
- **WHEN** the model of the role `watch` is looked up
- **THEN** it is found in `skills/guardrails/assets/role-inventory.json`

### Requirement: The role inventory puts each role on a model size
The model and, where one is set, the effort per role SHALL be stated once, in `skills/guardrails/assets/role-inventory.json`.
The roles that plan, lead, review or attack SHALL stand on the large model: `planner`, `lead`, `reviewer-single`, `reviewer-merged`,
`verifier`, `cold-reader`, `attacker`, `gate-reader` and `gap-check`. Every other role with a model SHALL stand on the mid model.
`make lint` SHALL fail when a role takes a model that the inventory's `models` does not list (rule P-0022).

#### Scenario: The team lead's model
- **WHEN** `agents/team-lead.md` declares `metadata.role: lead`
- **THEN** its `model:` is the large model the inventory names for `lead`, as is the one of `agents/epic-planner.md` for `planner`

#### Scenario: A role takes another model
- **WHEN** the inventory puts the role `explorer` on a model that the schemas accept and `models` does not list
- **THEN** `make lint` fails naming the role, that model and the models listed

### Requirement: Stage 3 spawns the opponent and verifier roles by name
(stage 3) In stage 3 of `stage-sessions` (tasks 3.1 to 3.5) the roles `attacker` (agent `plan-attacker`: Read, Grep, Glob), `gate-reader` (agent `gate-runner`: Read, Grep, Glob, Skill) and `verifier` (agent `verifier`: Read, Grep, Glob, Bash) SHALL be spawned by name:
`verifier` replaces the role `checker`, `attacker`
replaces the role `attack` and `gate-reader` replaces the role `gate-run-1` (DEC-7, D-12).

#### Scenario: An opponent is spawned by name (stage 3)
- **WHEN** the planner dispatches the plan attack and the lead dispatches gate run 1
- **THEN** they spawn `plan-attacker` and `gate-runner` by name, each on its role's model, with no general-purpose subagent

### Requirement: An agent's model and effort match its role
The effort SHALL be `low` for checker (from
stage 3 verifier) and watch and `medium` for builder and fixer. Every catalogue agent SHALL declare
`metadata.role`, and its `model:` and `effort:` SHALL equal the inventory's for that role; `make lint`
SHALL fail on a mismatch.

#### Scenario: The implementer's model
- **WHEN** `agents/implementer.md` declares `metadata.role: builder`
- **THEN** its `model:` is the mid model the inventory names for `builder`, and its `effort:` is `medium`

#### Scenario: A mismatch is caught
- **WHEN** (stage 3) an agent with role `verifier` declares the mid model
- **THEN** `make lint` fails naming the agent, the role and the inventory's model

### Requirement: A spawn passes the model its role asks for
A spawn of an agent whose row asks for a model SHALL pass it, and the brief of
an agent that takes another role than its own row's SHALL start with a line `role: <id>` and pass that
role's model.

#### Scenario: A reviewer takes the merged pass
- **WHEN** the lead spawns a `code-reviewer` for one merged review pass
- **THEN** the brief starts with `role: reviewer-merged` and the spawn passes the large model

### Requirement: Workflows and briefs name roles, not models
Workflow definitions and briefs SHALL name roles, not models; `model_rank` stays
for the "one model up" rule. The owner MAY override a model for a session (DEC-5, DEC-6, DEC-15,
D-2; lead-economy DEC-2).

#### Scenario: A workflow names a role
- **WHEN** (stage 3) the epic-delivery workflow file states who runs the review, the check and the tests
- **THEN** it names the roles it declares (reviewer maps to `reviewer-single`, its `checker` key to `verifier`, tester to `builder`) and no model, and the workflow validator binds the `roles.matrix` keys to declared roles

### Requirement: Every subagent returns the base report, extended per purpose
Every subagent SHALL return a report with: status (`done`, `partly done`, `blocked` or `failed`); the
answer; evidence as pointers (paths, lines, commands), not pasted content; what it did not check;
open questions; side effects; recommendations for actions it was not allowed to take.

#### Scenario: A blocked implementer says so
- **WHEN** an implementing subagent cannot make a test pass without changing the plan
- **THEN** it returns status `blocked`, what it tried, and the question for the coordinator

### Requirement: A report adds the fields of its purpose
A report SHALL
add the fields of its purpose (exploring, researching, implementing, authoring, reviewing, verifying,
test-running) as listed in the `guardrails` reference, with one exception: the adversarial reader
SHALL add the reviewing fields without their verdict, as the requirement *The adversarial reader
has one brief* says.

#### Scenario: The adversarial reader's report holds no verdict
- **WHEN** an adversarial reader reports on a draft
- **THEN** its report holds the base fields and its findings, and no verdict

### Requirement: Material too long for the report goes to a file
Material too long for the report SHALL go to a
file, and the report SHALL carry its path and a summary (DEC-4). A report longer than the
report-length key of the guardrails data file is oversized.

#### Scenario: A long crawl returns a pointer
- **WHEN** a research subagent gathers more findings than fit in its report
- **THEN** it writes them to a file and returns the path, a summary and the base fields

#### Scenario: An oversized report is flagged
- **WHEN** a subagent's report runs past the report-length key
- **THEN** navigator shows an oversized-report warning naming the subagent

### Requirement: The work is checked by a second pair of eyes
The coordinator SHALL use a subagent's report to decide what to do next, and SHALL NOT treat it as
proof the work is right. When a coherent unit of work is complete, the coordinator SHALL have it
checked by a fresh subagent that did not do it, against the task's spec and intention, good practice,
known anti-patterns and the other quality concerns that apply; the checker SHALL return the base
report extended for verifying (DEC-5).

#### Scenario: Authored work is checked before it is accepted
- **WHEN** an authoring subagent reports `done` on a skill
- **THEN** a different, fresh subagent checks the skill against its task and the standard before the
  coordinator accepts it

#### Scenario: Checks are not run after every step
- **WHEN** a unit of work is still half done
- **THEN** no checker is dispatched yet

### Requirement: The coordinator meets the discipline at session start
The discipline SHALL live in the `guardrails` skill, name no particular agent, and hold on
Claude Code (DEC-8, DEC-11). The repository's `AGENTS.md` and the `AGENTS.md` template of
`project-setup` SHALL each mandate it in one line.

#### Scenario: A project set up from the template carries the mandate
- **WHEN** `project-setup` renders a new project's `AGENTS.md`
- **THEN** it contains the line that points subagent dispatch to `guardrails`

### Requirement: Dispatch and hygiene thresholds are data
The thresholds that make the subagent and session-hygiene rules checkable SHALL be stated once, as
data, in `skills/guardrails/assets/session-thresholds.json`, among them: `fresh_offer_min_tokens` (90000),
`compact_offer_tokens` (100000) and `context_warn_tokens` (250000) in absolute tokens, with the
`*_percent` keys kept as the fallback when the CLI reports no token count.

#### Scenario: A tool reads a threshold
- **WHEN** navigator decides whether to offer a compaction
- **THEN** it reads `compact_offer_tokens` from the guardrails data file and holds no number of its own

### Requirement: The data file also holds the time, length, count and order thresholds
The thresholds that make the subagent and session-hygiene rules checkable SHALL also be stated once, as data, in `skills/guardrails/assets/session-thresholds.json`:
the idle time that makes
a free reset, the longest base report, the most tool calls a spawn may make and still count as a
lookup, the order of models from cheapest, and which events make a safe point, a task boundary and
a free idle reset.

#### Scenario: A lookup limit is read
- **WHEN** a tool needs the most tool calls a spawn may make and still count as a lookup
- **THEN** it reads it from `session-thresholds.json`

### Requirement: Thresholds are read in tokens and held in one file
The navigator SHALL read `usage.context.tokens` first, the percent second, and
SHALL print the number it used. `guardrails` session hygiene SHALL name each key and point to the
file; no other file SHALL hold the numbers (D-1; lead-economy DEC-3).

#### Scenario: A compaction offer in tokens
- **WHEN** the CLI reports a main-thread context of 110000 tokens
- **THEN** navigator offers a compaction at the next safe point, printing 110000 against `compact_offer_tokens`

#### Scenario: No token count
- **WHEN** the CLI reports no `usage.context.tokens`
- **THEN** navigator falls back to the percent key and its warning says that it did

#### Scenario: One file holds the numbers
- **WHEN** a contributor searches the skills for `100000`
- **THEN** it occurs in `session-thresholds.json` only

### Requirement: An implementing report is verifiable
An implementing subagent's report SHALL name, for each gate run, the command, the exit code, the
test counts (passed, failed, skipped) and the duration, and SHALL list the narrow checks it ran
(lean-delivery DEC-4).

#### Scenario: A gate run in a report
- **WHEN** a builder ran the project's task gate before reporting
- **THEN** its report names the command, exit code, counts and duration of that run

### Requirement: Long commands are awaited without polling
A command that fits the tool's timeout SHALL run in the foreground; a longer one SHALL run once in the
background, and an agent with nothing else to do SHALL end its turn, since the completion notice wakes
it. A sleep loop or a `tail` loop SHALL NOT be used.

#### Scenario: A long command runs in the background
- **WHEN** a command does not fit the tool's timeout
- **THEN** it runs in the background, the agent does other work or ends its turn, and the completion notice wakes it

### Requirement: A hook denies sleep loops and waits built from tail
A hook shipped in the bundle every Meaningfy session installs SHALL deny sleep loops and the
waits built from `tail` that the `test-control` spec names, and nothing else,
SHALL allow a single sleep and any other blocking wait,
SHALL fail open on its own error, and its message SHALL offer the foreground first
(lean-delivery DEC-12; delivery-economy DEC-5). The message for a sleep loop SHALL name the
replacement for what the loop waits for: a job, GitHub or a server that is starting.

#### Scenario: A polling loop is denied
- **WHEN** an agent runs a shell loop that sleeps until a CI run completes
- **THEN** the hook denies it with a message that names the blocking `gh` commands

#### Scenario: A loop that waits for a server
- **WHEN** an agent runs `until curl -sf <url>; do sleep 1; done`
- **THEN** the hook denies it with a message that names one retrying `curl` command

#### Scenario: A loop that waits for a database or another port
- **WHEN** an agent runs `until nc -z localhost 5432; do sleep 1; done`
- **THEN** the hook denies it with a message that names a container healthcheck and `docker compose up -d --wait`

#### Scenario: A blocking wait is allowed
- **WHEN** an agent runs one blocking command that waits for CI checks
- **THEN** the hook allows it

### Requirement: The coordinator batches its reads
The coordinator SHALL read several known files in one call, and reading that would cross more than
a few files SHALL go to an exploring subagent. `guardrails` SHALL state this once, as "batch the
reads", and `epic-delivery` SHALL cite it (DEC-7, D-8).

#### Scenario: Several known files
- **WHEN** the coordinator needs five files it already knows
- **THEN** it reads them in one call

#### Scenario: Wide reading
- **WHEN** an answer needs reading across many unknown files
- **THEN** the coordinator dispatches an exploring subagent and takes the conclusion back

### Requirement: The adversarial reader has one brief
`guardrails` SHALL hold, in `references/adversarial-reader.md`, the one brief of the adversarial
reader, a fresh subagent.

#### Scenario: The brief is looked up
- **WHEN** an agent needs the brief of the adversarial reader
- **THEN** it finds it in `guardrails`, in `references/adversarial-reader.md`

### Requirement: The reader's brief states every part a brief asks for
The brief SHALL state every part the requirement *A brief states what
the subagent needs* asks for, among them: the goal and why (to read the draft in a role and try to break it,
so the author can fix it before the recipient reads it, with one line about who receives the
piece); and the draft as a path.

#### Scenario: The goal and the draft are read
- **WHEN** the brief of an adversarial reader is read
- **THEN** it states the goal and why, and names the draft as a path

### Requirement: The reader's brief also states what is decided, the no-gos and the report
The brief SHALL state every part the requirement *A brief states what the subagent needs* asks for, also:
what is already decided (the criteria and the Review profile they
were stated from, the attack list its owning skill supplies, and, at a second read, the points
already open with the owner, or "none"); the no-gos (no rewrite, no proposed wording, no verdict);
and the report expected.

#### Scenario: A second read
- **WHEN** a contract draft is read a second time and a finding of the first read was handed to the owner as an open point
- **THEN** the brief lists that criterion as open, with the owner, and the reader does not raise it again

#### Scenario: The no-gos are read
- **WHEN** the brief of an adversarial reader is read
- **THEN** it rules out a rewrite, proposed wording and a verdict, and states the report expected

### Requirement: The reader's brief names its tools from guardrails
The brief SHALL also name the tools the reader may use, taken from the
table of recommended tools per activity in `guardrails` (the rows *Read a file or a range* and
*Search text*; for code or a repository, the rows for reading code as well; design D-35), and the
reference SHALL NOT define a tool list of its own (DEC-12, revised 2026-11-15; design D-28).

#### Scenario: A reader of an offer
- **WHEN** an agent briefs the reader of an offer
- **THEN** the brief names the tools the table of `guardrails` gives for reading prose, and no other

### Requirement: The reader's brief carries no dossier
What was decided about the piece reaches the reader as criteria and open points: the brief SHALL carry
no dossier, no thread and none of the author's reasoning.

#### Scenario: The author has a dossier
- **WHEN** the author briefs the reader and holds a dossier and a thread on the piece
- **THEN** the brief carries the criteria and open points, and neither the dossier nor the thread

### Requirement: The reader returns an assessment, not a verdict
The reader SHALL return an assessment,
not a verdict: the base report plus the reviewing fields without their verdict, with its findings
in order of weight, each naming the criterion it bears on and quoting the draft, and then the
criteria it has no finding on. It SHALL NOT give a verdict, a pass, a fail or a score, and SHALL
NOT rewrite the draft or propose wording; the author revises and the owner judges.

#### Scenario: A finding carries its quotation
- **WHEN** the reader sees that an offer goes against the criterion "every priced deliverable is in scope"
- **THEN** its report holds a finding that names that criterion and quotes the lines of the offer that show it

#### Scenario: No verdict
- **WHEN** the reader has read a contract draft and has findings on two of four criteria
- **THEN** its report lists the two findings and the two criteria without a finding, and holds no pass, fail, score or approval

#### Scenario: The reader is asked to improve the text
- **WHEN** the reader has a finding on a draft
- **THEN** its report holds no rewritten passage, and the author revises

### Requirement: A finding outside the criteria is a proposed criterion
What it notices that matches no criterion SHALL be returned as a proposed criterion under *Open questions*, not as
a finding against a criterion.

#### Scenario: A finding outside the criteria
- **WHEN** the reader notices a weak opening that no criterion covers
- **THEN** it returns it as a proposed criterion under *Open questions*, and attaches it to no criterion

### Requirement: No other file copies the reader's brief
No other skill or agent file SHALL copy the brief
(generic-task-test-profiles DEC-2, DEC-5, DEC-11; economy-rules DEC-10).

#### Scenario: The brief is copied elsewhere
- **WHEN** a file under `skills/` or `agents/`, other than `guardrails`' reference, holds the brief's line "Do not rewrite and do not propose wording"
- **THEN** `make validate` fails, naming the file

### Requirement: The reader runs on what leaves the company
The same reference SHALL state, once, when the profile applies. A piece leaves the company when
someone outside Meaningfy will read it and it is one of four kinds: an offer or proposal, a
contract, a public post, or a client message (a sales message to a partner included). Other
text that is read outside Meaningfy (public documentation, a README, a changelog, release notes)
SHALL NOT fall under this requirement.

#### Scenario: A changelog line
- **WHEN** an agent writes a changelog line or a page of public documentation
- **THEN** no criteria and no adversarial reader are required by this requirement

### Requirement: A piece that leaves the company is read before hand-over
For such a piece the author SHALL take the criteria from the
owning skill's Review profile, adapted to the piece, and draft without waiting for a confirmation;
the reader SHALL run before the piece is handed over, and the criteria SHALL go to the owner with
the draft and the reader's report.

#### Scenario: An offer
- **WHEN** an agent with the plugin `meaningfy-sales` is asked to write an offer for a client
- **THEN** it states the criteria from `proposal-writing`'s Review profile, drafts at once, and hands the owner the offer with the criteria and the sceptical-buyer reader's report

#### Scenario: A draft for internal review
- **WHEN** an offer is drafted for a colleague to comment on, and is not yet to be sent
- **THEN** the reader is not mandatory until the offer is about to go to the client

### Requirement: Internal pieces, single profiles and reader roles
For an internal piece the agent SHALL state the criteria and the
reader SHALL run only on request. One piece SHALL get one profile: a piece that states scope or
price is an offer, whatever its form. A profile MAY name several reader roles; each role SHALL be
read by its own fresh reader in one batch.

#### Scenario: A profile with two roles
- **WHEN** a profile names two reader roles
- **THEN** two fresh readers read the draft in one batch, each in its role, and both reports go to the author

### Requirement: An unattended run starts the reader and sends nothing
An unattended run SHALL start the reader as an attended
session does and SHALL NOT send.

#### Scenario: An unattended run
- **WHEN** a scheduled run drafts a follow-up to a client
- **THEN** the run starts the busy-recipient reader, keeps its report with the draft, and sends nothing

#### Scenario: Several drafts in one unattended run
- **WHEN** a scheduled run drafts three client follow-ups
- **THEN** each draft is read by its own reader, and each is presented with its report or marked *unread*

### Requirement: The reader's findings send the work back, for two reads
The reader's findings SHALL send the work back to the draft,
except where the owning skill reserves the change to the owner: a finding on such a point SHALL be
handed to the owner as an open point with the reader's quotation. The findings of the second read
SHALL go to the owner with the draft, and no third read is started.

#### Scenario: A finding remains after two reads
- **WHEN** the second reader still has a finding on an offer that was revised after the first read
- **THEN** the agent hands the owner the draft with that finding and its quotation, and starts no third read

### Requirement: A corrected criterion starts the reads again
When the owner corrects a criterion, the draft SHALL be revised and read again, the count of reads starting again.

#### Scenario: The criteria are corrected after the draft exists
- **WHEN** the owner corrects a criterion at hand-over
- **THEN** the draft is revised and read against the corrected criteria, and the count of reads starts again

### Requirement: A piece with no reader is marked unread
When no reader can be started, the piece SHALL be marked *unread* and SHALL NOT be presented as ready to
send (DEC-3, DEC-4; economy-rules DEC-10, DEC-11, DEC-12).

#### Scenario: No reader can be started
- **WHEN** the agent cannot start a subagent in its session, attended or unattended
- **THEN** it marks the piece *unread*, says so first in its report, hand-over or run note, and does not call the piece ready to send

### Requirement: The lead's model follows the appetite
`guardrails` §5 SHALL own the lead's model: the main session's model is chosen when it starts and
never switched mid-way; the model of role `planner` leads shaping and planning, at every appetite, a worker
started for either included; the model of role `lead` leads delivery; the model of run `hard-call`
leads any session started for a hard call.

#### Scenario: A shaping session's model
- **WHEN** a session, or a worker a lead starts, shapes an EPIC or derives its PLAN
- **THEN** it runs on the model of role `planner`

#### Scenario: A SMALL EPIC's hand-over
- **WHEN** the lead writes the hand-over note of a SMALL EPIC's stage
- **THEN** its Prompt starts with `Start on the model of role lead (guardrails §5).`

### Requirement: A delivery lead hands a hard call to a fresh subagent
A delivery lead that meets a hard call (a decision the PLAN gives no recommendation for, a possible re-shape, or a HIGH or CRITICAL impact result) SHALL spawn one subagent on the model of run `hard-call` with a
fresh brief for that judgement and SHALL record the decision itself.

#### Scenario: A hard call in delivery
- **WHEN** a delivery lead meets a decision the PLAN gives no recommendation for
- **THEN** it spawns one subagent on the model of run `hard-call` with a fresh brief for that judgement, and the lead records the `D-n`

### Requirement: The rule of the lead's model is stated in one place
`epic-delivery` SHALL point to
§5 and not restate the rule, and the hand-over note's Prompt SHALL name the model the next session
starts on (lead-economy DEC-1, DEC-4, DEC-5).

#### Scenario: One owner
- **WHEN** a contributor reads `epic-delivery` *The team*
- **THEN** it points to guardrails §5 for the lead's model and states no model per appetite itself

### Requirement: An idle gap past the cache's lifetime is a reset point, not a wait
`guardrails` session hygiene SHALL state that a gap longer than the prompt cache's lifetime is a
reset point and not a pause to wait in, and that a lead with nothing to do ends its turn; it SHALL
name the gap by the key `idle_reset_minutes` in `assets/session-thresholds.json` and SHALL hold no
number for it in prose (economy-rules DEC-9).

#### Scenario: The lead has nothing to do
- **WHEN** a lead has dispatched its workers and awaits their notices
- **THEN** it ends its turn rather than waiting, and the guidance calls a later gap past the cache's lifetime a reset point

#### Scenario: The number is looked for in prose
- **WHEN** a contributor reads `guardrails` §6 for the idle gap
- **THEN** it names `idle_reset_minutes` and no number of minutes

### Requirement: A stage merge inside an EPIC is a task boundary
A stage merge inside an EPIC SHALL be a task boundary in `guardrails` session hygiene: the stage's
session ends after the merge with its hand-over note committed, and the next stage starts from that
note, as `epic-delivery` states (one session runs one stage). `guardrails` SHALL point to the note's
template in `epic-delivery` and SHALL NOT restate it.

#### Scenario: A stage is merged
- **WHEN** a stage of an EPIC is merged and another stage follows
- **THEN** the guidance treats the merge as a task boundary and the next stage starts from the hand-over note

### Requirement: No text says a session goes on past a stage merge
No skill, agent or feature SHALL describe a
stage merge as a compaction or as a point where the same session goes on, and `rule-learner` SHALL
NOT flag a rule that ends the session at a stage merge (stage-sessions; economy-rules DEC-13).

#### Scenario: A candidate rule that ends the session at each stage
- **WHEN** the owner says "start a fresh session after every stage" and `rule-learner` drafts it
- **THEN** the approval card carries no session-hygiene warning for it

#### Scenario: Old wording returns
- **WHEN** a file under `skills/`, `agents/`, `docs/` or `tests/features/` says a stage merge is followed by the same session going on
- **THEN** `make validate` fails, naming the file

### Requirement: The reader runs where a methodology skill places a phase read
The adversarial reader SHALL also run where the owning methodology skill's line places a read at a
default workflow phase, whatever the piece's audience (DEC-4). The phase data alone SHALL NOT start
it (DEC-15). The read SHALL run once per workflow run, at the exit of the phase the line names, or
at the last phase the run reaches when the run ends earlier, over the phases covered so far (DEC-13).

#### Scenario: The run ends before the read's phase
- **WHEN** an architecting run stops after `decide`
- **THEN** the read runs at the exit of `decide`, over `use-cases`, `c4` and `decide`

#### Scenario: The how-to cold read is not this reader
- **WHEN** the documentation workflow reaches `cold-read`
- **THEN** the carry-out cold read of `technical-writing` runs, and no adversarial reader is started
  for that phase

### Requirement: A phase read's brief carries the phases' criteria and its inputs
The brief of a phase read SHALL take, for each covered phase, its `criteria.succeeds` and
`criteria.fails` as the criteria, plus the attack lines of the owning skill's Review profile when
it has one (DEC-5). Besides the draft, it SHALL name each input the criteria are read against as a
path, and the reader SHALL open only the draft and those inputs (DEC-16). The findings SHALL go
back to the phase's proponent; the loop's end and the *unread* rule of the existing brief SHALL
apply unchanged.

#### Scenario: A false changelog highlight
- **WHEN** a release's `bump` phase ends with a changelog highlight that states behaviour the
  release does not have, and the brief names the section and the saved list of merged changes
- **THEN** the reader, briefed from the phase's criteria, quotes the highlight as a finding

#### Scenario: A stale passage in a page the inventory lists
- **WHEN** the documentation read runs at the exit of `write` with `docs-owed.md`, the change's
  decisions and the pages it lists as inputs, and a listed page still states the replaced behaviour
- **THEN** the reader quotes the stale passage as a finding against `write`'s `fails` line

#### Scenario: An ADR with one option
- **WHEN** the architecting read runs at the exit of `domain` and an ADR lists a single option and
  no consequences
- **THEN** the reader quotes the ADR against `decide`'s `fails` line

#### Scenario: A brief that names no inputs
- **WHEN** a phase read's brief names a draft and criteria but not the inputs the criteria are read
  against
- **THEN** the reader reads only the draft and lists each criterion it could not check under open
  questions

### Requirement: The base report names what was substituted
The base report SHALL hold a `Substituted:` line: what was asked, what was delivered instead and why, or
"none". A delivery smaller than the task asked for counts as a substitution. The coordinator SHALL count
progress from the work itself, not from a status file (`evidence-scope` DEC-3).

#### Scenario: Another method, and a smaller delivery
- **WHEN** a brief asks for a named algorithm on four formats and the subagent delivers a simpler one on three, with all tests green
- **THEN** its report names both the other algorithm and the missing format on the `Substituted:` line

#### Scenario: Nothing was substituted
- **WHEN** the subagent delivered what was asked
- **THEN** the line reads `Substituted: none`
