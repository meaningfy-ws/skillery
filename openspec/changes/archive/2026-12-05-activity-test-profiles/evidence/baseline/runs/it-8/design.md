> Derives from: EPIC "Rename a skill's Quick Start heading to Example" (`epic-2.md`, appetite TINY), DEC-1

## Context

`skills/clarity-gate/SKILL.md` has the heading `## Quick Start` (line 21). The section under it is a
worked example, not a start-up path, so the EPIC renames the heading to `## Example` (DEC-1). The
text under the heading and every other skill stay unchanged (No-gos).

Read while planning: the EPIC, `qa-2.md`, `skills/clarity-gate/SKILL.md` headings, a search of the
repo for `#quick-start` anchors pointing into `clarity-gate` (none found), and the tests and tools
that assert a `## Quick Start` heading (only `tests/test_rulebook.py:657`, which checks the rulebook
skill, not `clarity-gate`).

## Goals / Non-Goals

**Goals:**

- G1: `skills/clarity-gate/SKILL.md` has `## Example` where `## Quick Start` was, with the body unchanged.
- G2: No link in the repo points to the removed `#quick-start` anchor of `clarity-gate`.
- G3: `make validate` stays green.

**Non-Goals:**

- Renaming the heading in any other skill (DEC-1).
- Editing the text under the heading (No-go).
- Changing the skill-authoring standard that names a Quick Start section (see RISK-1, Q-1).

## Decisions

- **D-1**: The edit is the heading line only; the diff of `skills/clarity-gate/SKILL.md` has one
  changed line. Carries out DEC-1.
- **D-2**: The anchor check is a repo-wide text search for `clarity-gate` links ending in
  `#quick-start` (including the generated `bundles/` tree, which links back by symlink and so
  needs no separate edit). Any hit is fixed to `#example` in the same change. Answers the EPIC's
  rabbit-hole.
- **D-3**: No new automated test. The change is one heading; the check is the diff plus
  `make validate`. No existing test is moved or rewritten, so no CI lane changes.
- **D-4**: No version bump or CHANGELOG line is planned here; a wording tweak goes by direct PR per
  `AGENTS.md`. Assumption A-3 below.

## Algorithm / approach

1. Search for links to the old anchor (D-2). Expected result today: none.
2. Edit line 21 of `skills/clarity-gate/SKILL.md`: `## Quick Start` becomes `## Example`.
3. Run `make lint`, then `make skill-inventory` (expect no diff, since the description is
   unchanged), then `make validate`.
4. Check the diff: one line in `skills/clarity-gate/SKILL.md`, plus any anchor fixes from step 1.

Idempotency: the edit is safe to replay; a second run finds `## Example` and changes nothing.

Worked example. Before: `## Quick Start` followed by the example paragraph. After: `## Example`
followed by the same paragraph, byte for byte.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Rename `Quick Start` in every skill with find-and-replace | Edit the one line in `clarity-gate` | DEC-1 and the No-go on other skills |
| Reword the example while the file is open | Leave the body untouched | No-go: no change to the text under the heading |
| Hand-edit `bundles/` or `docs/skill-inventory.md` | Regenerate with `make bundles` / `make skill-inventory` if they change | Generated files are written only by their generator |

## Invariants

None: a wording change keeps no fact (developer's answer in `qa-2.md`, Q2). The heading text is held
in one place and no stored data has write paths.

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A link points to `clarity-gate` `#quick-start` | Step 1 search; `make lint` link check | Change the anchor to `#example` in the same change |
| A lint or test requires `## Quick Start` in every skill | `make validate` fails | Stop; take it to the developer as RISK-1 (re-shape or accept), do not weaken the check |
| The body under the heading changed | Diff shows more than the heading line (and anchor fixes) | Revert the extra lines |
| Another skill was touched | Diff lists another `skills/*/SKILL.md` | Revert it (No-go) |

## Risks / Trade-offs

- **RISK-1**: The skill standard (`docs/development/README.md` §4 and §9, `creating-skills.md`) asks
  every skill for a "Quick Start with one worked example". Renaming the heading may read as a
  breach of the Definition of Done, or a future check may require the heading by name.
  Likelihood: medium. Impact: low (a review comment or a later lint failure). Mitigation: no check
  enforces it today (searched `tools/`, `tests/`); raise Q-1 before merge. Not elicited in `qa-2.md`;
  proposed by the planner.
- **RISK-2**: An external link (outside the repo) to the old anchor breaks. Likelihood: low.
  Impact: low. Accepted: outside the repo's control.

## Open Questions

- **Q-1**: Does the developer accept that `clarity-gate` departs from the "Quick Start" heading
  named in the skill standard, or should the standard allow `## Example`? Recommendation: accept
  for this skill only, as DEC-1 says each skill is judged on its own.

## Assumptions (recorded, not asked: the planner could not ask)

- **A-1**: No risk question was answered in `qa-2.md`; RISK-1 and RISK-2 are the planner's proposals.
- **A-2**: No test scenario was elicited; for a TINY wording change the acceptance check is the
  diff plus `make validate`, with no `.feature` file.
- **A-3**: No CHANGELOG line or `VERSION` bump; the developer may add one at release.
- **A-4**: "Links to the old anchor" covers links inside this repository only (RISK-2 covers the rest).
