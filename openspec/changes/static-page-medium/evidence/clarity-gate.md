# Clarity gate: `static-page-medium`

EPIC readiness check, 2026-12-24, inline: kind named; success measure with inputs, baseline, target
and "not reached by"; a demo to watch; no-gos; every key decision a `DEC-`; parents and
`Starts after:` on their lines. Pass.

Plan attack, 2026-12-24, inline (MEDIUM). Each break fixed before run 1:

| Break | Fix |
|---|---|
| A target `data.js` that links to `index.html` overwrites the page | D-2 refuses a link |
| Two instance files with one stem silently overwrite each other in `window.DATA` | D-2, a test |
| A delivery subagent asks the business user for a medium, or guesses | D-4, error matrix |
| A change of medium deletes uncommitted screens | D-4 commits first |
| A task edits skill assets and leaves `bundles/` stale | `make bundles` in tasks 1.2 to 1.4 |
| "One command" counted the copy commands, so the target could not be met | the measure counts installs and starts |

Run 1, inline: gaps: (a) D-3 did not say how a static screen is built or switched; (b) task 1.1 cited
the baseline protocol without its path and anchor; (c) D-4 worded the delivery subagent's fallback
ambiguously. All three fixed.

- run 1, 2026-12-24, 8.8/10, fail
- run 2, 2026-12-24, 9.3/10, pass

Plan attack on the revision for the owner's answer 3 (a browser test per static prototype),
2026-12-24, inline. Each break fixed before run 3:

| Break | Fix |
|---|---|
| The static template gets a `package.json`, so "a `package.json` means React" misreads it | D-4 uses `vite.config.ts` |
| A test that only compares strings lets a typed row equal to the data pass | D-6 empties the data and counts rows |
| `data.js` overwrites the emptied data before the page reads it | D-6 defines `window.DATA` read-only |
| A detail screen cannot be reached once the lists are empty | D-6 limits the empty-data test to screens reached without a row |
| The first screen changes home, so the shipped home test fails and invites a skip | D-6 says it is rewritten |
| Installing before the first screen breaks the success measure | D-6 installs after the screen is seen |

- run 3, 2026-12-24, 9.2/10, pass

