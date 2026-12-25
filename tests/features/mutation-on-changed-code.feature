# Traces to: openspec/changes/mutation-on-changed-code/specs/ (epic-delivery, test-suite-care), DEC-12.
# Each scenario's header names the automated test that proves it. The tester's and the lead's
# behaviour is proven only as far as the text of the brief.
Feature: A Critical project learns which changed lines its tests do not check
  The adversarial tester runs mutation on the changed code, outside every gate, and ends each
  survivor as killed, equivalent or open.

  # Proved by: tests/test_mutate_changed.py::test_prints_exactly_the_survivors_on_the_changed_lines
  Scenario: A test that asserts too little
    Given a stage changed one domain function and its only test asserts just the type of the result
    When "make mutate-changed" runs
    Then the output names a survivor on the changed line of that function

  # Proved by: tests/test_mutate_changed.py::test_prints_exactly_the_survivors_on_the_changed_lines
  Scenario: A test that asserts the value
    Given a stage changed a domain function whose test fails on every mutant of the changed line
    When "make mutate-changed" runs
    Then standard output holds no line for that function
    And standard error counts those mutants as killed

  # Proved by: tests/test_mutate_changed.py::test_every_survivor_is_one_line_on_an_added_line_in_each_layer
  Scenario: A mutant that spans lines
    Given a condition written over three changed lines
    When a mutant of it survives
    Then the output holds exactly one line for that mutant

  # Proved by: tests/test_mutate_changed.py::test_every_survivor_is_one_line_on_an_added_line_in_each_layer
  Scenario: A survivor on an unchanged line
    Given a changed module holds a function the stage did not touch
    When a mutant of that function survives
    Then the output holds no line for that mutant

  # Proved by: tests/test_mutate_changed.py::test_nothing_changed
  Scenario: Nothing changed
    When no module differs between BASE and HEAD
    Then standard output is empty, standard error counts no changed file and the target exits 0

  # Proved by: tests/test_mutate_changed.py::test_names_the_files_no_unit_folder_covers
  Scenario: A changed file without unit tests
    When a changed module sits in a layer that has no unit test folder
    Then standard error names the file as untested

  # Proved by: tests/test_mutate_changed.py::test_mutants_that_all_time_out_are_undecided
  Scenario: Every mutant times out
    When no mutant of the changed lines can be decided within its time limit
    Then standard error counts them as undecided

  # Proved by: tests/test_mutate_changed.py::test_a_comment_only_change_has_nothing_to_mutate
  Scenario: A change with nothing to mutate
    When only a comment changed in a module
    Then standard error counts the file and no mutant, and the target exits 0

  # Proved by: tests/test_mutate_changed.py::test_a_red_layer_is_a_failure_even_after_another_layer_has_survivors
  Scenario: A red baseline
    When a changed layer's own tests fail before any mutant is applied
    Then standard error holds one line naming the layer
    And standard output is empty and the target exits non-zero

  # Proved by: tests/test_mutate_changed.py::test_source_that_differs_from_the_head_is_a_failure
  Scenario: Source that moved past the range
    When a source file in the working tree differs from HEAD of the range
    Then no mutant is run, standard error names the file and the target exits non-zero

  # Proved by: tests/test_mutate_changed.py::test_a_run_leaves_the_tree_as_found
  Scenario: The working tree after a run
    When a run ends, or is interrupted
    Then "git status --porcelain" shows no change to a source file

  # Proved by: tests/test_mutate_changed.py::test_no_gate_runs_the_optional_targets
  Scenario: The full gates
    When "make check-all" runs in a Script, Standard or Critical project
    Then no mutation or beartype step runs

  # Proved by: tests/test_mutation_text.py::test_tester_brief_holds_the_mutation_step
  Scenario: A survivor the tester kills
    When the target prints a survivor and the tester writes a test that fails on that mutant
    Then the report's row for it says killed and names the test

  # Proved by: tests/test_mutation_text.py::test_tester_brief_holds_the_mutation_step
  Scenario: An equivalent mutant
    When a survivor only changes the text of a problem response's message
    Then the report's row says equivalent with that reason
    And the lead returns no report for it

  # Proved by: tests/test_mutation_text.py::test_tester_brief_holds_the_mutation_step
  Scenario: An equivalent row without a reason
    When a row of the tester's report, or of its rows file, says "equivalent" with nothing after it
    Then the lead returns the report as incomplete

  # Proved by: tests/test_mutation_text.py::test_tester_brief_holds_the_mutation_step and
  # tests/test_mutation_text.py::test_ledger_has_the_mutation_row_after_the_tester
  Scenario: An open survivor
    When the tester neither kills a survivor nor judges it equivalent
    Then the row says open and the lead decides it under the floor

  # Proved by: tests/test_mutation_text.py::test_tester_brief_holds_the_mutation_step
  Scenario: More rows than the report holds
    When the survivor rows would take the tester's report past its line limit
    Then the report gives the path of a file that holds all rows, the three counts and the open rows

  # Proved by: tests/test_mutation_text.py::test_tester_brief_holds_the_mutation_step
  Scenario: A run that decided nothing
    When the target counts no killed and no surviving mutant, or counts undecided mutants or untested files
    Then the report holds the count line and the reason, and does not call the changed code clean

  # Proved by: tests/test_mutation_text.py::test_tester_brief_holds_the_mutation_step
  Scenario: A MEDIUM EPIC without a recorded decision
    When the tester runs on a stage of a MEDIUM EPIC in a Critical project and no D-n asks for mutation
    Then it runs no mutation and its report says "mutation: no" with that reason

  # Proved by: tests/test_mutation_text.py::test_tester_brief_holds_the_mutation_step
  Scenario: A Standard project
    When the tester runs on a stage of a Standard-tier project
    Then it runs no mutation and its report holds no survivor rows

  # Proved by: tests/test_mutate_changed.py::test_the_beartype_target_fails_on_a_wrong_return_type
  # (on demand, outside `make validate`: `pytest -m mutation tests/test_mutate_changed.py`)
  Scenario: A type violation
    When a function returns a value its type hint does not allow, under the import hook
    Then the tester writes a test from it and reports the test

  # Proved by: tests/test_mutate_changed.py::test_the_tester_brief_offers_the_beartype_step
  Scenario: A tool that fails to run
    When beartype cannot be installed
    Then the report holds one line saying so, and the stage goes on
