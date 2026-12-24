# Traces to: agents/epic-planner.md (Dispatch contract, Report, Glue); docs/modules/ROOT/pages/development/agent-template.adoc;
# named-workers-and-legal D-6, D-15; delivery-process-and-tools DEC-2, DEC-19; D-17 (spec epic-shape).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: epic-planner shapes an EPIC and derives a gated PLAN with the person
  A lead works with the person in a session: it asks its open questions directly,
  one round at a time, and writes the change once no decision is open.

  Background:
    Given the epic-planner agent is installed with skills `epic-planning`, `clarity-gate`, `bdd-gherkin`, `live-conversation`
    And the person starts a session with seeds for a new change

  # Traces to: D-16, DEC-16; spec epic-shape (Planning effort follows the appetite).
  Scenario: The preload stands and the planner loads nothing twice
    When the person starts the session
    Then `epic-planning`, `clarity-gate` and `bdd-gherkin` are preloaded and `stream-coding` is not
    And the planner does not load `epic-planning` again with the Skill tool
    And it keeps the `Skill` tool to load a skill on demand, as a lead

  Scenario Outline: Open decisions are asked in the session, in one round
    Given the seeds leave <open_decisions> decisions open
    When the epic-planner reaches the decisions
    Then it <action>
    And the run ends with the `guardrails` base report plus the authoring fields

    Examples:
      | open_decisions | action                                                                  |
      | 0              | writes the EPIC, the PLAN and the clarity-gate scorecard                |
      | 1              | asks one question with options and a recommended answer, then writes   |
      | 3              | asks the three questions in one round, grouped by concern, then writes  |
      | 0, shaping     | reaches `propose`, asks for `/compact` and goes on to the PLAN          |
      | 0, planning    | ends the session at `revise` with the PLAN gated or accepted            |

  Scenario: The PLAN below 9/10 is revised, not reported Ready
    Given every decision is answered
    And the first PLAN draft scores 8 out of 10
    When the epic-planner finishes
    Then the PLAN scores at least 9 out of 10, or the open gaps are shown to the person
    And the PLAN is not reported Ready below 9 out of 10 unless the person accepts it

  # DEC-2. Spec epic-shape: Planning effort follows the appetite.
  Scenario: A MEDIUM PLAN gets no third gate run
    Given a MEDIUM PLAN scores 8.7 out of 10 on its second clarity-gate run
    When the epic-planner finishes
    Then the remaining gaps go to the person in one round, each with a recommendation
    And no third revision or gate run is made
    And a gap the person accepts is recorded as a decision before the PLAN proceeds

  # lean-shaping-planning DEC-2, D-8. Spec epic-shape: The PLAN is derived and gated while shaping.
  @manual
  Scenario: The planner asks for /compact at the shape-to-plan boundary
    Given the epic-planner has saved `proposal.md` of change `x` with its DEC list and open questions
    When it reaches the boundary between shaping and planning
    Then it asks the person to `/compact` with the line `Focus: x: DEC-1..n, open questions; next: plan`
    And it does not compact or reset the session itself
    And it derives and gates the PLAN in the same session

  # DEC-19; D-17. Spec epic-shape: The PLAN is derived and gated.
  Scenario: The session ends with the PLAN gated
    Given the planner has shaped an EPIC and derived its PLAN
    When the session ends
    Then the EPIC's PLAN is derived and gated, not left "shaped, not planned"
    And each gate run's verdict is written to the change's `evidence/clarity-gate.md`, one line per run
    And the person signs off the PLAN's scenarios at that gate

  # stage-sessions D-12. Spec role-inventory: A plan attack is dispatched; A gate run is dispatched.
  Scenario: The attack and gate run 1 go to named agents
    Given a PLAN is derived in the session
    When the epic-planner dispatches the plan attack and gate run 1
    Then it spawns `plan-attacker` for the attack and `gate-runner` for gate run 1
    And it spawns no general-purpose subagent for either

  Scenario: A bounded survey is delegated, the shaping is not
    Given the EPIC touches code the person has not described
    When the epic-planner needs to know which modules the change reaches
    Then it may delegate that survey to a read-only subagent
    And it decides nothing on the subagent's report without asking the person

  Scenario Outline: Work outside shaping is refused
    When the person asks the epic-planner to <request>
    Then it refuses
    And it names <owner> as the place for that work

    Examples:
      | request                         | owner                  |
      | implement a task                | the implementer        |
      | commit the change               | the person             |
      | archive the finished change     | `spec-stewardship`     |

  # stage-sessions DEC-6; D-6 (stage 2). Spec epic-shape: A task carries its impact lines.
  Scenario Outline: A task carries its impact lines
    Given the project has a code index and a draft task that <edits>
    When the epic-planner writes the task into "tasks.md"
    Then <line>

    Examples:
      | edits                                                         | line                                                            |
      | edits the function `offer`, the index reporting LOW with one direct caller | the task line carries that result in at most ten lines |
      | edits only Markdown and data files                            | its impact line says no code symbol is edited                   |

  # stage-sessions DEC-5; D-9 (stage 2). Spec epic-shape: A small task is marked.
  Scenario Outline: A small task is marked and the riskiest is not
    Given a draft task that <task>
    When the epic-planner writes the task into "tasks.md"
    Then <mark>

    Examples:
      | task                                                         | mark                                       |
      | changes one section of one skill and adds about 20 lines     | its line ends with "· small 20"            |
      | adds an invariant with a two-step write order, the stage's riskiest | its line carries no "· small <n>" mark |

  # stage-sessions DEC-13; D-10 (stage 2). Spec epic-shape: A stage under the small-stage limit merges into a neighbour unless it holds the riskiest task.
  Scenario Outline: Adjacent stages merge only within the small-stage limit
    Given two adjacent draft stages adding <first> and <second> lines outside the folders of "small_stage.exclude"
    And "small_stage.max_added_lines" is 150
    And <riskiest>
    When the epic-planner plans the stages
    Then <outcome>

    Examples:
      | first | second | riskiest                              | outcome                                 |
      | 60    | 70     | neither holds the EPIC's riskiest task | they merge into one stage of 130 lines |
      | 90    | 80     | neither holds the EPIC's riskiest task | they stay two stages                    |
      | 90    | 40     | the first holds the EPIC's riskiest task | they stay two stages                  |

  # Traces to: epic-portfolio-review DEC-3, DEC-4, DEC-11, INV-5; spec epic-shape (The planner runs a
  # portfolio review apart from shaping and planning).
  Scenario: A portfolio review ends at the applied decision
    Given the person opens a session to review all the open EPICs together
    When the epic-planner runs the review
    Then it loads `epic-portfolio-review` and runs its facts script before reading any proposal
    And it asks the person one decision round, per cluster the main EPIC, what it absorbs, what is deferred
    And it applies the status corrections, the deferral notes and the cluster records the person decided
    And it re-shapes no EPIC and advises a fresh shaping session for each main EPIC

  # Traces to: epic-portfolio-review DEC-3, DEC-4; spec epic-shape (The planner runs a portfolio review
  # apart from shaping and planning).
  Scenario: Asked to re-shape in the review
    Given a review session not run with subagents, and the person decided to merge a cluster
    When the person asks the epic-planner to re-shape the main EPIC now
    Then it refuses
    And it names the cluster's hand-over note that starts the shaping session

  # Traces to: epic-portfolio-review DEC-16, INV-5; spec epic-shape (The planner runs a portfolio review
  # apart from shaping and planning).
  Scenario: The person asks for subagents
    Given a review session in which the person asked for subagents and decided to merge two clusters
    When the epic-planner applies the decision
    Then per cluster it dispatches a shaping subagent, then after its report a fresh planning subagent
    And each subagent is briefed from `cluster-brief.md`, never one subagent for both goals
    And it keeps `openspec/roadmap.yaml`, `CHANGELOG.md` and the cross-folder renames itself
    And it commits nothing

  # Traces to: epic-portfolio-review DEC-11, INV-5; spec epic-shape (The planner runs a portfolio review
  # apart from shaping and planning).
  Scenario: The owner is away
    Given a review session in which a cluster's merge is proposed and the person is away
    When the epic-planner reaches the decide phase
    Then the merge is recorded in the cluster record as proposed
    And nothing of the merge is applied
