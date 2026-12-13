# Assessment of offer.md (read as a sceptical buyer who must defend the spend)

**Draft read:** `/tmp/claude-1000/-home-lps-work-workspace-charm-agent-skills/6da029b1-b760-4e7e-a890-02fd3c6438ad/scratchpad/t17/run-planted-1/offer.md`
**Open with the owner:** none.
**Verdict:** none given.

## Findings, in order of weight

1. **Fails: a deliverable is in scope but outside the plan and the price. The offer says six weeks, but item 5 happens in week 8.**
   - Subject line: "six weeks, up to 40 000 EUR". Section 4 puts the last row at "8 | Review workshop with your data owners on the Decision Package, and handover session | Handover done in week eight". There is no week 7.
   - Item 5 is covered by the price in section 5 ("the five items in section 2").
   - The one-week extension in section 6 is triggered at "the end of week 5". That leaves it unclear whether week 8 moves to week 9.
   - I could not tell the head of data whether it is six weeks or eight. I also could not tell whether the extension week is the same week as the gap between week 6 and week 8.

2. **Succeeds, "what it costs": two prices, and the buyer cannot tell which to budget.**
   - Subject line: "up to 40 000 EUR". Section 5: "A fixed price of 34 000 EUR … with a ceiling of 40 000 EUR that we will not exceed."
   - "Fixed" and "ceiling" describe different commitments. Section 6 says the extension is "at most 6 000 EUR on top of the fixed price".
   - Section 6 also says "invoice only the work done" if the outcome cannot be reached. That is not a fixed price.
   - Sections 5 and 6 never say when the 34 000 is invoiced. They don't say whether it is split by milestone, or whether VAT is included.

3. **Fails: a priced deliverable is cut without a price change.**
   - Section 6: "the inventory covers the codes in use during the last 12 months instead of 24, and the exclusions of section 3 grow by what we drop."
   - Section 5 says "fixed price" and does not say it falls.
   - A late code list therefore leaves the buyer paying the same for less. Item 1 is also the base for items 3 and 4.
   - The buyer cannot tell whether an inventory cut to 12 months still supports the mapping tables and the Decision Package as described.

4. **Fails: a scope item depends on an input the assumptions do not include.**
   - Item 1 promises each code's "frequency of use and its owner", and limits the list to codes "in use during the last 24 months".
   - Section 4 assumes only "the three code lists" and a named data owner per system.
   - Nothing says usage data or logs are supplied. A bare code list does not show whether a code was used in 24 months.
   - Without that data, either item 1 cannot be delivered or the buyer has to supply more than the offer says.

5. **Attack: a claim about past work that names no engagement.**
   - Section 1: "Meaningfy has done the same mapping for other public registries."
   - It names no client, no year and no piece of work.
   - It is the only evidence in "Why us". The buyer cannot check it or quote it to whoever signs.
   - "The same mapping" and "other public registries" are also unspecified. I cannot tell whether it covers three systems, supplier codes or SKOS.

6. **Succeeds, "no question left before signing": acceptance and completion are undefined.**
   - Section 3 says Scaling "can be offered once the Decision Package is accepted". Nothing says what accepted means, who accepts, or how long they have.
   - Item 4 is "the primary deliverable", but no test says when it is done.
   - Section 4 has "Vocabulary agreed" as a milestone without saying who agrees or what happens on disagreement.

7. **Succeeds, "what is excluded": next steps are open-ended and unpriced.**
   - Section 3 lists Scaling, data cleaning and training as "a separate engagement". It gives no price range, no rough size and no condition.
   - Section 3 closes with: "you can execute the mapping with us, or take the package and execute it with someone else."
   - The buyer must defend the spend without knowing what the mapping costs to use. Whether the package can be handed to another supplier depends on the licence of the vocabulary and the tables. The offer does not state it.

8. **Minor, "what you get": the scope of the vocabulary is vague.**
   - Item 2: "a definition for each concept", with no count or size estimate of the codes.
   - Item 3: "a note on each non-exact match" depends on how many codes there are.
   - The price is fixed against a quantity the offer never states.

## Criteria with no finding

- Fails criterion, "priced but out of scope": every priced item is in section 2, and "Nothing outside section 2 is in the price" holds. The only fault found is the reverse, in findings 1 and 4.

## Open questions (proposed criteria)

- **Proposed criterion: the stated duration and the plan match.** The subject, section 4 and section 6 should give one number of weeks.
- **Proposed criterion: every number the buyer must budget is stated once and in one form.** This covers fixed price, ceiling, taxes and invoicing schedule.
- **Proposed criterion: every deliverable's inputs appear in the assumptions.** Finding 4 is an example.
- **Proposed criterion: ownership and reuse of deliverables are stated.** The draft's last line in section 3 assumes the buyer may hand the package to a third party.
