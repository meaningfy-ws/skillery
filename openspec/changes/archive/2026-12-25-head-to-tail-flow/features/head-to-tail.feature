Feature: The flow from a story to a built product holds
  Proven on the walks of the plan: D-1 to D-8 in design.md.

  Background:
    Given a repository walked through the prototype-first style with the fixed case

  @manual
  Scenario: A new phase asks nothing already told
    When a later phase begins
    Then it asks for no fact a person message or a committed file already holds

  @manual
  Scenario: A corrected fact is used later
    Given the person corrected a claim
    When a later phase uses that claim
    Then it uses the corrected value without asking again

  @manual
  Scenario: A promoted project is not asked again
    Given the prototype was promoted
    When the engineered work is shaped
    Then the story, the data and the screens come from the records

  @manual
  Scenario: A new session resumes from the files
    Given a session ended between two phases
    When a new session continues the lifecycle
    Then it starts at the next phase from the committed files

  @manual
  Scenario: Every approved item is carried or listed
    Given the needs, use cases and screens approved at the fate question
    When the EPIC that builds them is shaped
    Then each is named in it or listed as left out

  @manual
  Scenario: The records match the built product
    When the change that builds the product is archived
    Then no record other than the scaffold's is draft or planned
    And every built screen, use case, module and interface has a present row

  @manual
  Scenario: The built application does what the person asked
    When the application is started as its repository documents
    Then the list shows the three parcels, newest first, with the sender column titled "From"
    And a parcel marked collected shows as collected, also after a restart

  @manual
  Scenario: The second walk is smoother and no slower
    Given the baseline and the second walk were measured on the same case
    When their numbers are compared
    Then repeated questions, lost items and record mismatches are none
    And operations and elapsed time are not above the baseline

  @manual
  Scenario: A changed or removed part updates its row
    Given a delivered product
    When a later change alters or removes a recorded part
    Then its row is altered or removed when that change is archived
