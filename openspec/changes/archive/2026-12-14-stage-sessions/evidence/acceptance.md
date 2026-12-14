# Acceptance: stage-sessions

Verdict: **accepted** by the developer on 2026-12-14 (LARGE: the demo is mandatory).
Demo prepared by the lead the same day, after the stage-3 merge (PR #527, `c131f71e`).

## What was shown
The `@manual` scenarios of `tests/features/flow-delivery.feature` were run on this EPIC's own last
stage, a real EPIC:

- One session ran stage 3 from its hand-over note to the merge and went straight on to accept; no
  fresh session between the stages of one EPIC.
- Building asked the developer nothing. The one extra request (navigator default loose, D-39) came
  from the developer and was recorded as a `D-n`.
- The lead read gate verdict lines only (`PASS make validate @aae90c2`); a `+dirty` verdict was not
  merged, the tree was cleaned and the gates re-run.
- `merge-ready.sh local-gates` returned the merge commit's head only after the note was the last
  commit; the merge went through with CI advisory.
- The review ran as the deep review (three single runs on a recorded risk), one Critical group was
  fixed once (D-40), and one verifier checked the fix. The named agents `plan-attacker`,
  `gate-runner` and `verifier` are in the catalogue; the installed plugin 4.0.0 still has `checker`.

## Success measure
Tokens per stage: OQ-2, re-measured by the owner with `token_anatomy.py` one week after the stage-1
merge. Not measured here.

## Not shown
The planning-side agents (`plan-attacker`, `gate-runner`) were not run on a live shaping session.
