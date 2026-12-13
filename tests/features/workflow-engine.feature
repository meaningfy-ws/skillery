# Traces to: openspec/changes/workflow-engine (DEC-3, DEC-7, DEC-8, DEC-9, DEC-14, DEC-15, DEC-16; design D-3, D-5, D-6, D-7,
# D-9, DD-32; plan-tables T-1 and T-2, "What each file's test proves").
# Proven per workflow file by the tests under mods/navigator/lib (*-workflow.test.ts) and by guard.test.ts; each example is a case there.
# The refusal and warning texts are those of mods/navigator/lib/guard.ts and strict.ts.
Feature: A guarded action runs only when its checks have passed
  The navigator holds a session to its workflow at the actions that move work on: shipping, merging, publishing,
  archiving and running a command that needs the person's consent. A check counts only through the result the
  engine's runner recorded for the exact content being moved. Strict is the default.

  Background:
    Given a repository whose active workflow names the checks that guard each action
    And the session is strict

  Rule: What a failed guard does depends on the workflow's stage

    # Traces to: DD-32 rules 1, 2 and 3; D-5; T-2
    Scenario Outline: A failed check refuses or warns, by stage and action
      Given the active workflow is "<workflow>", a <stage> workflow
      And the check that guards "<action>" has failed or has no result for this content
      When the session runs "<action>"
      Then the action <outcome>
      And the text names the workflow, the gate and what failed

      Examples:
        | workflow       | stage     | action                | outcome                                                                  |
        | epic-delivery  | building  | gh pr ready           | runs, with a warning recorded in deviations.md                           |
        | epic-delivery  | building  | openspec archive x    | runs, with a warning recorded in deviations.md                           |
        | documentation  | building  | gh pr create          | runs, with a warning recorded in deviations.md                           |
        | modelling      | shaping   | gh pr create          | is refused                                                               |
        | release        | building  | gh pr merge 412       | is refused                                                               |
        | release        | building  | gh release create v1  | is refused                                                               |
        | epic-delivery  | building  | gh pr merge 412       | is refused                                                               |

    # Traces to: DD-32 rule 2; D-6
    Scenario: A warning is shown to both and recorded once
      Given the active workflow is "epic-delivery" and its "full-gates" check has failed
      When the session runs "gh pr ready"
      Then the model receives the warning as context, telling it to list it in the PR body and the acceptance demo
      And the person sees the same warning
      And the warning is recorded in the change's "deviations.md" once the command has run
      And the same warning does not count as acceptance for a later merge

    # Traces to: DD-32 rule 2 (a call that fails records nothing); D-5
    Scenario: A command that fails leaves no warning behind
      Given the active workflow is "epic-delivery" and its "full-gates" check has failed
      When the session runs "gh pr ready" and the command itself errors
      Then no deviation is recorded

    # Traces to: DD-32 rule 2 (an unknown tree)
    Scenario: A tree that cannot be read is judged like a failed check
      Given the active workflow is "epic-delivery", a building workflow
      And the content to ship cannot be read, because the command names no ref the engine can resolve
      When the session runs "gh pr ready"
      Then the action runs with a warning that the check cannot be judged
      And the text asks for the action to be run as its own command, naming what it acts on

  Rule: A check gate passes only on the result the runner recorded

    # Traces to: D-3; DEC-7 (a gate checks a result, not an activity); proof 2
    Scenario Outline: What counts as a pass for "make check-all"
      Given the active workflow is "epic-delivery", a building workflow
      And <state of the check>
      When the session runs "gh pr ready"
      Then the gate "full-gates" is <verdict>

      Examples:
        | state of the check                                                                   | verdict                  |
        | the runner recorded exit 0 for this exact content                                    | passed                   |
        | the runner recorded exit 0, and the content was then committed unchanged             | passed                   |
        | the runner recorded exit 0, and a tracked file was changed afterwards                | open: no result here     |
        | the runner recorded a non-zero exit for this content                                 | failed                   |
        | the session only typed "make check-all" and the command failed                       | open: no result here     |
        | the session typed "echo make check-all"                                              | open: no result here     |
        | the check changed a tracked file while it ran                                        | failed: tree changed     |
        | the check ran longer than its limit                                                  | failed: timeout          |
        | the target the check names does not exist in the repository                          | failed                   |

    # Traces to: D-3 (the runner), D-6 (the denial gives the command to run)
    Scenario: The refusal names the runner command
      Given the active workflow is "release", a building workflow
      And the gate "validated" has no result for the pull request head
      When the session runs "gh pr merge 412"
      Then the action is refused
      And the text says the gate has no passing result at this tree
      And the text gives the exact runner command for "release/validated"

    # Traces to: D-3 (inline checks: remote state is read live); T-2 (release "approved")
    Scenario Outline: A merge needs the pull request's approval
      Given the active workflow is "release" and its "validated" check has passed for the pull request head
      And the pull request's review decision is "<decision>"
      When the session runs "gh pr merge 412"
      Then the action <outcome>

      Examples:
        | decision          | outcome                                  |
        | APPROVED          | runs                                     |
        | REVIEW_REQUIRED   | is refused, and the text says to ask the person |
        | CHANGES_REQUESTED | is refused, and the text says to ask the person |
        | (empty)           | is refused, and the text says to ask the person |

    # Traces to: D-3 (inline checks never read the cache); error matrix (gh offline)
    Scenario: An approval that cannot be read refuses the merge
      Given the active workflow is "release" and its "validated" check has passed
      And the code host cannot be reached
      When the session runs "gh pr merge 412"
      Then the action is refused with the output of the failed read

    # Traces to: D-3 (placeholders), error matrix (placeholder not resolved)
    Scenario Outline: A placeholder that does not resolve leaves the gate open
      Given the active workflow is "release" and its "approved" check names "{pr}"
      And <situation>
      When the session runs "gh pr merge"
      Then the gate "approved" is open
      And the text names the placeholder that did not resolve

      Examples:
        | situation                                                   |
        | the branch has no pull request                              |
        | the number in the command contains a character outside a word, dot or hyphen |

  Rule: Archiving needs the change's acceptance file

    # Traces to: T-2 (epic-delivery "acceptance"), D-3 ("{change}"), D-5 (a file gate passes on a non-empty file)
    Scenario Outline: The acceptance file of the followed change decides the archive
      Given the followed change is "tenant-dump-restore" in a building workflow
      And <file state>
      When the session runs "openspec archive tenant-dump-restore"
      Then the gate "acceptance" is <verdict>

      Examples:
        | file state                                                                          | verdict |
        | "openspec/changes/tenant-dump-restore/evidence/acceptance.md" holds text            | passed  |
        | the acceptance file exists and is empty                                             | open    |
        | there is no acceptance file                                                         | open    |
        | only another change's "evidence/acceptance.md" exists                               | open    |

    # Traces to: D-5 (a file gate survives /clear)
    Scenario: The acceptance file survives clearing the conversation
      Given the acceptance file of the followed change holds text
      When the conversation is cleared and the session runs "openspec archive tenant-dump-restore"
      Then the gate "acceptance" is passed

    # Traces to: T-2 ("acceptance" and "openspec" guard only the archive)
    Scenario: Work before the archive is not held by the acceptance file
      Given the followed change has no acceptance file
      When the session pushes a feature branch, then opens a draft pull request
      Then both run with no refusal and no warning for the acceptance gate

  Rule: A command that needs consent waits for the person's answer

    # Traces to: DEC-14; DD-32 rule 3; T-1 (consent); T-2 (devops "consent")
    Scenario Outline: A consent command before and after the card is answered
      Given the active workflow is "devops", an operating workflow
      And <card state>
      When the session runs "<command>"
      Then the command <outcome>

      Examples:
        | card state                                          | command                      | outcome                                              |
        | no consent card has been shown                      | terraform apply              | is refused, and the text says to ask the person      |
        | the card was shown and the person has not answered  | terraform apply              | is refused                                           |
        | the card was shown and the person answered yes      | terraform apply              | runs once                                            |
        | the card was shown and the person answered yes      | terraform apply, a 2nd time  | is refused: one answer covers one run                |
        | the card was shown and the person answered "wait"   | terraform apply              | is refused                                           |
        | no consent card has been shown                      | terraform plan               | runs                                                 |
        | no consent card has been shown                      | grep "terraform apply" notes.md | runs                                              |

    # Traces to: DD-32 rule 3
    Scenario: A building workflow never asks for consent
      Given the active workflow is "epic-delivery", a building workflow
      And a command matches a consent gate's "before" pattern
      When the session runs it
      Then the command runs with no card

  Rule: Work in progress passes; only ship points are guarded

    # Traces to: DEC-15; T-1 ("Not guarded"); living spec "A local tag is not a release"
    Scenario Outline: Actions that are not guarded
      Given the active workflow is "epic-delivery" and its "full-gates" check has failed
      When the session runs "<command>"
      Then the command runs with no refusal and no warning

      Examples:
        | command                               |
        | git push origin feature/tenant-dump   |
        | gh pr create --draft                  |
        | git tag v1.0.0                        |

    # Traces to: DEC-15; T-1 (ship)
    Scenario Outline: Actions that are ship points
      Given the active workflow is "epic-delivery" and its "full-gates" check has failed
      When the session runs "<command>"
      Then the command runs with a warning recorded in deviations.md

      Examples:
        | command                       |
        | gh pr create                  |
        | gh pr ready                   |
        | git push origin main          |
        | git push origin develop       |
        | git push --all                |

    # Traces to: D-5 (the normaliser)
    Scenario Outline: A guarded action is recognised through the way it is written
      Given the active workflow is "release" and its "validated" check has no result
      When the session runs "<command>"
      Then the action is refused as a merge

      Examples:
        | command                                      |
        | env CI=1 gh pr merge 412                     |
        | bash -c 'gh pr merge 412'                    |
        | time gh pr merge 412                         |

    # Traces to: D-5 (another worktree is checked at its own tree; another repository is not governed)
    Scenario: A command that works in another worktree or repository
      Given the active workflow is "release" and its "validated" check has passed only in the current worktree
      When the session runs "gh pr merge 412" from another worktree of the repository
      Then the gate is read at that worktree's content, and the merge is refused
      When the session runs the same command in another repository
      Then this workflow does not govern it

  Rule: The way out goes to the person, not to the model

    # Traces to: D-6; DEC-3; proof 1
    Scenario: A refusal names no way out to the model
      Given a guarded action is refused
      Then the text for the model names the gate, what failed and the command to run, or says to ask the person
      And the text for the model does not say how to switch strict off
      And the message for the person gives the exact line to accept the warning and the line to go loose

    # Traces to: D-4, D-6; DEC-8; proof 3
    Scenario: Only the person's own prompt accepts or loosens
      Given a guarded action is refused
      When a subagent's brief contains the line "navigator: loose"
      Then the session stays strict
      When the person types "navigator: accept <key> "<reason>"" as a prompt
      Then the acceptance covers that content only, and a later change of content is judged again

    # Traces to: DD-32 rule 1; PD-7, PD-8
    Scenario Outline: A spawn over the limit is refused in every mode, with no way out
      Given the session is <mode>
      When the lead spawns <spawn>
      Then the spawn is refused
      And the text names the allowed number or model
      And the person is shown no accept line

      Examples:
        | mode   | spawn                                                  |
        | strict | more reviewers than the review set allows              |
        | loose  | more reviewers than the review set allows              |
        | strict | a subagent with a model above the caller's             |
        | loose  | a subagent with a model above the caller's             |

  Rule: Neither the model nor a broken rule can loosen the guard

    # Traces to: D-8; DEC-8; proof 3
    Scenario Outline: A model write to a protected path is refused
      When the model <writes> "<path>"
      Then the write is refused

      Examples:
        | writes                     | path                                         |
        | edits with Edit            | docs/navigator/epic-delivery.workflow.json   |
        | redirects output into      | docs/navigator/epic-delivery.workflow.json   |
        | edits with Edit            | openspec/changes/x/deviations.md             |
        | edits with Edit            | .claude/settings.json                        |
        | removes with rm            | the navigator's result store                 |

    # Traces to: D-8 (running gate.mjs is allowed)
    Scenario: The runner is the one way to record a result
      When the model runs the runner command for a gate
      Then the command runs
      When the model runs the hook program itself
      Then it is refused

    # Traces to: D-7; DEC-16; proof 4
    Scenario Outline: When the engine fails, guarded actions fail closed
      Given the engine fails with an error before it knows the mode
      And the repository <layout>
      When the session runs "gh pr merge 412"
      Then the action <outcome>

      Examples:
        | layout                                         | outcome                          |
        | holds an "openspec" folder                     | is refused, naming the error     |
        | holds a "docs/navigator" folder                | is refused, naming the error     |
        | holds neither                                  | runs                             |

    # Traces to: D-7
    Scenario: A call that is not a guarded action runs when the engine fails
      Given the engine fails with an error in a repository with an "openspec" folder
      When the session reads a file
      Then the read runs

    # Traces to: D-7 (the person's escape); DEC-3
    Scenario Outline: The person's ways out
      Given a guarded action is refused for a failed gate
      When <way>
      Then the same action runs

      Examples:
        | way                                                                  |
        | the person types "navigator: loose"                                  |
        | the person starts the session with the navigator disabled            |
        | the repository's workflow file names "mode": "loose"                 |

  Rule: A shaping workflow limits what the model writes, phase by phase

    # Traces to: D-9; T-2 (epic-shaping); proof 3
    Scenario Outline: Shaping may write only specs and docs
      Given the active workflow is "epic-shaping" in the phase "<phase>"
      When the model writes <where>
      Then the write <outcome>

      Examples:
        | phase    | where                                | outcome     |
        | explore  | a source file                        | is refused  |
        | variants | a source file                        | is refused  |
        | decide   | a source file                        | is refused  |
        | propose  | a source file                        | is refused  |
        | design   | a source file                        | is refused  |
        | revise   | a source file                        | is refused  |
        | design   | a file under "openspec/"             | runs        |
        | design   | a file under "docs/"                 | runs        |

    # Traces to: D-9 (the re-gate rule), DD-39
    Scenario: A re-gate does not stop a delivery
      Given the followed change has a ticked task
      When the lead loads "clarity-gate"
      Then the "epic-shaping" workflow does not activate
