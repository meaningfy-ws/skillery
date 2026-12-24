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

