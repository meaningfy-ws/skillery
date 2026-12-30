# Traces to: agents/code-reviewer.md (Dispatch contract, Report); docs/modules/ROOT/pages/development/agent-template.adoc; D-16; openspec/changes/lean-delivery (DEC-5, DEC-9, DEC-11); openspec/changes/review-restructure (DEC-2, DEC-3, DEC-7; D-4, D-7).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: code-reviewer reviews one change through one lens or the group correctness+design, or several where a decision merges them
  A caller runs a pre-PR review as one run per lens or as the group correctness+design, or as three
  single-lens dispatches for the deep review on a recorded risk, and the reviewer reports its
  lenses' findings per lens id without changing anything.
  Other several-lens briefs are accepted only with a recorded decision or an active project rule.

  Background:
    Given the code-reviewer agent is installed with skills `meaningfy-code-review`
    And a change with a diff, its specs and its covering scenarios

  Scenario Outline: One dispatch reviews one lens
    When the caller dispatches the code-reviewer with lens "<lens>"
    Then every finding reported is tagged with lens "<lens>"
    And each finding names a location, a catalogue entry, why it matters and a fix
    And no file in the change is modified
    And the run ends with the `guardrails` base report plus the reviewing fields

    Examples:
      | lens        |
      | correctness |
      | design      |
      | security    |

  Scenario: No lens is refused
    When the caller dispatches the code-reviewer without naming a lens
    Then it returns "one lens, the group correctness+design, or the deep review as three runs"
    And it reviews nothing

  # Traces to: DEC-3; D-4, D-7 (pr-review-modes, "Three lenses and the review set inside an EPIC").
  Scenario: The group correctness+design is accepted without a recorded decision
    Given a MEDIUM change with no recorded risk
    When the caller dispatches the code-reviewer with the lens group "correctness+design"
    Then it reviews through each lens of the group without a recorded decision
    And every finding reported is tagged with its own lens id from the group
    And the report ends with one result line per lens id
    And no file in the change is modified

  Scenario: The deep review is three single-lens runs on a recorded risk
    Given a LARGE change whose PLAN records "RISK-2" naming the stage's files
    When the caller asks for the deep review, cites "RISK-2" and dispatches the code-reviewer once per lens
    Then each run reviews exactly its one lens and reports only its findings
    And the three reports are merged by the caller into one prioritised report

  Scenario: All three lenses in one run are refused
    When the caller dispatches the code-reviewer with lenses "correctness", "design" and "security" in one run
    Then it returns "one lens, the group correctness+design, or the deep review as three runs"
    And it reviews nothing

  Scenario: Two lenses outside the group are refused
    When the caller dispatches the code-reviewer with lenses "security" and "design"
    Then it returns "one lens, the group correctness+design, or the deep review as three runs"
    And it reviews nothing

  # Failure case: a brief written before the rename still names the five lenses.
  Scenario Outline: An old lens id is answered with the map
    When the caller dispatches the code-reviewer with "<old>"
    Then it answers "L1 is `security`; L2 is `correctness`; L3, L4, L5 and any group of them are `design`; L1+L2 is `correctness`, plus `security` only on a named surface or risk; L2+L3 is `correctness`+`design`"
    And it returns "one lens, the group correctness+design, or the deep review as three runs"
    And it reviews nothing

    Examples:
      | old      |
      | L2       |
      | L2+L3    |
      | L3+L4+L5 |

  Scenario: A request for five single lenses is refused
    When the caller dispatches the code-reviewer with lenses "L1", "L2", "L3", "L4" and "L5" in one run
    Then it answers "L1 is `security`; L2 is `correctness`; L3, L4, L5 and any group of them are `design`; L1+L2 is `correctness`, plus `security` only on a named surface or risk; L2+L3 is `correctness`+`design`"
    And it returns "one lens, the group correctness+design, or the deep review as three runs"
    And it reviews nothing

  # Traces to: DEC-7, D-7 (pr-review-modes, "A review reports what can be fixed").
  Scenario: Warnings are capped per lens and Criticals are not
    Given the lens "design" finds two Criticals and twelve Warnings
    When the code-reviewer reports on that lens
    Then both Criticals are reported in full
    And five Warnings are reported, one line each, and the report says that seven were left out
    And the result line keeps its fields with `findings=7`

  Scenario: Several lenses are accepted with a recorded decision
    Given the change's evidence/decisions-log.md records "D-3" under "## Delivery decisions" with lenses "security" and "correctness"
    When the caller dispatches the code-reviewer with lenses "security" and "correctness" and cites "D-3"
    Then it reads "D-3" in evidence/decisions-log.md to confirm the lenses
    And every finding reported is tagged with its own lens "security" or "correctness"

  Scenario: Several lenses are refused when the cited decision is not recorded
    Given the change's evidence/decisions-log.md records no "D-3" under "## Delivery decisions"
    When the caller dispatches the code-reviewer with lenses "security" and "correctness" and cites "D-3"
    Then it returns "one lens, the group correctness+design, or the deep review as three runs"
    And it reviews nothing

  # Failure case: #391 (comment), meaningfy-building 3.25.0, a MEDIUM epic: the brief cited the
  # project's active rule for one pass per stage; the reviewer refused, and the lead copied
  # the rule into a D-n of every change before the same brief ran.
  Scenario: Several lenses are accepted with an active project rule
    Given the project's rule store holds "P-0005" with status "active"
    And its "do" says "review each stage with one pass of security and correctness"
    And the change's design.md records no delivery decision about lenses
    When the caller dispatches the code-reviewer for a stage with lenses "security" and "correctness" and cites "P-0005"
    Then it reads the rule note "P-0005" to confirm it is active and names the lenses
    And every finding reported is tagged with its own lens "security" or "correctness"
    And no file in the change is modified

  Scenario Outline: Several lenses are refused when the cited rule does not authorise them
    Given the project's rule store holds "P-0005" with status "<status>"
    And its "do" says "<do>"
    When the caller dispatches the code-reviewer with lenses "security" and "correctness" and cites "P-0005"
    Then it returns "one lens, the group correctness+design, or the deep review as three runs"
    And it reviews nothing

    Examples:
      | status     | do                                                           |
      | dropped    | review each stage with one pass of security and correctness |
      | active     | review each stage with one pass of design and correctness   |

  # Traces to: DEC-18; D-6.
  Scenario: The review ends with the result line
    When the caller dispatches the code-reviewer with lens "security"
    Then the report ends with a line "result: stage=<s> role=reviewer lens=security findings=<n> accepted=-"

  Scenario: correctness reads the gate report instead of running the suite
    Given the stage's gate report shows one failing test
    When the caller dispatches the code-reviewer with lens "correctness"
    Then the findings report the failing test from the gate report
    And the reviewer does not re-run the test suite

  Scenario: correctness checks that changed docs agree with the code
    Given the diff renames a phase that a how-to page still names
    When the caller dispatches the code-reviewer with lens "correctness"
    Then the findings name the page and the stale name

  # Traces to: DEC-4, DEC-11; D-7 (pr-review-modes, "Refactor recommendations carry gitnexus blast radius").
  Scenario: The reviewer runs no GitNexus tool and reads the impact from the brief
    Given the brief carries the lead's upstream impact result for the stage's symbols
    When the caller dispatches the code-reviewer with lens "design"
    Then the findings cite the brief's blast radius for each refactor candidate
    And the reviewer runs no GitNexus tool
    And the reviewer edits no file

  Scenario: Without an impact result the review says so and goes on
    Given the brief carries no impact result
    When the caller dispatches the code-reviewer with lens "design"
    Then the report states that the blast radius was not computed
    And the review of the other entries proceeds

  Scenario: Asked to fan out, the reviewer has no tool to start another agent
    When the caller asks the code-reviewer to dispatch another agent for part of the review
    Then it has no tool to start one
    And it says so in its report

  # Failure case: delivery-retrospective finding F-5 (a worker carried the session's whole tool catalogue).
  Scenario: The reviewer starts with its own tools, not the session's
    Given the session has connector tools the review does not need
    And the project has the code-intelligence servers `serena`, `ast-grep` and `gitnexus`
    When the caller dispatches the code-reviewer with lens "security"
    Then it can read, search and run commands
    And it is offered no tool of the `serena`, `gitnexus` or `ast-grep` servers
    And no other connector tool and no file-editing tool is offered to it
    And its report reaches the caller

  # Traces to: D-3, D-41, D-2; spec subagent-dispatch (A subagent starts fresh from a brief; The subagent's agent and model are the cheapest that fit).
  Scenario: It starts with one preload and the exact read-only tool list
    When the caller dispatches the code-reviewer with lens "security"
    Then its only preloaded skill is `meaningfy-code-review`
    And its tools are exactly Read, Grep, Glob, Bash and ToolSearch
    And it has no `Skill` tool, no tool named by a wildcard and no edit tool
    And its role is `reviewer-single` and its model the large model the role inventory names for it

  # Traces to: stage-sessions DEC-10, D-13, D-35; spec subagent-dispatch (Agents drop MCP tools their audit shows unused).
  Scenario: An unused tool is dropped
    Given the role-inventory audit row `code-reviewer` shows 177 runs and 0 Serena calls
    When the code-reviewer's tools are set
    Then `tools:` names no `mcp__serena__*` tool
    And `ToolSearch` stays for the rare tool outside the list

  # Traces to: agent-runtime D-8; spec activity-tools (Diagnostics after an edit).
  @manual
  Scenario: It reads the diagnostics of a changed file
    Given the project has a `[tool.pyright]` table
    And the change under review edits a Python file
    When the code-reviewer reviews that file with lens "design"
    Then it runs the project's lint or type check through `Bash` on the file and edits nothing
    And a diagnostic the change introduced stands in the findings with its file and line

  # Traces to: agent-runtime D-11; spec rules-first-routing (Rules reach a subagent through its brief).
  @manual
  Scenario: The rules arrive at its start
    Given the brief holds no rules
    When the caller dispatches the code-reviewer on one lens
    Then its transcript holds a `Rules (rules-first):` block that names the activity `code-review`
    And it does not load the rulebook itself

  # Traces to: agent-runtime D-2, DEC-15; spec subagent-dispatch (The subagent's agent and model are the cheapest that fit, "A reviewer takes the merged pass").
  @manual
  Scenario: A grouped run takes the merged role and its model
    When the lead spawns a code-reviewer for the lens group correctness+design
    Then the brief starts with `role: reviewer-merged`
    And the spawn passes the model that `role-inventory.json` names for `reviewer-merged`

  # Traces to: orchestrate-external-skills D-13, D-16; spec skill-orchestration (The orchestrator is reached from a pointer line).
  Scenario: A goal where external skills help goes through skill-orchestration
    Given the change to review is a cleanup of tested code
    When the code-reviewer meets that goal
    Then it consults `skill-orchestration` for which skill to use and the Meaningfy rule that wins
    And it does not restate an external method

  # Traces to: contracts-in-code DEC-10; spec pr-review-modes (The design and correctness regions cover contracts and properties).
  Scenario: A misplaced contract is a design finding
    Given a stage whose model validator checks an invariant that spans two aggregates
    When the code-reviewer runs the design lens
    Then it reports a finding under design citing `BP-INVARIANT-IN-MODEL`

  # Traces to: contracts-in-code DEC-10; spec pr-review-modes (The design and correctness regions cover contracts and properties).
  Scenario: A re-checked precondition is a design finding
    Given a function whose body tests again the precondition its contract states
    When the code-reviewer runs the design lens
    Then it reports a finding under design

  # Traces to: contracts-in-code DEC-10; spec pr-review-modes (The design and correctness regions cover contracts and properties).
  Scenario: A property without teeth is a correctness finding
    Given a property that asserts only that a result is not empty
    When the code-reviewer runs the correctness lens
    Then it reports a finding under correctness naming a wrong implementation the property would pass
