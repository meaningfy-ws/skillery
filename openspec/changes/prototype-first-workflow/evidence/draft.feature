# Draft for task 3.1, which appends these scenarios to tests/manual/product-discovery.feature.
# Traces to: proposal.md Demo, DEC-2, DEC-3, DEC-4; design.md INV-1, INV-2.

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
