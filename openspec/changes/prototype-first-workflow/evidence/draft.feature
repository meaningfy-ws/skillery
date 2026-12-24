# Draft for task 3.1, which appends these scenarios to tests/manual/product-discovery.feature.
# Traces to: proposal.md Demo, DEC-2, DEC-3, DEC-4; design.md INV-1, INV-2.

  Scenario: The narrative becomes a plain-words draft
    Given the owner has told a story that names no class and no field, and said go
    When the agent has drafted from it
    Then he reads what the tool keeps track of, example records and the needs heard
    And he sees no schema text and was asked to define no term
    And the reply says what was drafted, that it is unreviewed, what comes next and the options
    And the draft trace check passes on the drafted model

  Scenario: A redraft keeps the sources and says where he is
    Given a draft has been shown
    When the owner corrects one thing in it
    Then the model changes, the check passes again
    And the reply says what changed, what comes next and the options

  Scenario: A project without an architecture folder
    Given the project has no architecture folder
    When the agent has drafted from the story
    Then no record row is written and the model is under prototype/model
    And the needs heard are in the story file

  Scenario: A promotion needs the model review
    Given the model was drafted from the story
    When the owner promotes the prototype
    And the technical owner has not reviewed the model
    Then nothing is promoted and the agent asks for the review
