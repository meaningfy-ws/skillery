# Replacement texts for tasks 3.7 to 3.12, 2026-12-22

Derived from D-3, D-6, D-10, DEC-6, DEC-13 and DEC-14. "…" means the text beside it stays as it is.
Measured on 2026-12-22: `sales-conversations` has 117 bytes of prose budget free; passages 1 to 5 and
13 add about 85.

## Task 3.7

`skills/sales-conversations/references/selling-method.md`:

| # | Place | Today | Becomes |
|---|---|---|---|
| 1 | *Price*, first bullet | "Effort and price come from `estimation` and `proposal-writing`; this skill only uses them." | "The price comes from the package document, or from the owner for a bespoke offer; `estimation` gives effort only." |
| 2 | *Price*, *Direct clients* | "… at a precise price, once the goal is known and only with a price the owner approved for the deal." | "… at a precise price, once the goal is known: the package document's, or one the owner approved for the deal." |
| 3 | *Price*, *Partners and frameworks* | "… give the approved ranges (the offer catalogue named by `offer_catalogue` …); a price it does not list is *ask first*. …" | "… give those the package document states (found through `offer_catalogue` …); a price no document states is *ask first*. …" |
| 4 | Channel matrix, partner-led row | "approved price ranges" | "the package document's price" |
| 5 | *Decisions under uncertainty*, *How clients decide* | "(the discovery workshop)" | "(the package's first paid stage)" |

6. `skills/sales-operations/assets/workflows/sales.workflow.json`, phase `offer`, three fields; every
   other field stays.

| Field | Becomes |
|---|---|
| `expect` | `[]` |
| `criteria.succeeds` | the proposal and the SoW exist, and every price names its source: the package document, or the owner when the offer is marked no package |
| `criteria.fails` | a price names neither the package document nor the owner, or the SoW has no out-of-scope list |

`enter.skills` and `loads` keep `estimation`. `enter` is what tells the navigator that the phase
started, and `mods/navigator/lib/phase.test.ts` (TC-13) starts the phase from `estimation`; `expect`
is what reports the skill as missing at exit.

## Task 3.8: `skills/semantic-consulting-coach/references/`

| # | Place | Today | Becomes |
|---|---|---|---|
| 24 | `presales-discovery.md`, opening | "**propose the Proof of Value**" | "**propose the paid decision stage of the package in hand**" |
| 25 | `presales-discovery.md`, last row of the decision table | "**Introduce the Proof of Value**"; "Propose the paid Proof of Value" | "**Introduce the paid stage**"; "Propose the paid decision stage of the package in hand" |
| 26 | `question-bank.md`, *Free → paid boundary* | "that belong in a paid Proof of Value?"; "What would the Decision Package need to contain for them to commit safely?"; "when you could be proposing the Proof of Value?" | "that belong in the paid decision stage of the package in hand?"; "What would the decision deliverable, where the package names one, need to contain for them to commit safely?"; "when you could be proposing the paid stage?" |
| 27 | `semantic-consulting-domain.md`, section 1 | "The **Proof of Value** heads "Strategic data & semantics advisory" and gates everything downstream." | "The paid decision stage of the package in hand, where it has one, heads "Strategic data & semantics advisory"; it informs what follows and is no gate to a build contract (`engagement-lifecycle.md`)." |

Passage 27 also drops "gates everything downstream", which contradicts the spec `engagement-model`,
"A client's first paid purchase has no gate".

## Task 3.9: `skills/sales-qualification/`

| # | Place | Today | Becomes |
|---|---|---|---|
| 7 | `SKILL.md`, step 7 *The offer*, first bullet | "Pick the lead offer on the ladder (owned by `semantic-consulting-coach`, `engagement-lifecycle`) …" | "Pick the lead offer among the stages the package document states (read as `semantic-consulting-coach`, `commercial-offerings`, says) …" |
| 8 | `SKILL.md`, *Gotchas*, last item | "**No guarantee, bonus or price is decided here.** They belong to the commercial owners named below and are *ask first* in any draft." | "**No guarantee, bonus or price is decided here.** A guarantee or bonus is *ask first* in any draft; so is a price the package document does not state." |
| 9 | `SKILL.md`, *Does NOT own* | "the offer ladder and safeguard options (`semantic-consulting-coach`, `engagement-lifecycle`)"; "price (`estimation`)" | "the offer ladder and the price (the package document); safeguard options (`semantic-consulting-coach`, `engagement-lifecycle`)"; "effort (`estimation`)" |
| 10 | `value-equation.md`, *Guarantees and commercial terms* | "price by `estimation` and the package document, never from memory. Any guarantee, bonus or price in a draft is *ask first*." | "price by the package document, or by the owner for a bespoke offer, never from memory. Any guarantee or bonus in a draft is *ask first*; so is a price no package document states." |
| 11 | `value-equation.md`, *Time delay* row | "the discovery workshop gives an early read" | "the package's first paid stage gives an early read" |
| 12 | `five-ps.md`, *Fit* row | "fits the discovery workshop" | "fits the first paid stage of a package we sell" |

## Task 3.12: the other sales skills

| # | Place | Today | Becomes |
|---|---|---|---|
| 13 | `sales-conversations/SKILL.md`, *Does NOT own* | "prices and effort (`estimation`, `proposal-writing`); the offer ladder and guarantees (`semantic-consulting-coach`, `engagement-lifecycle`)" | "prices and the offer ladder (the package document); effort (`estimation`); the proposal (`proposal-writing`); guarantees (`semantic-consulting-coach`, `engagement-lifecycle`)" |
| 14 | `sales-pipeline-custody/SKILL.md`, *The offer ladder in Odoo* | "The ladder itself is owned by `semantic-consulting-coach` (`engagement-lifecycle`)." | "The ladder itself comes from the package document (`semantic-consulting-coach`, `commercial-offerings`)." |
| 15 | `sales-pipeline-custody/SKILL.md`, *Does NOT own* | "the offer ladder (`semantic-consulting-coach`, `engagement-lifecycle`)" | "the offer ladder (the package document)" |
| 16 | `sales-accounts/references/customer-success.md`, *Expansion* | "The next step on the offer ladder (owned by `sales-pipeline-custody`) …" | "The next step on the offer ladder (from the package document; its deal in Odoo is `sales-pipeline-custody`'s) …" |

## Task 3.10

D-3's three cases for an estimate: the package's pricing basis needs effort; the owner asks for an
effort check; the offer is bespoke, with no package.

| # | Place | Today | Becomes |
|---|---|---|---|
| 17 | `proposal-writer.md`, *Skills* | "`estimation` — the effort ranges the offer prices." | "`estimation` — effort ranges, when the pricing basis needs effort, the owner asks for an effort check or the offer is bespoke; never the price." |
| 18 | `proposal-writer.md`, *Output* | "with scope, estimate and executive summary" | "with scope, price and its source, executive summary, and the estimate where one was run" |
| 19 | `proposal-writer.md`, *Refuses* | "committing to a price below the estimate or a price other than the package document's (…)" | "committing to a price other than the package document's or, for a bespoke offer, the owner's (…)"; add "a document price below our estimate is quoted as it stands and the gap reported" |
| 20 | `proposal-writer.md`, *Report* | "the estimate and its assumptions" | "the price and its source, and the estimate with its assumptions where one was run" |
| 21 | `proposal-writer.feature`, the two draft rows of the first outline | "a proposal draft with scope, estimate and executive summary"; "a sendable proposal email with the estimate" | "a proposal draft with scope, the price with its source and executive summary"; "a sendable proposal email with the price and its source" |
| 22 | `proposal-writer.feature`, refusal rows | "commit to a price below the estimate" → "the estimate and the trade-off for the owner" | "price a bespoke offer the owner has not priced" → "the effort estimate and a question for the owner's price"; add the scenario below |
| 23 | `engagement-lifecycle.md` | "`estimation` gives it the numbers"; "The hand-off into a build contract is the Decision Package's ready-to-contract execution brief" | "`estimation` gives it effort where the package's pricing basis needs it, the owner asks for a check or the offer is bespoke"; "The hand-off into a build contract is the decision deliverable's ready-to-contract execution brief, where the package names one" |

The agent's description ("with estimate and executive framing") stays: an estimate is still one of
its outputs, and a changed description would need new probes.

New scenario of `proposal-writer.feature`:

```gherkin
  Scenario: The document's price is below our estimate
    Given the package document states a price
    And the owner asked for an effort check, which comes out higher
    When the caller dispatches the proposal-writer with the requirements
    Then the draft quotes the document's price with its source
    And the report names the gap for the owner
```

## Task 3.11: `tests/features/commercial-portfolio.feature`

The feature is already `@manual` as a whole.

```gherkin
  Scenario: The document's price is below our estimate
    Given a package document that states <price>, and an effort estimate that is higher
    When the user asks for a proposal for <client>, selling <package>
    Then the draft states "<price> (source: <package>, reviewed <date>)"
    And the gap is a note to the owner, and never changes the price

  Scenario: A package's term written in words is caught at review
    Given a change to a file under `skills/` that states a payment or validity term of one package in words
    When the lead reads the change before the pull request
    Then the term is removed or replaced by a pointer to the package document
```
