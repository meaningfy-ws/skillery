# Traces to: openspec/changes/archive/2026-12-23-product-discovery/proposal.md Demo, DEC-1, DEC-2, DEC-5, DEC-6, DEC-10; design.md D-4, D-12; tasks.md 4.1.
# Draft for task 3.5, which copies it to tests/manual/. The owner runs it after stage 3 merges;
# nothing binds the steps. Each run (scenario, pass or fail, date, environment) is recorded in the
# change's evidence/acceptance.md.
# The one-session rule traces to: openspec/changes/one-session-discovery/specs/product-discovery/spec.md,
# design.md D-1 to D-5 and INV-1. A person in a business or engineering role runs its scenarios; each
# run is recorded in that change's evidence/acceptance.md.
# The resume of added screens and answered items traces to: design.md D-2, D-3;
# evidence/decisions-log.md D-8; tasks.md 1.8.
@manual
Feature: A business user talks a product into a prototype and a seed
  The owner plays the business user and brainstorms a feature of two screens.

  Rule: The brainstorm leaves a prototype, records and a seed

    Background:
      Given a sample project scaffolded in /tmp with an architecture folder, a model and its example instances
      And the record check is run directly against this repository's quality/architecture-records/records.yaml

    Scenario: Nothing is written before the go
      When the owner has described the feature and has not yet said go
      Then the change's folder holds no new or changed file

    Scenario: The story is written after the go
      When the owner confirms the read-back and says go
      Then the story is in the change's inputs folder in his own words

    Scenario: A missing field is asked for, not invented
      Given a screen that needs a field the owner has not mentioned
      When the agent reaches that screen
      Then it asks him about the field before showing it

    Scenario: Nothing unasked is shown
      When the owner tries each screen of the prototype
      Then each message, state and navigation behaviour he meets is one he said or approved

    Scenario: A requested change is seen at once
      Given the prototype runs on data from the model's example instances
      When the owner asks for a change to a screen
      Then he sees the change in the running prototype
      And the three gates pass

    Scenario: A promotion leaves records and a seed
      When the owner approves the records
      Then he is asked one fate question: discard, promote or drop
      When he promotes, giving both the content approval and the promotion approval
      Then two planned screen rows, each citing a use case and read by him, pass the record check
      And inputs/seeds/prototype.md holds every section of the seed form, the fate decision among them
      And the change's decisions log holds the fate decision and names each file changed under the architecture folder
      And, where the project has the page-read target, he is asked to read the architecture page before a reading is recorded

    Scenario: Discovery is merged before the EPIC is shaped
      Given the owner has promoted the prototype
      When he asks to shape the EPIC
      Then he is told that the rows and the seed are merged first, in a pull request without a proposal

    Scenario: A field the model lacks goes to the fit test
      Given the model is imported from another repository
      And a screen shows a field the owner asked for and no model class carries
      When the owner promotes the prototype
      Then the seed lists that field as sent to the fit test

    Scenario: A project without an architecture folder gets no records
      Given the architecture folder has been removed from the sample project before the brainstorm
      When the owner promotes the prototype
      Then the project still has no architecture folder
      And the seed describes the screens and UX decisions in words, headed "no records at this tier"

  Rule: Discovery is one session with one question round
    The person plays the business user on the trial case.

    Background:
      Given a sample project with an architecture folder

    Scenario: A go with a correction is not yet a go
      When the person answers the read-back with a correction
      Then only the corrected claim is confirmed again and no file is written

    Scenario: One round before the first screen
      Given the project has no model
      When the person answers the round and says go on the read-back
      Then the next message that waits for them shows the first screen

    Scenario: An unanswered question stays open
      Given the person left one asked item unanswered
      When the read-back is given
      Then the item is listed as open and asked at the screen that needs it

    Scenario: What is already recorded is not asked again
      Given the project holds a model with examples and a use case for the feature
      When the round is asked
      Then it asks only what they do not answer and the read-back names them

    Scenario: Two confirmed values cannot both be recorded
      Given the person said go on example values that contradict each other
      When the model check fails
      Then they are asked about that claim only

    Scenario: Nothing can be built yet
      Given answers from which no screen can be listed
      When the read-back is given
      Then it asks only what the first screen needs

    Scenario: A finished session leaves every record
      When the session reaches the approval
      Then every record of EPIC DEC-2 exists and the record check reports no finding

    Scenario: One screen per turn
      Given a confirmed list of three screens
      When the first is ready
      Then only that screen is shown, as screen 1 of 3

    Scenario: A screen correction reaches its record
      When the person says on a screen that a step of the use case is wrong
      Then the use case is updated in that turn and the message says so

    Scenario: A resumed session
      Given the session stopped after the first screen was accepted
      When it is resumed
      Then the message says what is recorded and what comes next, and asks no answered question

    Scenario: A resume keeps added screens and answered items
      Given the person added a screen and answered an open item, and the session then stopped
      When it is resumed
      Then the story file holds both, and before the next screen the message counts the added screen and does not ask the item again

    Scenario Outline: Every pause says where we are
      When the session waits for the person at <pause>
      Then the message says where it stands, what comes next and the options

      Examples:
        | pause               |
        | the round           |
        | the read-back       |
        | a blocking question |
        | a screen            |
        | the approval        |
        | the fate question   |
        | a resumed session   |

  # Traces to: openspec/changes/static-page-medium/features/static-mock.feature (task 2.2).
  Rule: A business user sees screens as static pages

    Background:
      Given a sample project with an architecture folder, a model and its example instances
      And a feature of two screens

    Scenario: The medium is offered with its options
      Given the owner has named no medium and the project has no prototype
      When the one question round is asked
      Then it names static and React, what each needs, and which it recommends and why
      And it installs nothing before the owner answers

    Scenario: A static screen is tested after it is seen
      Given the owner said go with the medium static and has seen the first screen
      When the agent sets up the browser test
      Then it says what it installs before installing it
      And it reports the test's result before it calls the screen ready

    Scenario: A failed or missing test is reported with the next step
      Given a machine where the test cannot be installed
      When the first static screen is shown
      Then the agent says the screen is untested, what is needed, and that nothing is promoted yet

    Scenario: A static screen opens from disk with the model's data
      When the owner says go on a read-back that holds the medium static
      Then one command prepares the data and the first screen opens as a file
      And every value shown from the model is one of its example instances

    Scenario: Each screen ends with what comes next
      Given a static screen is shown
      When the owner asks for two changes in one message
      Then the reply says what changed, what comes next and the options

    Scenario: A failed model step is reported with the next step
      Given the medium is static and an example instance breaks the model
      When the agent prepares the data
      Then it names the instance file, asks what to do, and types no row in its place

    Scenario: Changing the medium is confirmed
      Given an approved static screen
      When the owner asks to see it against a real backend
      Then the agent says the screens are rebuilt in React and asks before it deletes the static mock

    Scenario: Discard says what remains
      Given an approved static screen
      When the owner's fate decision is discard
      Then the agent says the prototype is deleted and the story stays

    Scenario: The seed names the medium
      Given an approved static screen
      When the owner promotes the static mock
      Then the seed says the medium is static and lists each domain's operations

  # Traces to: openspec/changes/prototype-first-workflow/proposal.md Demo, DEC-2, DEC-3, DEC-4;
  # design.md INV-1, INV-2.
  Rule: The narrative is drafted into requirements and a model

    Scenario: The narrative becomes a plain-words draft
      Given the owner has told a story that names no class and no field
      When the agent reads it back, after the one question round
      Then he reads the terms, example records, the needs heard and a diagram of the model
      And he sees no LinkML and was asked to define no term
      And the message says it is an unreviewed draft, what comes next and the options
      And nothing is yet written in the change's folder

    Scenario: A diagram correction changes the model
      Given the draft and its diagram have been shown
      When the owner adds one thing and removes another, in his own words
      Then a new diagram shows both changes
      And after the go the draft trace check passes and his words are in the words file

    Scenario: An existing model is in the diagram
      Given the project already has a model
      When the agent drafts from a story that adds one thing to it
      Then the diagram shows the old things and the new one

    Scenario: A project without an architecture folder
      Given the project has no architecture folder
      When the owner says go
      Then no record row is written and the model is inside the prototype folder
      And the needs heard are in the story file

    Scenario: A promotion needs the model review
      Given the model was drafted from the story
      When the owner promotes the prototype
      And the technical owner has not reviewed the model
      Then nothing is promoted and the agent asks for the review

    Scenario: A need the story does not state is asked
      Given the owner's story says nothing about who may see the data
      When the agent drafts from it
      Then the one question round asks who may see the data
      And no driver is written for it before the owner answers

    Scenario: A screen correction changes the model
      Given the model was drafted from the story and a screen is shown
      When the owner corrects the screen in a way that changes the model
      Then the same message shows the new diagram and asks no new question round
