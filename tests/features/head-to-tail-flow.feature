Feature: The flow from discovery to delivery asks once and keeps its records current
  The fixes of the change head-to-tail-flow.

  # Proved by: tests/test_head_to_tail_text.py::test_a_told_topic_is_not_asked_in_the_round
  Scenario: a told topic is not asked in the round
    Given a person who has already told one of the topics of the question round
    When discovery sends the round
    Then that topic is not asked and is read back as a claim to confirm

  # Proved by: tests/test_head_to_tail_text.py::test_a_confirmed_claim_is_not_asked_again_before_the_fate_question
  Scenario: a confirmed claim is not asked again before the fate question
    Given a person who has confirmed a claim or accepted a screen
    When discovery shows the rows before the fate question
    Then they are not asked about it again
