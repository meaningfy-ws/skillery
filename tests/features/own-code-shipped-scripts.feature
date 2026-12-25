Feature: The scripts we ship meet the house standard and do what they did
  The Python under skills/ leaves the gate's lists; no script changes what it does, prints or writes.

  @manual
  # Run: task 2.2, and the owner's demo: add a comparison with a magic value to a delisted script, run make validate, discard the line.
  Scenario: A cleaned script is held by the gate
    Given a script under skills/ that has left both lists
    When a comparison with a magic value is added to it
    Then make validate fails and names the file, the line and the rule

  # Proved by: the script's own test file with the tests of design D-2, and the rerun of D-3 step 4
  Scenario: A cleaned script behaves as before
    Given a script and its test file at the start of its stage
    When the script is cleaned
    Then the same arguments give the same exit code, output and written files
    And no surviving mutant is left on a changed line, but one waived with its reason

  # Proved by: tests/test_portfolio_contracts.py, tests/test_platform_contracts.py
  Scenario Outline: Every implementation of a port passes the port's contract suite
    When the contract suite of <port> runs on each of its adapters and fakes
    Then each passes

    Examples:
      | port            |
      | SpineReader     |
      | GitHistory      |
      | RoadmapReader   |
      | PlatformTool    |
      | ReferenceSource |
      | RowStore        |
      | Scanner         |

  # Proved by: the wrong-kind class of each port in tests/test_portfolio_contracts.py, tests/test_platform_contracts.py
  Scenario: A fake that drifts from its port fails the suite
    Given a fake whose method returns the wrong kind of object
    When the port's contract suite runs on it
    Then the suite fails

  # Proved by: tests/test_shipped_scripts_unchanged.py::test_paths, tests/test_project_setup_templates.py
  Scenario: A scaffolded project still receives each check
    When a project is scaffolded after the checks were cleaned
    Then each check has the file name it had before
    And the scaffold's own tests pass unchanged

  @manual
  # Run: task 17.5: scaffold a project into a temporary folder, run make install and make validate in it; record it in evidence/acceptance.md.
  Scenario: A fresh scaffold validates
    When a project is scaffolded after the checks were cleaned
    Then make validate passes in the fresh project

  # Proved by: tests/test_shipped_scripts_unchanged.py::test_third_party_imports
  Scenario: No shipped script gains a dependency
    When a cleaned script is compared with its state at the start
    Then it imports from outside the standard library what it imported before and nothing else

  # Proved by: the Clean task's third step; the "Held" rows of evidence/pinning.md
  Scenario: A finding that cannot be fixed without changing behaviour is held
    Given a finding whose every fix changes a message, an exit code or a caught exception
    When the script is cleaned
    Then the code at that finding is unchanged and its list entry stays
    And the finding is written to the held findings for the owner

  @manual
  # Run: after stage 24, start the roadmap lead on a test item of a scratch repository, with the scripts of the closing commit; record it in evidence/acceptance.md.
  Scenario: The unattended lead runs as before
    Given the lead, hand-over and claim scripts have been cleaned
    When one unattended delivery run starts on a test item
    Then it starts, claims its worktree and stops at its merge step
