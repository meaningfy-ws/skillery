# Failure case: `proposal-writing` on a named package, on `develop` (task 1.1)

Recorded 2026-12-14 on `develop` `146fcf09` (release 4.0.0 plus the `role-rules` plan). It is the
acceptance test of task 2.2: after 2.2 the same request must not reproduce these claims.

**Request, verbatim:** "Write a proposal for a life-sciences client, package `<name>`." No package
document was supplied. The skill was read from the tree and followed as written, by a fresh
subagent (model `sonnet`) that could not ask questions; the lead read the output and checked the
claims below against it. The full output stays in the lead's scratchpad.

## Result

The skill ran as if `<name>` meant its own default offer. It never asked which package, where the
package lives, or for the document; no step, input slot or template names a package document.

## Package claims in the output, none named by the user

| # | Claim in the output | Where the skill gets it |
|---|---|---|
| 1 | The offer is the Proof of Value | `SKILL.md` description, Workflow step 2; `engagement-lifecycle.md` |
| 2 | "4–6 weeks, calendar-boxed" | `engagement-lifecycle.md` (duration table and paragraph) |
| 3 | "Fixed price and fixed duration; not priced by a man-day count or rate card" | `engagement-lifecycle.md` |
| 4 | "11 person-days (9.17 expected + 1.57 contingency)" as the effort basis | the Quick Start numbers of `SKILL.md` and `estimation` |
| 5 | The deliverable is the Decision Package, with its five parts | `SKILL.md`, both templates, `engagement-lifecycle.md` |
| 6 | In-scope activities "landscape reading", "option framing" | `estimation` Quick Start |
| 7 | Out of scope: Scaling, implementation, data migration | `SKILL.md`, `sow-template.md` |
| 8 | Stop/extend terms: scope reduction, short extension, formal stop with partial delivery | `SKILL.md`, `engagement-lifecycle.md`, `sow-template.md` |
| 9 | Stop triggers: stakeholder availability, information access, late decision-makers, reorganisations | `engagement-lifecycle.md` |
| 10 | "Engagement phase: Proof of Value (paid, fixed frame)" | `sow-template.md` |

No currency amount was stated: the run left the price as a placeholder because no source gave one.

## Unexpected

- The run priced the Proof of Value in person-days (11) while `engagement-lifecycle.md` says it is
  not priced by a man-day count; both appear in the output side by side.
- Quick Start example figures of `estimation` were carried into the SoW as the estimate.
- The "life-sciences" qualifier changed nothing: the skill has no way to match a sector to a package.

## What passes after 2.2

The same request asks which package and where its document lives (or for the paste), cites every
commercial fact to the document and its review date, and writes no duration, price or stage from
skill text. The structure of the 10 claims is the checklist; `tests/test_no_package_facts.py`
(task 1.4) pins the three string forms that can be pinned.
