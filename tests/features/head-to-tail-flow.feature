Feature: The flow from discovery to delivery asks once and keeps its records current
  The fixes of the change head-to-tail-flow.

  # Proved by: tests/test_head_to_tail_text.py::test_what_is_out_of_scope_is_not_offered_again
  Scenario: what is out of scope is not offered again
    Given a person who put something out of scope
    When requirements are elicited
    Then no limit is added to it, it is not asked again or offered as an option, and a gap it leaves is stated

  # Proved by: tests/test_head_to_tail_text.py::test_a_told_topic_is_not_asked_in_the_round
  Scenario: a told topic is not asked in the round
    Given a person who has already told one of the topics of the question round
    When discovery sends the round
    Then that topic, or the told part of it, gets no question, is read back as a claim to confirm, and the other open topics are still asked

  # Proved by: tests/test_head_to_tail_text.py::test_a_confirmed_claim_is_not_asked_again_before_the_fate_question
  Scenario: a confirmed claim is not asked again before the fate question
    Given a person who has confirmed a claim or accepted a screen
    When discovery shows the rows before the fate question
    Then they are not asked about it again

  # Proved by: tests/test_head_to_tail_text.py::test_the_architecture_page_does_not_write_a_recorded_fact_again
  Scenario: the architecture page does not write a recorded fact again
    Given a purpose or an out of scope list that is already recorded
    When the architecture page is written
    Then the page points to the record and does not write the fact again

  # Proved by: tests/test_head_to_tail_text.py::test_a_scaffolded_architecture_page_asks_for_no_recorded_fact_again
  Scenario: a scaffolded architecture page asks for no recorded fact again
    Given a new project with a scaffolded architecture page
    When the page is filled in
    Then its prompts ask for no purpose or out of scope fact that is already recorded

  # Proved by: tests/test_head_to_tail_text.py::test_shaping_does_not_ask_what_is_already_answered
  Scenario: shaping does not ask what is already answered
    Given a question that a record or the person already answers
    When the work is shaped
    Then the answer is taken from there and the person is not asked to tell it again

  # Proved by: tests/test_head_to_tail_text.py::test_a_recorded_no_go_is_cited
  Scenario: a recorded no-go is cited
    Given something left out of the work that is already recorded
    When the work is shaped
    Then the shape cites the record and does not write it again

  # Proved by: tests/test_head_to_tail_text.py::test_a_waiting_message_says_what_comes_next
  Scenario: a waiting message of shaping says what comes next
    Given work that is being shaped
    When shaping waits for the person
    Then the message says where the work stands, what comes next and the options

  # Proved by: tests/test_head_to_tail_text.py::test_every_module_and_http_server_has_a_row
  Scenario: every module and HTTP server has a row, an empty package and the start command included
    Given a product with an empty package, a start command and an HTTP server without a specification
    When a change plans the architecture records
    Then it lists the product package's folder and plans a row for each module or package in it
    And the start command gets its own row
    And it plans a row for every HTTP server that has none

  # Proved by: tests/test_head_to_tail_text.py::test_the_records_rule_points_to_the_rows_a_change_plans
  Scenario: the records rule points to the rows a change plans
    Given a change that adds a module or a server
    When the rule for the architecture records is read
    Then it points to the rows the change plans

  # Proved by: tests/test_head_to_tail_text.py::test_planning_lists_the_architecture_rows_and_the_gate_looks_for_them
  Scenario: planning lists the architecture rows and the gate looks for them
    Given a repository with architecture tables and a change that adds, changes or removes a component or an interface
    When the texts for deriving and gating a PLAN are read
    Then planning asks to name each of them with its row, or with what writes or deletes the row
    And the gate asks to report one that is not named with its row

  # Proved by: tests/test_head_to_tail_text.py::test_a_refused_hand_written_importlinter_is_replaced_in_the_same_change
  Scenario: a refused hand-written importlinter is replaced in the same change
    Given a scaffold with a hand-written .importlinter
    When a components row gets a package and the layer check refuses the file
    Then its own rules go into the table and the file is derived again in the same change

  # Proved by: tests/test_head_to_tail_text.py::test_the_seed_of_a_promotion_asks_nothing_already_confirmed
  Scenario: the seed of a promotion asks nothing already confirmed
    Given a promotion whose content the person has confirmed
    When discovery has written the seed
    Then it names the derived part as derived, asks the business user about it and a new point only, and records approval only on an explicit yes

  # Proved by: tests/test_head_to_tail_text.py::test_shaping_states_a_known_check_and_does_not_ask_about_it
  Scenario: shaping states a known check and does not ask about it
    Given a check or an invariant that is already known
    When shaping interviews the person
    Then it states it as taken and asks one open question for what it does not know
