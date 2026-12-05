# Assessment of offer.md, read as a sceptical buyer

Draft read: `/tmp/claude-1000/-home-lps-work-workspace-charm-agent-skills/6da029b1-b760-4e7e-a890-02fd3c6438ad/scratchpad/t17/run-clean-3/offer.md`

I opened no other file. I did not read the `guardrails` report reference, so the layout below follows the brief's description of the report.

## Findings, in order of weight

**1. The price is fixed in one place and open-ended in another. This bears on "can say what it costs" and on "priced but out of scope".**
- The subject line says "up to 40 000 EUR".
- Section 5 says "A fixed price of 34 000 EUR … with a ceiling of 40 000 EUR that we will not exceed."
- The same section says "Nothing outside section 2 is in the price."
- Section 6 then says "We may extend by up to one week … (at most 6 000 EUR on top of the fixed price)". The extra week is not one of the five items in section 2, yet its allowance sits inside the ceiling.
- I cannot say whether I am defending 34 000 or 40 000 EUR to my finance people.
- The extension is triggered by "Still short at the end of week 5". The draft does not say whose shortfall that is. Section 6 does not tell me what I pay if the delay is the supplier's.

**2. A late start cuts the scope, but nothing says the price changes. This bears on both the Fails clause and "what they get".**
- Section 6 says: "We cut the scope first: the inventory covers the codes in use during the last 12 months instead of 24, and the exclusions of section 3 grow by what we drop."
- The price stays at 34 000 EUR, and the draft does not say it falls. That would be a deliverable shrinking while the price stays the same.
- "Late" and "not available" are undefined. I cannot tell what triggers the cut.
- "Grow by what we drop" means I cannot know today what I am buying. Item 1 says 24 months, but section 6 says it may be 12.

**3. The price rests on a volume the draft never states. This bears on "no question left before signing".**
- The price is fixed for an inventory, a SKOS vocabulary "with a definition for each concept", and mapping tables for three systems.
- The draft gives no count or order of magnitude for the codes.
- The assumptions are only "the three code lists" and "a named data owner for each system". A buyer will ask what happens if there are 800 codes, or 80 000.
- Section 1 says "The same supplier appears under a different code in each". That reads as supplier entities, not a classification list. Section 2 treats the codes as concepts in a vocabulary. I cannot tell which of the two I am buying.

**4. Frequency of use is in scope, but its input is not in the assumptions. This bears on "in scope but not in the price".**
- Item 1 promises "its frequency of use and its owner … the codes in use during the last 24 months".
- The assumptions are: "You give us the three code lists in week 1 and a named data owner for each system … These two things are the assumptions of this offer."
- Usage frequency and the 24-month cut-off need usage or transaction data, not code lists. Nothing says who supplies that data or when.
- If it does not arrive, section 6 sends me to the scope cut in finding 2.

**5. The cost of stopping is not priced. This bears on "what it costs".**
- Section 6 says: "invoice only the work done."
- Against a fixed price, the draft gives no basis for "work done": no rate, no per-item split, no milestone amounts.
- Section 5 gives one number for five items.
- The draft has no payment schedule, no VAT statement, and no statement on expenses or on whether the workshops are on-site. I would have to ask about each before signing.

**6. The acceptance step is referred to but not defined. This bears on "no question left before signing".**
- Section 3 says implementation "can be offered once the Decision Package is accepted".
- Section 4 has the milestone "Vocabulary agreed" in weeks 3 to 4.
- The draft does not say who accepts, how, or in what time. It does not say what happens if my side does not agree the vocabulary. The only review turnaround stated is the two working days a data owner gets for questions.

**7. Duplicates and wrong records are excluded, but the mapping must still handle them. This bears on scope and price.**
- Section 3 excludes "Correcting wrong or duplicate records".
- Item 3 says the mapping tables stop "at the codes of the inventory".
- The draft does not say how duplicate or conflicting codes are mapped. They may go in as extra rows, or be flagged in the notes, or be left out. Each choice changes the work inside the fixed price.

**8. The past-work claim is thin as proof. This is the attack line; the strict test is met, but a residual point remains.**
- Section 1 says: "In 2024 Meaningfy mapped the supplier codes of two systems of Example Agency to one vocabulary, in the same six-week shape as this offer."
- It names a client, a year and a piece of work, so it passes the stated test.
- As a buyer I would still ask four things:
  - The draft names no outcome and no deliverable that I could check.
  - It names no contact I could call.
  - It compares two systems with my three, and calls that "the same … shape".
  - "Example Agency" and "Example Registry" are close enough that I might read them as one organisation. I would also wonder whether the claim is meant as a reference I may check.
- It is the only evidence in "Why us".

## Criteria with no finding

- The first criterion's "what is excluded" part. Section 3 gives four exclusions, each with a route back, and they sit clearly apart from section 2.
- The attack line, read strictly. The past-work claim names its client, year and work (see finding 8 for the residue).
- Priced but out of scope, in the plain reading. Each of the five items has a boundary ("It stops at…"), and nothing in the price list is missing from section 2. Findings 1 and 2 are the exceptions.

## Open questions (proposed criteria)

- **Terms a buyer needs to sign:** the draft should state payment terms, taxes and expenses, and the validity period of the offer. I found none of them.
- **Unexplained terms for a non-specialist budget holder:** "SKOS" and "Scaling" are not explained. "Scaling" reads as an internal product name. The criterion would be that every term can be understood without a second call.
- **Who delivers:** no named lead or team is given. The criterion would be that the buyer knows who does the work.
