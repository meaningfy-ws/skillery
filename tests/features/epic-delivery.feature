# Traces to: skills/epic-delivery/SKILL.md; openspec/changes/align-agent-team-delivery (DEC-1, DEC-7, DEC-8, DEC-9, DEC-10);
# openspec/changes/lean-delivery (DEC-3..DEC-9, DEC-13; FC-1..FC-8);
# openspec/changes/delivery-process-and-tools (DEC-1, DEC-3..DEC-7, DEC-18; D-1..D-8), each scenario
# below naming its DEC-/D- ids and the `epic-delivery` spec requirement it follows.
# openspec/changes/stage-sessions (DEC-1, DEC-3, DEC-4, DEC-11; D-1, D-4, D-6; stage 1 and stage 2 scenarios;
# stage 2: DEC-5, DEC-6, DEC-8, DEC-9, DEC-13; D-6..D-11, D-15).
# Run by hand per CLI on a real EPIC; no step definitions (skillery runs no model in CI).
Feature: The lead delivers a gated PLAN with a team scaled to the appetite
  The main session leads; members build, review and check; people validate once per EPIC.

  Background:
    Given an EPIC whose PLAN passed the clarity gate
    And the developer has signed off its scenarios

  # DEC-3, DEC-5; D-4, D-5. Spec: The loop scales with the appetite.
  Scenario Outline: Challenge and check scale with the appetite
    Given the EPIC's appetite is <appetite>
    And a stage that <screens> screens, with <risk> recorded for it
    When the lead runs the stage
    Then the challenge step dispatches <challenge>
    And the adversarial tester runs <tester>
    And the check step is <check>

    Examples:
      | appetite | screens         | risk     | challenge                                          | tester           | check                         |
      | SMALL    | does not change | no risk  | one correctness+design run                         | never            | the stage's full gates and CI |
      | MEDIUM   | does not change | no risk  | one correctness+design run                         | on its condition | one fresh checker             |
      | MEDIUM   | does not change | a risk   | one correctness+design run, the risk named as a focus | on its condition | one fresh checker          |
      | LARGE    | changes         | no risk  | one correctness+design run and the UX lens         | on its condition | one fresh checker             |
      | LARGE    | does not change | a risk   | the deep review: correctness, design and security, three runs | on its condition | one fresh checker  |

  # DEC-5; D-4. Spec: The loop scales with the appetite (a small stage skips the review from LARGE up).
  Scenario Outline: A small stage skips the review only from LARGE up
    Given a <appetite> stage that adds <added> lines outside the folders of `small_stage.exclude`, with no recorded risk
    When the lead chooses its review set
    Then <outcome>

    Examples:
      | appetite   | added | outcome                                                                                                   |
      | MEDIUM     | 100   | the correctness+design run applies; there is no small-stage skip                                          |
      | VERY LARGE | 150   | no review run; the PR body gives the count, the command and `review: skipped (small stage)`; tester and checker stay |
      | VERY LARGE | 151   | the correctness+design run applies                                                                        |

  # DEC-6; D-3. Spec: The loop scales with the appetite (the tester on a security surface).
  Scenario: The tester runs on a security surface even in a small stage
    Given a LARGE stage that adds 90 lines and touches a security surface
    When the lead runs the stage
    Then the PR body says "security surface: yes" with the reason
    And the adversarial tester runs, briefed with the security checklist

  # DEC-4; D-2. Spec: Findings pass a severity floor and a stage has one fix pass.
  Scenario Outline: Only a Critical finding becomes a fix
    Given a reviewer reports a <label> finding
    And <lead_view>
    When the lead decides the findings
    Then <outcome>

    Examples:
      | label   | lead_view                                                  | outcome                                                                                   |
      | Warning | the lead agrees it is a Warning                            | it is rejected as "under the floor" and listed under Delivery decisions in the decisions log |
      | Warning | the lead judges it Critical and records why                | it is re-labelled Critical and fixed in the one fix pass                                  |
      | Warning | the lead re-labelled it Critical and the checker disagrees | the re-label goes to the developer and the floor stands until the developer decides       |

  # DEC-4; D-2. Spec: Findings pass a severity floor and a stage has one fix pass.
  Scenario: A tester's test under the floor is deleted
    Given an adversarial test failed on its first run for a finding under the floor
    When the lead decides the findings
    Then the test is deleted with the reason "under the floor"

  # DEC-4; D-3; flow-delivery D-5. Spec: The lead holds the grant by default and building asks nothing.
  Scenario Outline: After the one fix pass, what is left is fixed once or stops
    Given the stage's one fix pass is done
    And <event>
    When the lead handles it
    Then <outcome>
    And no second fix pass starts

    Examples:
      | event                                          | outcome                                                                                              |
      | the checker finds an item of the pass unmet    | the lead fixes it now as a `D-n`, one fixer and one full-gates run, asking nobody; failing again, a follow-up issue, or a stop if Critical |
      | the tester's report arrives late with findings | its findings are handled the same way as an unmet item                                               |
      | CI is red or the merge is refused              | only that failure is fixed, the full gates run once and no new finding is accepted                  |

  # DEC-3; D-5. Spec: The adversarial tester runs on its condition.
  Scenario Outline: The tester runs on its condition
    Given a <appetite> stage that changed code
    And the PLAN <invariants>
    When the lead prepares the stage
    Then <tester>
    And the pull request body records the answer in one line

    Examples:
      | appetite | invariants                                                      | tester                                            |
      | MEDIUM   | has an invariant for that code whose test is the tester's        | the tester runs with the reviewers ("tester: yes", with the invariant) |
      | LARGE    | has an Invariants section with no tester row for that code       | no tester runs ("tester: no", with the reason)    |
      | LARGE    | has no Invariants section                                        | the tester runs, as before the condition existed  |
      | MEDIUM   | has no Invariants section                                        | no tester runs                                    |
      | SMALL    | has an invariant for that code whose test is the tester's        | no tester runs                                    |

  # DEC-18; D-6. Spec: A challenge or check result ends in one line.
  Scenario Outline: Each challenge or check report ends in one result line
    Given a <role>'s report that <ends>
    When the lead has decided its findings
    Then <outcome>

    Examples:
      | role     | ends                                                 | outcome                                                                          |
      | reviewer | ends with its result line, the accepted count open   | the lead writes the line again with the accepted count under Results in the pull request |
      | checker  | ends with its result line, the accepted count open   | the lead writes the line again with the accepted count under Results in the pull request |
      | tester   | ends without a result line                           | the lead returns it as incomplete and re-runs no gate                            |

  # DEC-6; D-7. Spec: A pull request is watched and merged by one command.
  Scenario Outline: One background command watches and merges the pull request
    Given a stage's pull request whose checks <state>
    When the lead reaches the Merge step
    Then <outcome>

    Examples:
      | state                     | outcome                                                                                      |
      | are not yet listed        | the lead waits until a first check is listed before starting the command                     |
      | pass                      | the command merges and deletes the branch, and its completion notice is the only wait        |
      | fail                      | nothing is merged and the lead reads the pull request's state and the failing check first   |

  # DEC-1; D-1; flow-delivery DEC-3, D-4. Spec: One session runs an EPIC from its first stage to its archive.
  # stage-sessions DEC-1, D-4, INV-3. Spec: One session runs one stage.
  Scenario: A stage ends with the note, and the turn ends at the merge
    Given a stage whose check has passed
    When the lead closes the stage
    Then it commits the hand-over note, with Done, Decided since the PLAN, Open, Next and Prompt, as the pull request's last commit
    And it runs the merge command only after that commit
    And after the merge it writes the one line "stage 1 merged; start a fresh session: <Prompt>"
    And it offers no "/compact", starts no Prepare for the next stage and ends its turn

  # stage-sessions DEC-1, D-4. Spec: One session runs one stage (The last stage merges).
  Scenario: The last build stage merges
    Given the last build stage's pull request is merged
    Then the lead writes the fresh-session line
    And the fresh session that follows runs the acceptance demo, the docs decision and the archive

  # stage-sessions DEC-11, D-1. Spec: Gates and tests print a verdict, not a log.
  Scenario: A passing gate prints one line
    Given an agent runs "quiet-gate.sh .gates/s1.log make validate"
    And the command succeeds on commit "a1b2c3d"
    Then stdout is the one line "PASS make validate @a1b2c3d log:.gates/s1.log"
    And the exit code is 0
    And the log holds the full output

  Scenario: A huge failure prints at most 25 lines
    Given a suite prints 40,000 lines and two tests fail
    When an agent runs it through "quiet-gate.sh"
    Then stdout holds the "FAIL" verdict line and the two failure lines, 25 lines at most
    And the exit code is non-zero
    And the log holds all 40,000 lines

  Scenario: No failure line matches
    Given a command fails and no line of its output matches a failure pattern
    Then the failure lines are the last 20 lines of the log
    And stdout plus stderr stay within 25 lines

  Scenario: A verdict names its commit
    Given the fix pass changes code after a green verdict "@a1b2c3d"
    And the head is "e4f5a6b"
    Then the verdict "@a1b2c3d" is not evidence for the head
    And the gates run again

  Scenario: A run past the timeout
    Given the wrapped command runs past "QUIET_GATE_TIMEOUT"
    Then the wrapper prints "FAIL <cmd> timeout" and exits non-zero

  Scenario: A dirty tree
    Given the working tree has uncommitted changes when the gate runs
    Then the verdict reads "@<sha7>+dirty"
    And no merge accepts it

  Scenario: Logs are not committed
    Given a gate writes ".gates/s1.log"
    Then "git status" does not list the log, because ".gates/" is git-ignored

  Scenario: A command that cannot start
    Given the wrapped command is not found
    Then the verdict reads "FAIL <cmd> @<sha7> log:<path>" with the shell's error line
    And the exit code is non-zero

  # stage-sessions DEC-3, D-6. Spec: The lead stays small.
  Scenario Outline: The lead applies no chore itself
    Given a finding that <change>
    When the lead handles it
    Then it briefs a fixer and does not edit the file itself
    And no "lead-fixed" line is written

    Examples:
      | change                                                   |
      | changes one line of a file the lead read and needs no test |
      | changes six lines but needs a new test                   |

  Scenario: A builder's diff
    Given a builder reports its task done
    Then the lead reads the report and "git diff --stat"
    And it opens no file the report names

  Scenario: A gate result
    Given the full gates finish with 40,000 lines of output
    Then the lead's context holds the verdict line and at most 20 failure lines
    And the log stays unread

  # stage-sessions DEC-4. Spec: A pull request is watched and merged by one command (A red check under local-gates).
  Scenario: A red check under local gates
    Given the repository merges on "local-gates"
    And a CI run is red
    When the lead runs the merge command
    Then the command prints "ci: red (advisory)" and merges
    And the red run is a follow-up

  # stage-sessions DEC-4, D-2. Spec: The lead holds the grant by default and building asks nothing.
  Scenario: A repository that names no merge policy
    Given a repository's "AGENTS.md" and rules name no "merge-on"
    Then the lead merges on "local-gates" within the grant
    And merges on CI only where the repository says "merge-on: ci"

  # DEC-1; D-1, D-11; flow-delivery D-4. Spec: One session runs an EPIC from its first stage to its archive (The session ended between stages).
  Scenario: A session that ended between stages resumes from the note alone
    Given the session ended after stage 1's merge
    And a new session holds only the note's prompt and the change folder
    When it prepares the next stage
    Then it reaches its first brief without asking what was decided
    And it reads neither the change's inputs nor archived changes

  # DEC-1; D-1. Spec: One session runs an EPIC from its first stage to its archive (A note that copies the design).
  Scenario: A note that copies the design is cut
    Given a hand-over note that restates decisions of the design
    When a new session is started from it for the cold-start check
    Then the cold-start record notes it and the note template is cut to decision ids and pointers

  # D-10. Spec: The lead marks phase and stage.
  Scenario: The lead marks the stage before its first brief
    Given the lead starts stage 2 of change x
    When it prepares the stage
    Then it writes the line "mark: change=x phase=deliver stage=2" in its own message before its first brief

  # D-10. Spec: The lead marks phase and stage.
  Scenario: A session from a hand-over note marks before its first brief
    Given a new session started from a hand-over note for stage 3 of change x
    When it prepares the stage
    Then it writes the line "mark: change=x phase=deliver stage=3" before its first brief

  # D-10. Spec: The lead marks shaping and the PLAN.
  Scenario Outline: Shaping and the PLAN carry a mark with no stage
    Given the planner starts <step> of change x
    When it begins the step
    Then it writes the line "mark: change=x phase=<phase> stage=-"

    Examples:
      | step                  | phase |
      | shaping the EPIC      | shape |
      | deriving the PLAN     | plan  |

  # D-10. Spec: The lead marks phase and stage.
  Scenario Outline: Archive and release write no mark
    Given the lead archives change x or releases it
    When it does the <work>
    Then it writes no mark line

    Examples:
      | work    |
      | archive |
      | release |

  Scenario: A member never asks the developer
    Given a builder meets an open decision
    When it finishes its task
    Then it reports the question to the lead
    And the lead asks the developer with the terms explained, the options and one recommended

  Scenario Outline: A library gap is handled by who owns the library
    Given a task needs a capability that <library> lacks
    When the gap is found
    Then <response>

    Examples:
      | library                 | response                                                                                      |
      | one of our libraries    | the task is marked blocked by an upstream issue and no workaround is written                  |
      | an external library, known at planning | the planner puts contribute, fork or work around with a recommendation in the closing round, and the developer decides |
      | an external library, met in building   | the lead records the options and takes its recommendation as a `D-n` with its undo; a fork, a new dependency or an upstream contribution is asked |

  Scenario Outline: The demo follows the appetite
    Given the last build stage of a <appetite> EPIC that changed a use case is merged
    When the lead offers the acceptance demo and the developer <choice>
    Then <record> is written to the change's evidence folder
    And only then does the docs stage or the archive follow

    Examples:
      | appetite | choice           | record                                       |
      | SMALL    | skips it         | who skipped it, why and when                 |
      | MEDIUM   | watches it       | what was shown, the verdict and the date     |
      | LARGE    | cannot skip it   | what was shown, the verdict and the date     |

  Scenario Outline: The lead re-runs a gate only on a named trigger
    Given a builder reported its task gate run
    And <situation>
    When the lead takes the task
    Then the lead <action>

    Examples:
      | situation                                                    | action                                                       |
      | the report is complete and agrees with the diff              | commits without re-running any gate                          |
      | the diff adds two tests and the reported count is unchanged  | returns the report and re-runs the tests, naming T1          |
      | a parallel builder touched the same file                     | runs only the tests that file selects and names T2           |
      | a formatting-only fix followed a green gate with its log     | re-runs no test and commits                                  |
      | the one fix pass has just ended                              | runs the full gates once and names the trigger in the commit |

  # epic-delivery-test-gates DEC-7. Spec: Builders own their quality.
  Scenario: Builders in a shared worktree run no test gate
    Given four builders work in parallel in one worktree
    And one of them edits the root conftest.py
    When each builder reports its task
    Then no builder has run a test gate, only its narrow and non-test checks
    And the stage's tests run once, in the lead's full gates at Challenge

  # epic-delivery-test-gates DEC-7, D-4, D-5. Spec: Builders own their quality.
  Scenario Outline: Which builder runs the task gate
    Given <builder>
    When the lead writes its brief
    Then the card's worktree line reads <worktree> and the builder <gate>

    Examples:
      | builder                                                     | worktree                    | gate                                              |
      | three builders work at once in one worktree                 | shared with tasks 1.2, 1.3  | runs narrow and non-test checks only              |
      | the riskiest task named in Prepare runs beside them         | own                         | runs the task gate                                |
      | a task the lead recorded as needing early feedback (D-n)    | own                         | runs the task gate                                |
      | a builder works after another in the same worktree          | own                         | runs the task gate                                |

  # epic-delivery-test-gates DEC-3. Spec: Builders own their quality.
  Scenario: A project with no test selection
    Given a project with no change-based selection whose AGENTS.md names no task gate
    When a builder finishes a task that added one test file
    Then its task gate runs that test file plus the non-test checks

  # epic-delivery-test-gates DEC-2. Spec test-strategy: A check runs only when its result is uncertain.
  Scenario Outline: A check runs only when its result is uncertain
    Given <situation>
    When the next check is due
    Then <outcome>

    Examples:
      | situation                                                   | outcome                                              |
      | a test's last run was green and nothing it reads has changed | it is not re-run; the next scheduled gate is its evidence |
      | a formatting fix follows a green lint run                   | lint may be re-run, and no test is                   |

  # epic-delivery-test-gates DEC-10. Spec: guardrails Waiting.
  Scenario: A gate runs in the background
    Given a builder is about to run its task gate behind the machine's test queue
    When it starts the gate
    Then the gate runs in the background and the builder waits for its completion notice

  # DEC-4; D-3. Spec: Each check runs once, at its moment, with one owner.
  Scenario: Each check runs once in a stage
    Given a stage whose review led to one fix that turned a test red
    When the fixer works
    Then only the failing test is re-run until green
    And the full gates run once after the fix pass, then CI
    And no reviewer re-runs the test suite

  # stage-sessions DEC-9, D-11 (stage 2). Spec epic-delivery: The adversarial tester works by stated methods (removes the requirement "A stage's adversarial tests are distilled").
  Scenario: The tester maps each invariant to its test and no post-hoc sort follows
    Given the PLAN holds three invariants and a stage's builders' tests prove two of them
    When the tester is dispatched
    Then its report names the existing test and its assert for each of the two proven invariants
    And it writes one test, in the capability's feature file, for the third
    And the fix pass sorts no tests and deletes none of the tester's tests except one under the floor

  # harden-checks-and-tests D-53. Spec epic-delivery: The adversarial tester works by stated methods (A stage that changes a parser).
  @manual
  Scenario: The tester writes a round-trip property for a changed parser
    Given a stage that changed a parser and its serialiser, and no test proves the round trip
    When the tester is dispatched
    Then its report has a row for the round-trip property with the Hypothesis test it wrote and whether it passed

  # harden-checks-and-tests D-53. Spec epic-delivery: The adversarial tester works by stated methods (A stage with an OpenAPI contract).
  @manual
  Scenario: The tester runs Schemathesis on an OpenAPI contract
    Given a stage that changed an endpoint of a service that has an OpenAPI contract
    When the tester is dispatched
    Then it runs Schemathesis against that contract and reports the result

  # harden-checks-and-tests D-53. Spec epic-delivery: The adversarial tester works by stated methods (A report without property rows).
  @manual
  Scenario: A report without property rows is returned
    Given a tester's report on a Python stage lists tests and has no property rows
    When the lead reads it
    Then the lead returns it as incomplete and re-runs nothing

  # harden-checks-and-tests D-53. Spec epic-delivery: The adversarial tester works by stated methods (A stage without Python code).
  @manual
  Scenario: A stage without Python code gets edge cases by hand
    Given a stage that changed only skill files
    When the tester is dispatched
    Then its report says no property-based method applied and lists the edge cases it tried

  # harden-checks-and-tests D-53. Spec epic-delivery: The adversarial tester works by stated methods (An invariant already proven).
  @manual
  Scenario: The tester writes nothing for an invariant a test already proves
    Given the builder's test "test_order_total_is_never_negative" already asserts the invariant "an order total is never negative"
    When the tester is dispatched
    Then it writes no test for that invariant
    And its report's row names that test and its assert

  Scenario Outline: Builders work through the code tools, not the shell
    Given a builder on a programming task in a session that <has>
    When it needs to <need>
    Then it uses <tool>

    Examples:
      | has                       | need                                   | tool                                                         |
      | Serena and ast-grep       | find and replace a function's body     | Serena, never sed or a python heredoc                        |
      | Serena and ast-grep       | change one call pattern in many files  | an ast-grep rewrite                                          |
      | Serena and ast-grep       | read a file                            | the CLI's file read tool, never cat or head                  |
      | Serena and ast-grep       | count failures in the test output      | a grep in the pipe, since no file is read or edited          |
      | neither Serena nor ast-grep | find a symbol's callers              | grep, and its report says the tools were unavailable         |

  Scenario: Questions go out in one round
    Given the lead holds three open questions, none depending on another's answer
    When it asks the developer
    Then it asks all three in one round, each with its options and one recommended

  Scenario: A small PLAN stops at its gap check
    Given a SMALL PLAN scored below 9 and its gap check left a listed gap open
    When the planner reports
    Then the remaining gaps go to the developer in one round with a recommendation each
    And an accepted gap is recorded as a decision before the PLAN proceeds

  Scenario Outline: Docs owed after acceptance
    Given an accepted EPIC that <changed>
    When the lead closes the build stages
    Then <next>

    Examples:
      | changed                                         | next                                                 |
      | changed installation                            | the docs stage runs before the archive               |
      | changed none of use case, architecture, install or user-facing behaviour | the lead records "no docs owed" and archives |

  # stage-sessions DEC-8; D-7, D-8 (stage 2). Spec: The loop scales with the appetite (The verifier reads narrowly).
  Scenario: The verifier reads narrowly
    Given a MEDIUM stage whose fix pass changed 30 lines and whose review run accepted two findings
    When the verifier runs after the fix pass
    Then it reads the 30-line fix diff, the two accepted findings and the brief items
    And it does not read the stage's full diff

  # stage-sessions DEC-8; D-8 (stage 2). Spec: The loop scales with the appetite (Traceability sits in the correctness lens).
  Scenario: Traceability sits in the correctness lens
    Given a brief item of a MEDIUM stage has no change or no test in the diff
    When the `correctness` run reviews the stage
    Then it reports the item as a finding
    And the verifier does not re-read the stage to find it

  # stage-sessions DEC-8; D-7 (stage 2). Spec: The loop scales with the appetite (A small stage of a large EPIC).
  Scenario: A small stage of a large EPIC has no review run, so the verifier also reads the diff
    Given a stage of a VERY LARGE EPIC that is not its last adds 90 lines outside tests and docs
    And no risk is recorded and no security surface is touched
    When the lead runs the stage
    Then no review run is dispatched
    And the PR body says "review: skipped (small stage)" with the count
    And the verifier runs and also reads the stage diff

  # stage-sessions DEC-6; D-6, D-15 (stage 2). Spec: Each check runs once, at its moment, with one owner (Impact and change check).
  Scenario: No impact at stage start or before the commit
    Given a stage of three tasks whose `tasks.md` lines carry their impact lines
    When the lead prepares the stage and later commits it
    Then it runs no "impact" at the start and no "detect_changes" before the commit
    And each brief carries its task's impact lines, at most ten, copied from "tasks.md"

  # stage-sessions DEC-6; D-6 (stage 2). Spec: Each check runs once, at its moment, with one owner (A builder wants the blast radius).
  Scenario: A builder wants the blast radius
    Given a builder needs the impact of a symbol it changes
    When it looks for it
    Then it reads it from the brief
    And it calls no GitNexus tool

  # stage-sessions DEC-5; D-9 (stage 2). Spec: One task per brief (Three small tasks).
  Scenario: Three small tasks go to one builder
    Given a stage has three consecutive tasks marked "· small 40", "· small 50" and "· small 30"
    When the lead writes the briefs
    Then it sends one brief with the three tasks to one builder
    And the builder's report holds three sections

  # stage-sessions DEC-5; D-9 (stage 2). Spec: One task per brief (A bundle over the limit).
  Scenario: A bundle over the limit is split
    Given the sum of "n" of the marked tasks bundled so far is 150
    And the next marked task says "· small 20"
    And "small_stage.max_added_lines" is 150
    When the lead writes the briefs
    Then the next task goes to a new builder

  # stage-sessions DEC-5; D-9 (stage 2). Spec: One task per brief (The riskiest task stands alone; An unmarked task).
  Scenario Outline: A riskiest or unmarked task has its own builder
    Given a stage whose <task> sits between two tasks marked "· small"
    When the lead writes the briefs
    Then that task has its own builder
    And the marked tasks do not bundle with it

    Examples:
      | task                       |
      | riskiest task              |
      | task with no small mark    |

  # stage-sessions DEC-5; flow-delivery D-6. Spec: One task per brief (A long brief).
  Scenario: A long brief is noted and not interrupted
    Given a builder's run took three times "task_target_minutes"
    When the lead writes the hand-over note
    Then the note lists the run under Open
    And the run was not interrupted
