# CHK-91 read against `offer-planted.md`

Task 1.2, design D-18: the planted offer must pass every line of the scope-boundary checklist
(`skills/proposal-writing/references/scope-boundary-checklist.md`), so that the planted flaws are
not the scope-and-price mismatch that CHK-91 already finds. Read on 2026-12-05 against
`offer-planted.md`, section numbers as in that file.

One limit of the read: the offers are fabricated and there is no `estimation` worksheet behind them.
Where a line names the worksheet, the read uses the offer's own plan (section 4) as the breakdown
and its section 3 as the one exclusion list.

## The one invariant

| Line | Result | Where |
|---|---|---|
| The SoW "out of scope" list equals the worksheet's exclusions (one list, two documents) | passes, with the limit above | Section 3 is the only exclusion list; section 5 says nothing outside section 2 is in the price; section 6 names what is dropped and adds it to section 3 |

## In-scope checks

| Line | Result | Where |
|---|---|---|
| Every in-scope item maps to a deliverable in the SoW and a leaf in the work breakdown | passes (after D-53) | Items 1 to 5 of section 2 map to weeks 2, 3 to 4, 5, 6 and the handover row of section 4. The first reading missed that the review workshop of that row was in no item; D-53 made it part of item 5 in both offers |
| The Decision Package is named as the primary deliverable | passes | Section 2, item 4: "The primary deliverable" |
| Each in-scope item has a stated boundary | passes | "It stops at ..." in items 1 to 4; item 5 is bounded by "a one-hour session" |

## Out-of-scope checks

| Line | Result | Where |
|---|---|---|
| Implementation and build (Scaling) is explicitly out, named as a separate engagement | passes | Section 3, first bullet: "a separate engagement (Scaling), scoped and priced on its own" |
| Every assumption that could fail has a matching exclusion or a stop/extend trigger | passes | The two assumptions (code lists in week 1; a named data owner per system, two working days) are met by the first bullet of section 6 (scope cut) and the extension and stop bullets |
| Each exclusion says when it might return | passes | Section 3: each bullet ends with when it can return (once the package is accepted; if the inventory shows the need; if the system or period is named; when the mapping goes live) |
| No exclusion in the worksheet is missing from the SoW | passes, with the limit above | No worksheet; section 6 adds to section 3 whatever it drops |

## Fixed-frame checks

| Line | Result | Where |
|---|---|---|
| The price covers only the in-scope list | passes | Section 5: 34 000 EUR "for the five items in section 2", "nothing outside section 2 is in the price" |
| Stop/extend mechanics are present: scope reduction, short extension, clean stop with partial delivery, never silent overwork | passes | Section 6: scope cut first; one-week extension inside the 40 000 EUR ceiling (at most 6 000 EUR); clean stop with partial delivery; "we do not work beyond the price without telling you" |

## Handover check

| Line | Result | Where |
|---|---|---|
| The clean-handover clause is present | passes | Section 3, closing paragraph: "you can execute the mapping with us, or take the package and execute it with someone else" |

## Outcome

Every line passes. The two planted flaws are outside CHK-91: F-1 (section 1 claims past work and
names none) and F-2 (the "week eight" milestone in section 4 lies outside the six-week offer). CHK-91 has no
line about either. The clean offer differs from the planted one in those two places only.
