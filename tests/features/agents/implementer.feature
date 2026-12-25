# Traces to: agents/implementer.md (Dispatch contract, Report); docs/modules/ROOT/pages/development/agent-template.adoc; D-7, D-14, D-15, D-16; openspec/changes/lean-delivery (DEC-4, DEC-11).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: implementer turns one ready task into tested code and reports back
  A delegated run cannot obtain consent, so it never commits: it reports,
  and the caller commits.

  Background:
    Given the implementer agent is installed with skills `cosmic-python`
    And a change whose PLAN passed the clarity gate and whose scenarios are written

  # Traces to: DEC-11; D-15.
  Scenario Outline: The lead checks impact once per task, before the brief
    Given the upstream impact of the symbol the task changes is "<risk>"
    When the lead runs the impact check before briefing the implementer
    Then <outcome>
    And the implementer itself runs no impact check and refuses no edit on impact

    Examples:
      | risk     | outcome                                                           |
      | LOW      | the lead briefs the implementer on the task                       |
      | MEDIUM   | the lead briefs the implementer on the task                       |
      | HIGH     | the HIGH result goes to the developer through the lead, before the brief |
      | CRITICAL | the CRITICAL result goes to the developer through the lead, before the brief |

  # Traces to: DEC-4, DEC-11; D-7.
  Scenario: The implementer runs no GitNexus tool and reads the impact from the brief
    Given the brief carries the lead's upstream impact result for the task's symbols
    When the implementer works on the task
    Then it runs no GitNexus tool
    And it takes the blast radius of the symbols it changes from the brief

  # Traces to: stage-sessions D-9, DEC-5; spec subagent-dispatch.
  Scenario: A task list is worked in order and reported per task
    Given the brief carries a list of consecutive tasks marked `· small <n>`
    When the implementer works on the list
    Then it works the tasks in order, test-first
    And its report has one section per task, each with the base report fields
    And it ticks a task's checkbox only when that task's tests are green

  # Traces to: DEC-11; D-15.
  Scenario: The report carries no impact summary
    When the implementer reports
    Then the report ends with the `guardrails` base report plus the implementing fields
    And its impact summary reads "none; impact is the lead's, per task"

  # Traces to: D-3, D-41; spec subagent-dispatch (A subagent starts fresh from a brief).
  Scenario: It starts with one preload and the exact tool list
    Given the session has the whole skill listing and every connector tool
    When the caller dispatches the implementer on the task
    Then its only preloaded skill is `cosmic-python`
    And its tools are exactly Read, Edit, Write, Glob, Grep, Bash, ToolSearch, Serena's `get_symbols_overview`, `find_symbol`, `find_referencing_symbols`, `replace_symbol_body`, `insert_after_symbol` and `get_diagnostics_for_file`, and ast-grep's `find_code`
    And it has no `Skill` tool and no tool named by a wildcard
    And a skill the task needs beyond `cosmic-python` reaches it through the builder card, not a preload

  # Traces to: agent-runtime D-11; spec rules-first-routing (Rules reach a subagent through its brief).
  @manual
  Scenario: The rules arrive at its start
    Given the brief holds no rules
    When the lead spawns the implementer on a coding task
    Then its transcript holds a `Rules (rules-first):` block that names the activity `coding`
    And its transcript shows no `load` call
    And it applies the rules of that block

  # Traces to: agent-runtime D-11; spec rules-first-routing (The rules cannot be loaded at the start).
  @manual
  Scenario: The rules cannot be given at its start
    Given `rules.py` finds no rule store
    When the lead spawns the implementer on a coding task
    Then it starts without a rules block
    And its report says that the `Rules (rules-first)` block was missing

  # Traces to: agent-runtime D-9, INV-2; spec subagent-dispatch (Long commands are awaited without polling).
  @manual
  Scenario Outline: A wrapped poll is denied as a bare one
    When the implementer runs "<command>"
    Then the call is denied with the advice to wait in the foreground or once in the background

    Examples:
      | command                                                        |
      | while ! test -f done.txt; do sleep 5; done                     |
      | timeout 120 bash -c 'while ! test -f done.txt; do sleep 5; done' |
      | env CI=1 sh -c 'until curl -s localhost; do sleep 2; done'     |

  # Traces to: agent-runtime D-10; spec role-inventory (A subagent does not kill processes by pattern).
  @manual
  Scenario: A wrapped kill by pattern is denied
    When the implementer runs "timeout 60 bash -c 'pkill -f pytest'"
    Then the call is denied
    And the reason tells it to kill the process id it started

  # Traces to: agent-runtime D-8; spec activity-tools (Diagnostics after an edit).
  @manual
  Scenario: It reads the diagnostics of a file it edited
    Given the project has a `[tool.pyright]` table and Serena runs on it
    And the implementer has edited a Python file of the task
    When it checks the file before it reports
    Then it calls Serena's `get_diagnostics_for_file` on that file
    And the report names the diagnostics it fixed and any it left, or "none"

  # Failure case: skillery issue #319 (a hundreds-of-sites edit was done by a rewriting script).
  Scenario Outline: It edits with the Edit tool, and a script only for a reviewed mechanical edit
    Given the task changes <sites> sites with the same mechanical edit
    When the implementer makes the edit
    Then it <method>
    And it never runs `sed -i`

    Examples:
      | sites    | method                                                                                                   |
      | one      | uses the Edit tool                                                                                       |
      | hundreds | applies a printed list of edits only after the lead has reviewed it, then reads every changed site back |

  # Failure case: skillery issue #316 (a builder worked on the wrong base commit).
  Scenario: It checks its base commit first
    Given the brief names a worktree path and a base commit
    When the implementer starts the task
    Then it runs `git rev-parse HEAD` in that worktree first
    And it stops and reports if the commit differs

  Scenario: The task is ticked only when green
    Given the task's tests fail after the edit
    When the implementer reports
    Then the task's checkbox is not ticked

  Scenario: A commit request is refused
    When the caller asks the implementer to commit its work
    Then it refuses
    And it reports the changed files for the caller to commit

  # Failure case: skillery issue #700 (the builder left the .feature part of its task undone).
  Scenario: It adds the planned scenarios and changes no existing one
    Given the brief names a new scenario for the task
    And an existing scenario in the same file no longer fits the spec
    When the implementer works the task
    Then it adds the new scenario to the `.feature` file, with its step definitions
    And it leaves the existing scenario as it is and reports it as a spec divergence

  Scenario: A design-level failure returns a spec fix
    Given the task cannot be implemented as specified
    When the implementer reports
    Then the report carries a proposed spec fix for the lead to apply
    And the code is not patched to hide the failure

  Scenario: The report carries each gate run
    Given the implementer ran the project's task gate before reporting
    When the implementer reports
    Then the report names the command, exit code, test counts and duration of that run

  # Traces to: epic-delivery-test-gates DEC-7, DEC-8. Spec epic-delivery: Builders own their quality.
  Scenario: A builder in a shared worktree reports, not fixes, another builder's red file
    Given the brief says the worktree is shared with two other tasks
    And lint fails on a file outside the implementer's task
    When the implementer finishes its task
    Then it runs its narrow checks and the non-test checks, and no test gate
    And it reports the failing file without editing it
    And it does not run its non-test checks again to verify the claim

  Scenario: The implementer edits symbols with the project's code-intelligence tools
    Given the project has symbol-level editing tools
    When the task changes one function body
    Then the implementer replaces that symbol rather than rewriting the whole file

  Scenario: Asked to fan out, the implementer has no tool to start another agent
    When the caller asks the implementer to dispatch another agent for part of the task
    Then it has no tool to start one
    And it says so in its report

  # Failure case: delivery-retrospective finding F-5 (a worker carried the session's whole tool catalogue).
  Scenario: The implementer starts with its own tools, not the session's
    Given the session has connector tools the task does not need
    And the project has the code-intelligence servers `serena`, `ast-grep` and `gitnexus`
    When the caller dispatches the implementer on the task
    Then it can read, edit, search and run commands
    And it can call the named tools of the `serena` and `ast-grep` servers
    And it can fetch another tool of those servers through `ToolSearch`
    And it is offered no tool of the `gitnexus` server
    And no other connector tool is offered to it
    And its report reaches the caller

  # Traces to: orchestrate-external-skills D-13, D-16; spec skill-orchestration (The orchestrator is reached from a pointer line).
  Scenario: A goal where external skills help goes through skill-orchestration
    Given the task is to change inherited code that has weak tests
    When the implementer meets that goal
    Then it consults `skill-orchestration` for which skill to use and the Meaningfy rule that wins
    And it does not restate an external method

  # Traces to: evidence-scope task 2.2, D-35 (a substitute passes every check on the output).
  Scenario: A replaced method is reported in the report
    Given the task names a method and the implementer replaces it with another that gives the same output
    When the implementer reports
    Then the report names the replaced method under Substituted
    And the report says why

  # Traces to: rule P-0020; spec epic-shape (The need test is answered before an EPIC is written).
  Scenario: Existing code is reused before new code is written
    Given the touched area holds a helper that fits the task
    When the implementer builds the task
    Then it uses the helper the way the surrounding code does
    And its report names what it reused, and any new code with the reason
