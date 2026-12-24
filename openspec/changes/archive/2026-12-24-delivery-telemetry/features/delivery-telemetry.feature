Feature: The report says where an EPIC's time went
  Proven by the tests of task 1.1: D-1 to D-3 in design.md.

  Scenario: One EPIC seen under two folders and a dated id
    Given a digest with events of one EPIC from two repository names, one under its dated archive id
    When the report runs
    Then time.tsv holds the EPIC under the one undated id

  Scenario: Time is split by kind
    Given a stage with a model call, a Bash call, a question and a prompt after a gap
    When the report runs
    Then its row gives each duration in its own column

  Scenario: A subagent's time carries its role
    Given a subagent that makes a model call and a Bash call
    When the report runs
    Then both are in the row of the phase with that role

  Scenario: No second is lost
    Given any digest
    When the report runs twice
    Then each column of time.tsv sums to the durations of the events, and the second run gives the same file
