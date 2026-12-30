# Traces to: openspec/changes/archive/2026-12-29-concept-classification.
# The line above each scenario names the automated test that proves it; the two @manual ones are checked by a person.
Feature: A model's classes are classified under foundational frameworks, always with a best category and its doubt
  Proven by the plan: D-1 to D-14 and INV-1 to INV-6 in design.md. Every scenario runs on the invented
  fixture model with the scripted answerer; none calls a model, except the two manual ones.

  # Stage 1
  # Proved by: tests/test_cc_cli.py::test_run_writes_its_folder_and_changes_nothing_else
  # Proved by: tests/test_cc_run.py::test_the_report_has_one_row_per_class_and_a_stopped_walk_has_no_category
  Scenario: The baseline walk gives a readable report
    Given the fixture model and the framework d3
    When the modeller runs the classifier in the mode walk with scripted answers
    Then a report lists every class with its category or "no category"
    And nothing is written outside the output folder and the model is unchanged

  # Stage 2
  # Proved by: tests/test_cc_recorded.py::test_the_same_answers_asked_again_make_no_call
  Scenario: A run leaves a record that is reused
    Given a finished run on the fixture model
    When the same answers are asked again through the record
    Then no call is made and the results are the same

  # Proved by: tests/test_cc_cli.py::test_a_finished_run_is_never_written_over
  Scenario: An existing run folder is never overwritten
    Given a finished run on the fixture model
    When a new run is started with the same output folder
    Then the command exits with code 2 and the folder is unchanged

  # Proved by: tests/test_cc_compare.py::test_score_writes_the_figures_in_the_run_folder_without_the_model
  # Proved by: tests/test_cc_gold.py::test_every_figure_of_a_run_with_bands
  Scenario: A gold file gives the scores of a run
    Given a run and a gold file for the fixture model
    When the modeller scores the run
    Then the scores show the share with no category, the share weak and the share right
    And the entries marked "none fits" are counted on their own line

  # Proved by: tests/test_cc_worksheet.py::test_a_run_folder_beside_the_model_changes_nothing_on_the_sheet
  Scenario: The worksheet is blind to the tool
    Given the fixture model and a run folder beside it
    When the modeller draws a worksheet of 4 classes
    Then the sheet holds the classes and the categories of the framework
    And it holds no answer of the tool

  # Proved by: tests/test_cc_compare.py::test_compare_puts_two_runs_in_one_table_with_the_settings_that_differ
  Scenario: Two runs are compared in one table
    Given two baseline runs on the same classes with different answers
    When the modeller compares them
    Then one table shows both rows and the settings that differ

  # Stage 3
  # Proved by: tests/test_cc_cli.py::test_a_run_gives_every_class_a_best_category_and_a_band
  Scenario: Every class gets a best category
    Given the fixture model, the framework d3 and scripted answers for every question
    When the modeller runs the classifier in the mode tree
    Then every class has a best category, a runner-up, a band and an assumption
    And no result reads "cannot tell" or "no category"

  # Proved by: tests/test_cc_tree_run.py::test_the_band_follows_the_answers
  Scenario Outline: The band follows the answers
    Given scripted answers where <answers>
    When the result is scored
    Then its band is <band>

    Examples:
      | answers                                                     | band    |
      | all five runs answer "yes" or "no" along the path           | firm    |
      | all five runs answer "probably" along the path              | leaning |
      | three runs say "yes" and two say "no" at the deciding step  | weak    |
      | an answer on the best path is missing                       | weak    |
      | a way out scores higher than the best category              | weak    |

  # Proved by: tests/test_cc_report.py::test_the_weak_results_come_first_and_are_marked
  Scenario: A weak result is never shown as a sure one
    Given a run with one weak result
    When the report is written
    Then the weak result is listed first and marked weak
    And the report starts by saying that the bands are not calibrated

  # Proved by: tests/test_cc_rescore.py::test_the_record_alone_gives_the_same_files_again
  Scenario: The results follow from the recorded answers alone
    Given a finished run
    When the results are scored again from its record, without the model's files
    Then no call is made and every line is the same

  # Stage 4
  # Proved by: tests/test_cc_frameworks.py::test_every_class_gets_a_best_category_and_a_band
  # Proved by: tests/test_cc_frameworks.py::test_every_class_gets_a_best_value_and_a_band_for_each_ontoclean_tag
  # Proved by: tests/test_cc_cli.py::test_a_run_gives_every_class_a_best_category_and_a_band
  Scenario Outline: Each shipped framework gives a result
    Given the fixture model and the framework <framework>
    When the modeller runs the classifier in the mode tree
    Then every class has <result>

    Examples:
      | framework   | result                                      |
      | d3          | a best category, and a note when a way out scores higher |
      | ufo-ontouml | a best category                             |
      | rea         | a best category                             |
      | gist        | a best category                             |
      | ontoclean   | a best value and a band for each of four tags |

  # Proved by: tests/test_cc_framework.py::TestFrameworkFiles::test_is_valid_against_the_metamodel
  # Proved by: tests/test_cc_framework.py::test_bfo_is_not_shipped
  Scenario: A framework file states where it comes from
    Given the framework files that ship
    Then each states its source, its licence and the day it was checked
    And no file for BFO ships

  # Stage 5
  # Proved by: tests/test_cc_announce.py::test_a_run_is_announced_and_not_started
  # Proved by: tests/test_cc_announce.py::test_the_announcement_says_what_the_run_will_do
  Scenario: A real run is announced before it starts
    Given the answerer claude and no consent flag
    When the modeller starts a run
    Then the number of calls, the model and the calls at once are printed
    And no call is made

  # Proved by: tests/test_cc_resume.py::test_a_cut_run_goes_on_to_the_results_of_an_uncut_one
  # Proved by: tests/test_cc_resume.py::test_the_calls_left_are_announced_and_then_made
  Scenario: An interrupted run resumes
    Given a run stopped by its call cap
    When the run is resumed from its folder
    Then only the calls not yet recorded are made
    And there is one result for each class

  # Proved by: tests/test_cc_second_look.py::test_a_weak_result_is_asked_again_and_replaced
  Scenario: A weak result gets a second look
    Given a run with one weak result and the second look on
    When the run ends
    Then the weak result was asked again of the stronger model
    And the first result is kept beside the new one

  # Stage 6
  # Proved by: tests/test_cc_upload.py::TestCommand::test_without_the_variables_names_them_and_changes_nothing
  Scenario: The upload is optional
    Given a finished run and no Langfuse connection variables
    When the modeller uploads the run
    Then the command names the missing variables and exits with code 2
    And the files of the run are unchanged

  # Proved by: tests/test_cc_report.py::test_the_weakest_step_stands_after_the_assumption_and_in_the_detail
  Scenario: The report names the weakest step
    Given a class whose weakest step is not the step of the assumption
    When the report is written
    Then the row of the class names the weakest step and the option taken

  # Proved by: tests/test_cc_claude_cli.py::TestTreeReply::test_that_repeats_an_entry_with_the_same_words_is_not_asked_for_again
  Scenario: A question answered twice with the same words
    Given a reply that answers one question twice with the same words
    When the reply is read
    Then it counts as one answer and the call is not asked again

  # Proved by: tests/test_cc_rescore.py::test_a_refused_rescore_leaves_the_folder_as_it_was
  Scenario: Values in the wrong order are refused
    Given a settings file whose value for "no" is above the one for "yes"
    When the modeller rescores a run with it
    Then the command exits with code 2 and the files of the run are unchanged

  # Checked by a person: in a session of the agent `conceptual-modeller`, on a model to review.
  @manual
  Scenario: The modeller is pointed to the classification
    Given a session of the conceptual modeller with a model to review
    When the review reaches the validation of the model
    Then the modeller offers to classify the classes and names the skill

  # Checked by a person: the owner, in the project that holds the model, on the announced run and its folder.
  @manual
  Scenario: The owner runs the classifier on a model of their choice
    Given a project with a model and the owner's Claude subscription
    When the run is announced with its calls and the owner agrees
    Then every class has a best category with its band in each chosen framework
    And the record of the run is in the project
