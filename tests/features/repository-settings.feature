Feature: A repository's skillery settings live in one file, written only when a setting differs
  A key that is absent means its default, and one reader gives every program the same answer.

  # Proved by: tests/test_skillery_conf.py::test_states
  Scenario: A key the reader does not know
    Given a skillery-conf.toml that holds the line stlye = "low-code"
    When the reader runs
    Then it exits 2 with one line naming the file and the key

  # Proved by: tests/test_project_setup_templates.py::test_a_default_product_has_no_settings_file_and_passes_its_checks
  Scenario: A default scaffold
    When a product is scaffolded with no --style and no --assurance
    Then no skillery-conf.toml exists and make check-all exits 0

  # Proved by: tests/test_project_setup_templates.py::test_the_settings_hold_only_what_differs
  # Proved by: tests/test_project_setup_templates.py::test_style_is_recorded
  Scenario: A lighter style
    When a product is scaffolded with --style low-code
    Then the file holds style = "low-code" and one setup entry, and no tier line

  # Proved by: tests/test_project_setup_templates.py::test_the_settings_hold_only_what_differs
  Scenario: A tier and an archetype that differ
    When a library is scaffolded with --assurance critical
    Then the file holds tier = "critical" and archetype = "library", and no style line

  # Proved by: tests/test_skillery_conf.py::test_a_promoted_repository_keeps_its_entries
  Scenario: A promotion returns the style to the default
    When a prototype-first repository is promoted
    Then the style line is removed, the setup and promote entries stay, and the style reads engineered

  # Proved by: tests/test_project_setup_templates.py::test_rerun_keeps_the_settings_file
  Scenario: A re-run with force
    Given a repository that has a skillery-conf.toml
    When the scaffold runs again with --force
    Then the file is unchanged

  # Proved by: tests/test_skillery_conf.py::test_old_files_are_read_until_6
  Scenario: A repository scaffolded before this change
    Given a repository that holds only the two old files
    When the skills are updated
    Then every reader gives the style, the tier and the levels it gave before

  # Proved by: tests/test_skillery_conf.py::test_states
  # Proved by: tests/test_check_style.py::test_new_and_old_file_together
  Scenario: Old and new together
    Given a repository that holds skillery-conf.toml and quality-profile.toml
    When the style check runs
    Then it exits 2 with one line naming both files

  # Proved by: tests/test_skillery_conf.py::test_states
  # Proved by: tests/test_skillery_conf.py::test_a_path_that_cannot_be_read_stops
  Scenario: A file that cannot be read
    Given a skillery-conf.toml that is a directory or holds malformed TOML
    When the reader runs
    Then it exits 2 with one line naming the file

  # Proved by: tests/test_skillery_conf.py::test_move_leaves_three_files_where_eight_were
  Scenario: Four repositories
    Given a low-code repository with two gate entries, two engineered ones with one override each, and an engineered one at the default tier with no override
    When the move runs in each
    Then the first three hold one settings file each and the fourth holds none, 3 files where 8 were

  # Proved by: tests/test_skillery_conf.py::test_move_that_cannot_prove_itself_changes_nothing
  Scenario: A move that cannot prove itself
    Given a composed file that reads to another tier than the old files
    When the move runs
    Then the command exits 2, the old files are unchanged and no new file exists

  # Proved by: tests/test_skillery_conf.py::test_move_finishes_an_interrupted_move
  Scenario: A move interrupted after the write
    Given the new file and the old files both exist and read the same
    When the move runs again
    Then the old files are deleted and the new file is unchanged

  # Proved by: tests/test_skillery_conf.py::test_move_refuses_an_older_check_script
  Scenario: Older check scripts
    Given a repository whose scripts/quality/check_profile.py does not use the reader
    When the move runs
    Then the command exits 2 naming that script and changes nothing
