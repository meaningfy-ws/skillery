# Traces to: openspec/changes/roadmap-dates/proposal.md Demo, DEC-8, DEC-9, DEC-10; tasks.md OT-2.
# Draft for task 2.10, which copies it to tests/manual/. The owner runs it; nothing binds the steps.
@manual
Feature: The owner reads the whole roadmap on one page
  The page is opened from a checkout, in a browser.

  Scenario: The two diagrams are drawn
    Given a checkout with a fresh roadmap page and a network connection
    When the owner opens docs/development/roadmap.html in a browser
    Then he sees the dependency graph and the Gantt as diagrams
    And neither is Mermaid's error graphic
    And the axis of the Gantt counts 1, 8, 15 and shows no date
    And an EPIC with a larger appetite or more stages has a longer bar
    And each bar starts where the last of the EPICs it waits for ends

  Scenario: The diagrams can be read in a dark browser
    Given his browser prefers a dark colour scheme
    When he opens the page
    Then every label of both diagrams can be read

  Scenario: The diagrams can be read in a narrow window
    Given his browser window is 500 pixels wide
    When he opens the page
    Then the text in both diagrams is as large as in a wide window
    And a diagram wider than the window scrolls sideways

  Scenario: The page works without a network
    Given the browser has no network and no copy of Mermaid
    When the owner opens the page
    Then he sees the text of both diagrams and why they are not drawn
    And the rest of the page works
