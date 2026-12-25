# Traces to: openspec/changes/archive/2026-12-24-architecture-as-docs/specs/ (architecture-records, catalogue-architecture,
# documentation-site, user-documentation), DEC-1, DEC-2, DEC-10, DEC-14.
# A scenario's header names what proved it: an automated test, a recorded comparison or a guard since removed.
# A `@manual` scenario without a header is checked by a person.
Feature: Skillery follows its own 5.x setup
  The catalogue keeps checked architecture records, publishes with Antora and pins a current OpenSpec.

  # Proved during delivery by a guard removed at the close (D-19); its table and baseline stay in the change's evidence.
  Scenario: A long requirement is shortened
    When a requirement over 500 characters is split into two requirements and a scenario
    Then every sentence the spec had before is still in it, word for word, and no scenario is missing

  # Proved by: tests/test_repo_lint_negative.py::test_no_opsx_commands
  Scenario: A page still names a removed command
    When a skill names "/opsx:propose"
    Then the lint fails with one line naming the file and the command

  # Proved by: the recorded comparison in evidence/scaffold-diff.md (task 2.16, repeated by the stage checks of stages 5 and 6)
  @manual
  Scenario: A project scaffolded after the upgrade
    When a project is scaffolded at this release and at 5.1.0
    Then the two differ only in the OpenSpec pin, the command names and the two removed links

  @manual
  Scenario: The published site keeps the earlier version in reach
    When the release job is run dry on a copy of the publishing branch and the built home page is opened
    Then the 5.1.0 folder is unchanged and the home page links to 5.1.0

  # Proved by: tests/test_architecture_targets.py::test_check_records_fails_unknown_relation
  Scenario: A driver cites a decision that does not exist
    When a row of "drivers.csv" names "ADR-0099" and no decision has that id
    Then "make check-records" exits 1 with one line naming the table, the row and the field

  # Proved by: tests/test_architecture_targets.py::test_present_row_needs_listed_reader
  Scenario: An agent is named as the reader of a record
    When a present row names a reader who is not on "architecture/readers.txt"
    Then "make check-records" exits 1

  # Proved by: tests/test_architecture_targets.py::test_check_specs_fails_stale_projection
  Scenario: A use case is edited and its specification is not projected again
    When a use case file changes and "make specs-project" is not run
    Then "make check-specs" exits 1 and names the folder as stale

  # Proved by: tests/test_repo_lint_negative.py::test_record_single_source
  Scenario: A page restates a record
    When a page under "docs/" defines a decision id that the decisions table holds
    Then the lint fails with one line naming the page and the id

  # Proved by: tests/test_docs_site.py::test_broken_xref_fails_build
  Scenario: A page links to a page that does not exist
    When a page holds an xref to a missing page
    Then "make build-docs" fails

  # Proved by: tests/test_repo_lint_negative.py::test_broken_anchor_fails_lint
  Scenario: A page links to an anchor that its target page lacks
    When a page holds an xref to an anchor that its target page lacks
    Then "make lint" fails and names the page and the anchor

  # Proved by: tests/test_docs_site.py::test_deploy_keeps_earlier_versions
  Scenario: A release publishes its documentation
    When the site of a release is published to a branch that holds the 5.1.0 site
    Then the branch holds a folder for the release, "latest" shows it, and the 5.1.0 folder is unchanged

  # Proved by: tests/test_skill_inventory.py::test_no_diagram_above_forty_edges
  Scenario: The catalogue map is drawn
    When the catalogue map is generated
    Then it holds one diagram per bundle and none has more than 40 edges

  # Proved by: tests/test_skill_inventory.py::test_use_case_view_groups_by_audience
  Scenario: A business user looks for what to ask for
    When the user view of the use cases is generated
    Then each use case shows when to use it, what you get and how to start it, under its audience

  # Proved by: tests/test_bundle_gen.py::test_devops_installs_without_consulting
  Scenario: Devops is installed alone
    When the bundles are generated
    Then "meaningfy-devops" requires no other bundle and "executive-communication" is in "meaningfy-core"

  @manual
  Scenario: A cold reader finds their way
    When a reader who has only the built site does the five tasks of the success measure
    Then each task takes at most three pages from the home page

  @manual
  Scenario: The owner reads the records back
    When the owner has read the architecture page beside the tables and run "make page-read"
    Then "make check-records" passes with a present driver, decision, component and 24 use cases
