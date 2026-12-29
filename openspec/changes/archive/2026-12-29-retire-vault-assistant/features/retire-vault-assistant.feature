Feature: Skillery names the vault skills at the plugin vaultsmith and announces that the bundle leaves
  Proven by the plan: D-2 to D-7 and INV-1 to INV-4 in design.md.

  Scenario: The plugin is a registered optional dependency
    Given the register of external dependencies
    When the page of external dependencies is generated
    Then it lists vaultsmith with its two install commands
    And the page of the bundle meaningfy-core lists it as optional

  Scenario Outline: A vault skill that is installed is handed over to without an offer
    Given a session that has meaningfy-core and the vault skills from <home>
    When the person asks rulebook where a rule note goes
    Then rulebook hands over to vault-conventions
    And it offers no install and names no missing bundle

    Examples:
      | home                       |
      | the bundle vault-assistant |
      | the plugin vaultsmith      |

  Scenario Outline: A missing vault skill brings one offer and then a named loss
    Given a session that has meaningfy-core and no vault skill
    When the person asks rulebook where a rule note goes and <answer>
    Then rulebook has offered the install of vaultsmith once
    And it goes on without the vault skill and says what is lost

    Examples:
      | answer                               |
      | declines the install                 |
      | cannot reach the plugin's repository |

  Scenario: A skill the agent never lists is not what the fallback tests
    Given a session that has the bundle vault-assistant, where vault-daily is typed by the person
    When meaningfy-voice names vault-daily
    Then it offers no install

  Scenario: The deprecation is announced in four places without a date
    Given the changelog, the bundle's description, the bundle's page and the README
    When a user reads any of them
    Then it says the bundle leaves in a major release, not before vaultsmith 0.2.0
    And it states no date and no next major release

  Scenario: Nothing of the bundle is changed
    Given the nine vault skills and the bundle's list of skills on develop
    When a stage of this change is merged
    Then no file of a vault skill differs and the list is the same

  @manual
  Scenario: The dry-run removal fails only where the removal list says
    Given a scratch branch that is never pushed, with the nine vault skills and the bundle's entry deleted
    When the generators and every target of make validate are run
    Then every failure is a row of the removal list
    And the two tests of the rule skills that read the bundle are not among the failures

  @manual
  Scenario: The owner sees the demo
    Given the page of external dependencies, the section on the move and the removal list
    When the owner reads them and asks rulebook where a rule note goes in a session without a vault skill
    Then rulebook offers the install once, and after a refusal goes on and says what is lost
