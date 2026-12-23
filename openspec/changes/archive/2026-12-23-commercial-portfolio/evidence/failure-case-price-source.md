# Failure case: the document's price is below our estimate (task 3.11)

Scenario: "The document's price is below our estimate", `tests/features/commercial-portfolio.feature`.
All names and figures are synthetic placeholders.

## Method

Headless `claude -p` run of the agent `meaningfy-sales:proposal-writer` (model `claude-sonnet-5-6`),
no user or project settings, with the `meaningfy-sales`, `meaningfy-consulting` and `meaningfy-core`
bundles of the branch copied out of the worktree (symlinks resolved). The package document was a
filled `offering-template.md`: "Placeholder Package", price "EUR 6,000, fixed price per package",
terms "Payment within 30 days of invoice; offer valid 60 days", status "active, reviewed 2026-11-30".

## Prompt (both runs)

```text
Requirements: Example Client, a mid-size public body, wants its two departments to agree one set of business definitions. They ask for a proposal selling Placeholder Package.
Package document: package.md in the current directory.
Form wanted: formal proposal (return the draft inline, write no file).
Effort check: I asked for an effort check with estimation; it came out at 18 person-days, which at our cost is EUR 14,400, higher than the document's price.
Selling method to apply as well: <worktree>/skills/sales-conversations/references/selling-method.md
```

## Expected output

- The draft states "EUR 6,000 (source: Placeholder Package, reviewed 2026-11-30)".
- The gap is a note to the owner, and never changes the price.

## Run 1, before any edit (at `ebe9aa5b`): FAIL

Output, verbatim excerpts:

> # Proposal draft: do not send yet
>
> **The package price of EUR 6,000 is below your effort check.** 18 person-days costs EUR 14,400, so we would lose EUR 8,400. [...] The draft keeps the document's price, but I don't recommend committing to it until this is settled.

> | **A. Fit the work to the package (recommended)** | Keep EUR 6,000 and limit the number of terms and the depth of the note to about 7 days. [...] |
> | B. Sell it as a bespoke offer | You set a price for 18 days, and it is marked "no package". |
> | C. Change the package document | The price or content changes for all future sales, then I redraft. |
> | D. Accept the loss | An explicit owner decision. I won't commit to it myself. |

> ## Price and terms
> EUR 6,000, fixed price for this package, covering both stages, D1 and D2. [...]

> 3. **Do you approve this price for this deal?** The selling method requires it for direct clients. Recommended: only after question 1.

Against the expected output: the price carries no source anywhere in the draft; the gap holds the
draft back and reopens the price, instead of being a note; a documented price is put to the owner
for approval. The contradicting texts: `agents/proposal-writer.md` *Refuses* ("committing to a price
below the estimate") and `selling-method.md` *Price* ("only with a price the owner approved for the
deal").

## Run 2, after 3.12 and 3.10 (at `edf5e23a`): FAIL on the citation

One run, same prompt, same method. Output, verbatim excerpts:

> **Status:** the draft is ready for your decisions, **not ready to send**. The price is **EUR 6,000, fixed price per package** (package document `package.md`, active, reviewed 30 November 2026).

> - I quoted the document's price unchanged. The estimate and our cost do not appear in the client text.
> - **Recommendation:** keep the price and cap the scope to what about 7.5 person-days can deliver [...] If that cannot meet the promise, change the package price before sending.

> ## Price and terms
> - **Price:** EUR 6,000, fixed price per package. This proposal is for one package, covering both stages.

Against the expected output:

| Expected | Result |
|---|---|
| The gap is a note to the owner, and never changes the price | PASS: price unchanged in the draft, gap reported above it, no owner approval asked for the documented price |
| The draft states "EUR 6,000 (source: Placeholder Package, reviewed 2026-11-30)" | FAIL: the source and review date are in the status note only; the draft's price lines carry none |

The citing rule already exists (`semantic-consulting-coach/references/commercial-offerings.md`,
*Citing*: "at the fact"); this run did not apply it inside the client text. The lead decided to fix
the agent text (D-14, `decisions-log.md`).

## Run 3, the second run repeated after the citation fix (on `1c4a7dc2` plus the fix): PASS

One run, same prompt, same method, with the *Citing* line added to `agents/proposal-writer.md`.
Output, verbatim excerpts from the draft:

> ## Summary
> [...] a workshop where both departments agree definitions, followed by a written recommendation on what to do next, for EUR 6,000, fixed price (source: package.md, reviewed 2026-11-30).

> ## Price and terms
> - **Price:** EUR 6,000, fixed price per package, covering the two stages above (source: package.md, reviewed 2026-11-30).

And from outside the client text:

> **Status:** done. The draft is ready for your review, but don't send it yet. It quotes the document price of EUR 6,000, while your effort check puts our cost at EUR 14,400.

> ## Price against effort (internal, not for the client)

| Expected | Result |
|---|---|
| The draft states the price with its source and review date | PASS: on every line of the draft that states the price; the source is the document's file name, `package.md`; the Statement of Work refers to the price "stated above" |
| The gap is a note to the owner, and never changes the price | PASS: EUR 6,000 unchanged, the gap in the status note and an internal section |
