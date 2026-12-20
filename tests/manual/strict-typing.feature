# Traces to: openspec/changes/strict-typing/design.md D-1 to D-4, D-7 (DEC-1 to DEC-5, DEC-7).
# Draft for task 2.10, which copies it to tests/manual/. A person runs these on a fresh skeleton;
# nothing binds the steps. Each run is recorded in the change's evidence/acceptance.md.
@manual
Feature: A scaffolded repository checks types strictly with one checker
  An agent learns of a type defect in one line, inside its loop, from one checker.

  Scenario Outline: A fresh skeleton passes its full gate
    Given a repository scaffolded as a "<archetype>"
    When the developer runs the full local gate
    Then every check passes

    Examples:
      | archetype |
      | product   |
      | library   |

  Scenario: A function without annotations fails the type check in one line
    Given a fresh product skeleton
    And a new package module holding a function without annotations
    When the developer runs the type check
    Then the type check fails
    And the checker prints one error line naming the file, the line and the missing annotation

  Scenario Outline: Test modules are checked, test functions may stay unannotated
    Given a fresh product skeleton
    And a test module holding "<case>"
    When the developer runs the type check
    Then the type check "<result>"

    Examples:
      | case                                             | result |
      | a test function without annotations              | passes |
      | a call that passes a number where text is needed | fails  |

  Scenario Outline: The editor's checker gives no type verdict
    Given a fresh product skeleton
    And a new package module holding "<case>"
    When the builder reads the editor diagnostics of that module
    Then the diagnostics "<result>"

    Examples:
      | case                                   | result                  |
      | a function without annotations         | report no type error    |
      | a name that is used and never defined  | report the missing name |

  Scenario Outline: A type-ignore comment needs its code and a reason
    Given a fresh product skeleton
    And a package line carrying "<comment>"
    When the developer runs the quality checks
    Then the quality checks "<result>"

    Examples:
      | comment                                           | result |
      | # type: ignore                                    | fail   |
      | # type: ignore[arg-type]                          | fail   |
      | # type: ignore[arg-type]  # -- legacy call, see #9 | pass   |

  Scenario Outline: The ratchet relaxes only the listed modules
    Given a product skeleton whose type configuration lists the module "legacy" in its ratchet
    And the module "<module>" holds a function without annotations
    When the developer runs the type check
    Then the type check "<result>"

    Examples:
      | module | result |
      | legacy | passes |
      | fresh  | fails  |
