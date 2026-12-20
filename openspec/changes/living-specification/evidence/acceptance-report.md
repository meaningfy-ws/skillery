# Acceptance report: living-specification

## 1. In short

Rules about where a fact lives were spread over five skills, and two of them disagreed: the writing
skill sent writers to a memory file for a project's terms, while two others say a memory file is
only a pointer and never the truth. This change adds one small skill, `living-specification`
(in the `meaningfy-architecture` bundle), that owns those rules. It also tells planners to test each
new requirement for fit (does it need an architecture or modelling shape first, or can it ride
along?) and to treat anything an agent derived from the owner's story as a draft until the owner has
read it back.

## 2. What was done

- Stage 1, the skill: the skill itself, its routing row, its probes, a tripwire against restating
  its rules elsewhere, the README and CHANGELOG, and a cold read before and after
  ([PR 770](https://github.com/meaningfy-ws/skillery/pull/770)).
- Stage 2, the neighbours cite it: seed intake points to the fit test, the architect to the
  read-back, and the writing skill no longer names the memory file; none of the three grew
  ([PR 771](https://github.com/meaningfy-ws/skillery/pull/771)).
- The owner's answers on two risks were recorded
  ([PR 773](https://github.com/meaningfy-ws/skillery/pull/773)).

## 3. How it was done

One new skill of 5,335 bytes (limit 6,144) holds the rules: a table of today's homes, the fit test,
the ride-along and the read-back line. The three neighbours each gained one pointer sentence and
lost an equal amount of prose, so none is larger. No script, template or agent was added.

## 4. Decisions to vet

- D-1: one line in use case UC-W19 gained a `served_by` entry because the use-case coverage check
  needed it. Recommendation: keep; it is a one-line edit, reversible by revert.
- The owner has already decided RISK-4 and RISK-5 (2026-12-20, "yes, accept your recommendations").

## 5. Demo and assessment

The demo is the trial run: at a real shaping session the planner writes a `fit:` line and a
`read-back:` line in `inputs/qa.md` unprompted (`features/living-specification.feature`, tagged
`@manual`). It has **not run yet**, because no shaping session has happened since the merge. Result:
not yet run, neither pass nor fail. The cold read (section 6) is the evidence so far.

## 6. Measurements

Six fixed questions on where a fact lives, put to a reader who has only the skills named
(`evidence/cold-read.md`):

| | Before (neighbours only) | After (the new skill only) |
|---|---|---|
| Right answers | 0 of 6 | 6 of 6 (5 of 6 on the first read; one table row reworded, re-read once) |

Target 6 of 6: met. `technical-writing` no longer names the memory file: met (0 matches).

## 7. Left open

- The trial run (section 5). Per the owner's decision on RISK-4 the archive waits for it.
- Seeding the target framework into the table of homes waits for the later EPICs
  (`architecture-records`, `use-case-requirements`), which start after this one.

## 8. Your answer

Reply `accept living-specification` or `reject living-specification: <what is wrong>`. Accepting
this report merges the close PR; the archive still waits for the trial run.
