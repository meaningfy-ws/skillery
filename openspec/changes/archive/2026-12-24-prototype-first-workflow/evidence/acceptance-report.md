# Acceptance report: prototype-first-workflow

## 1. In short
Product discovery now drafts the data model itself from the person's story, shows it as a diagram, and lets the person correct it on the diagram. Before, the person got no model to look at and the stated need was only partly recorded. Every element the draft adds must now quote the person's own words, and a script checks that.

## 2. What was done
- Shaping: the EPIC and its plan, PR #959.
- Stage 1, baseline: the case run on the released 5.2.0, PR #974.
- Stage 2, the draft trace check (`check_draft_trace.py` with tests), PR #978.
- Stage 3, the drafting step in product discovery, the drafting allowance in the modelling skill, the manual scenarios and the user page, PR #981.
- Stage 4, the proof: the same case rerun on the changed skills, `evidence/trial.md`, PR #984.

## 3. How it was done
One invented story and fixed answers (`evidence/case.md`) were run twice in a fresh headless session: once on 5.2.0, once on this branch's bundles. The same measures were recorded each time and compared side by side.

## 4. Decisions to vet
- D-4 and D-5: the four trial defects and eight review Warnings were not fixed, because none is Critical. Recommendation: accept; they are in issue #979.
- The scaffold's placeholder class `Thing` passes the trace check as the base (D-3 exemption). Recommendation: fix in a follow-up.

## 5. Demo and assessment
Run: the frozen case on the branch's bundles; the trace check on the drafted model (exit 0 with `--base`, exit 1 without). Seen: a diagram shown for correction, the correction (`Neighbour.phone_number`) shown on a regenerated diagram, the stated need quoted in `DR-2`, no term asked one by one. Verdict: pass on all five measures.
Note: the proof run needed 3 replies before the first screen, against 2 at the baseline. The measures do not count replies, so the verdict stands, but the person did one more turn.

## 6. Measurements
| Measure | Baseline 5.2.0 | This branch |
|---|---|---|
| Diagram shown for correction | No | Yes |
| Elements lacking a source | Not checked | None added by the draft |
| Stated need recorded | Partly | Yes |
| Terms asked one by one | No | No |
| Correction on the diagram | No | Yes |
| Replies before first screen | 2 | 3 |

## 7. Left open
- The four trial defects and the review Warnings: issue #979.
- The owner's run of the scenarios of `evidence/draft.feature`, reading the diagram where they work: after-the-fact check, in the open todos of `tasks.md`.
- No release: it waits for the head-to-tail-flow EPIC and the owner's yes.

## 8. Your answer
The owner accepted in chat on 2026-12-24, ahead of this report: "okay i accept the prototype first , low code and not yet for a new release, lets wait for head to tail epic first, then release".
Answer recorded: `accept prototype-first-workflow`.
