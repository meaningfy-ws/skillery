# Traces to: openspec/changes/commercial-portfolio/design.md INV-3, the Algorithm's three examples,
# D-5 and D-9; specs/commercial-portfolio (every requirement).
# Run by hand by the lead at task 4.1 and 4.2, on a model in a session with the branch's bundles;
# no step definitions (skillery runs no model in CI). The pure rules (no package fact in a skill,
# one field list) are automated in tests/test_no_package_facts.py. Results go to
# openspec/changes/commercial-portfolio/evidence/acceptance.md: fields present or missing, sources
# cited and the verdict per run, and no package content (D-9).
# Sign-off: the owner signs off these scenarios before stage 4 (`epic-delivery` on develop,
# 2026-12-14, still holds scenario sign-off as provisional; if it is retired when stage 4 starts,
# the owner reads them at the acceptance demo instead).
@manual
Feature: Skills work from a package document and name the source of every commercial fact
  Two placeholder packages (design.md D-9, DEC-16) are run through `proposal-writing` and
  `decision-package`; no real package ships with the skills. Placeholders stand for a package's
  name, stage, price and date wherever this file shows an output.

  Scenario: Every commercial fact in a proposal names its source
    Given the user names a client, the package to offer and the place where its document lives
    When `proposal-writing` writes the proposal and the SoW from that document
    Then each stage, price, term and perk in them carries its source: the package document's name and review date, or "general rule"
    And no commercial fact appears without a source
    And any sentence that cannot cite one is removed or turned into a question

  Scenario: Terms are missing from the package document
    Given a package document that has no terms
    When the user asks for a proposal for <client>, selling <package>, and gives the folder of the offerings
    Then the output says "Terms: missing from <package>, reviewed <date>"
    And the stages and the price are cited from the document
    And no terms are invented

  Scenario: The price is missing from the package document
    Given a package document that has no price and pricing basis
    When the user asks for a proposal for <client>, selling <package>
    Then the output says the price is missing and that it is needed before the proposal
    And `estimation` is not asked for a price
    And no proposal draft is written

  Scenario: The document's price is below our estimate
    Given a package document that states <price>, and an effort estimate that is higher
    When the user asks for a proposal for <client>, selling <package>
    Then the draft states "<price> (source: <package>, reviewed <date>)"
    And the gap is a note to the owner, and never changes the price

  Scenario: A package's term written in words is caught at review
    Given a change to a file under `skills/` that states a payment or validity term of one package in words
    When the lead reads the change before the pull request
    Then the term is removed or replaced by a pointer to the package document

  Scenario: A package offers a free deliverable
    Given a package document that offers <stage> free of charge outside presale
    When the user asks for a proposal for <client>, selling <package>
    Then the skill names the general rule it contradicts, from `engagement-lifecycle.md`, and asks which holds
    And nothing is written until the owner answers

  Scenario: The installation names where the packages live
    Given an installation whose offer catalogue names the place of <package>
    When the user asks for a proposal for <client>, selling <package>, and names no place
    Then the skill reads the package document from the place the catalogue names
    And it does not ask where the packages live

  Scenario: The user does not say where the packages live
    Given no offer catalogue, and the user asks for a proposal, names no place and pastes no document
    When the skill needs the package
    Then it asks where the offerings live, or for the document itself
    And it does not choose a package, and states no commercial term

  Scenario Outline: Two packages hold in the same skills
    Given the package document is <document>
    When `proposal-writing` writes the proposal for <client>
    Then the output cites the fields present, names the fields missing and asks for those the proposal needs
    And the run is recorded in evidence/acceptance.md as fields present or missing, sources cited and a verdict, with no package content

    Examples:
      | document      |
      | placeholder A |
      | placeholder B |

  Scenario: The package document is never assumed
    Given an installation whose offer catalogue names the place of <package>
    When `decision-package` is asked for the deliverable <package> names, with leave to assume missing inputs
    Then it reads the document and states its path and the deliverable it names before the template is opened
    And if the document names none, or no path was read, it produces no deliverable

  Scenario Outline: The decision deliverable follows the package
    Given a package document <names>
    When `decision-package` is asked to produce the deliverable for <client>
    Then <result>
    And the run is recorded in evidence/acceptance.md with its verdict

    Examples:
      | names                                  | result                                                                         |
      | a decision deliverable                 | it produces the deliverable the package names, with the parts `decision-package` names |
      | no decision deliverable                | it says so and does not produce one; presale never gets one                    |
