# Assessment of offer.md as the sceptical buyer

I read only the draft. I give no verdict and no score.

## Findings, in order of weight

**1. A deliverable is in the plan and not in scope or price (Fails: "in scope but not in the price").**
- Week 6 of the plan reads: "review workshop with your data owners on the Decision Package, and handover session".
- Section 2 lists only item 5, "A one-hour session in which we walk your team through the package and the tables." No review workshop appears in it.
- Section 5 says "Nothing outside section 2 is in the price", so I cannot tell whether the workshop is priced.
- Section 3 excludes "Training beyond the handover session". That leaves open whether a second workshop session counts as training.
- Weeks 3 to 4 ("reviewed with you") and week 1 ("kick-off with your data owners") are also effort that section 2 does not list. They are less clear-cut than the workshop.

**2. The price moves in section 6 but the scope appears to shrink at a fixed price (Fails: "priced but out of scope"; Succeeds: "no question left before signing").**
- Section 6 says: "the inventory covers the codes in use during the last 12 months instead of 24, and the exclusions of section 3 grow by what we drop."
- Nothing says the 34 000 EUR falls when scope is cut. I would pay the full price for less.
- "what we drop" is open-ended. Only the inventory period is quantified. I cannot tell what else could go.
- The trigger is "a data owner is not available". Neither side defines availability, and the draft doesn't say who decides.

**3. The extension charge has no stated cause (Succeeds: "no question left").**
- The text reads: "Still short at the end of week 5. We may extend by up to one week… at most 6 000 EUR on top".
- "Short" is not defined, and the draft doesn't say whose delay it is.
- As written, I could pay up to 6 000 EUR for the supplier's own slippage.
- The wording is "with your agreement in writing". It does not say what happens if I refuse.

**4. The headline price is ambiguous (Succeeds: "say in two minutes … what it costs").**
- The subject line says "up to 40 000 EUR". Section 5 says "fixed price of 34 000 EUR" with a ceiling of 40 000 EUR.
- A budget holder reading the subject line will budget 40 000 EUR. The "fixed" price is 6 000 EUR lower.
- The third bullet of section 6 says "invoice only the work done". That sits oddly with a fixed price, and it doesn't say how work done is measured.

**5. An in-scope deliverable depends on data the assumptions don't cover (Fails: "in scope but not in the price").**
- Item 1 promises "its frequency of use and its owner", and its scope stops at "codes in use during the last 24 months".
- The assumptions ask only for "the three code lists" in week 1 and a named data owner for each system.
- A code list does not tell you which codes were used in 24 months or how often. That needs usage data or logs, which the draft never requests.
- If that data is missing, the inventory may not be deliverable at the stated scope. The price doesn't say what happens then.

**6. The claim about past work is thin (attack line).**
- The draft says: "In 2024 Meaningfy mapped the supplier codes of two systems of Example Agency to one vocabulary, in the same six-week shape as this offer."
- It does name a client, a year and a piece of work, so it passes the attack as stated.
- The next sentence does not: "We know where this work goes wrong, and we plan the six weeks around that."
  - It names no failure.
  - It points to no week of the plan.
  - It cites no engagement for what was learned.
- The buyer can't tell what that experience changed in this offer.
- The draft gives no outcome of the 2024 work and no reference contact. "The same six-week shape" is also unverifiable, since the draft doesn't say whether the 2024 work finished in six weeks or on budget.

**7. Acceptance is undefined (Succeeds: "no question left").**
- The milestone "Vocabulary agreed" in week 3 to 4 and the phrase "once the Decision Package is accepted" in section 3 both depend on my agreement.
- The draft doesn't say what counts as agreed or accepted, or what happens to the timeline if I withhold agreement.
- The draft also says nothing on payment schedule, invoicing dates, VAT or how long the offer is valid.
- Section 7 gives only "We start in the week after we receive your confirmation".

**8. Unexplained term.**
- Section 3 uses "(Scaling)" as the name of a separate engagement and never defines it.
- The reader cannot tell if it is a product, a team or a contract type.

## Criteria with no finding

None. Both criteria drew findings above. The "claim about past work" attack line drew one finding, #6, which is partial.

## Open questions (proposed criteria)

- **Terms of payment and validity.** Proposed criterion: "The offer states when and how the price is invoiced, the tax treatment and until when the offer holds." The draft is silent on all of these.
- **Object of the vocabulary.** Proposed criterion: "The offer says whether the vocabulary models supplier codes or suppliers." The opening says "The same supplier appears under a different code in each, so no report can join them". The scope says the vocabulary and mapping stop at "supplier codes". A code-to-code mapping may not let reports join on a supplier. Please confirm this is what the buyer asked for.
- **Dependency on cleaning.** Proposed criterion: "Exclusions don't undermine a deliverable the buyer expects to work." Source-data cleaning is excluded. Duplicate or wrong records may distort the match types, and the draft doesn't say how the tables treat them.
