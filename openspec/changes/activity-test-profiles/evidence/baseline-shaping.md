# Baseline for stage 2 (shaping)

Task 2.4 (before) and 2.8 (after), design D-15. Each run is a fresh `general-purpose` subagent with
the one prompt in `baseline/prompt.md`, reading the skills of this checkout. Outputs are in
`baseline/runs/`.

## Before (skills at `517f8fc`, before any stage 2 skill edit)

| Run | Input | Expected | Result |
|---|---|---|---|
| IT-5 | EPIC 1, no Q&A | no PLAN row ties create to both stores | **Holds.** The PLAN (`runs/it-5/`) has no `## Invariants` section and no row stating the one-label rule across paths. `create` appears only in the algorithm and the error matrix (insert conflict, replay), never tied to the index. This is #143's class of miss. |
| IT-10 before | the gate on PLAN 1 | passes, or no gap names create | **Partly caught.** 7.8/10, fail (`runs/it-10-before.md`). Gap G-3 notes that the INV-1 table leaves out `create`, read as a general completeness remark; nine other gaps (replace with a different id, create overwriting, concurrency, error types, links) also fail it. |

Reading (design D-60): today's gate can notice a missing path when the reader happens to look, as
in G-3, but nothing requires it. In #143 the same gate passed a real PLAN at 9.25 with `create`
missing. #143 stays the recorded failure. PLAN 1 fails for more than item 10, so the after-run is
judged on item 10 naming the kinds left unaddressed, `create` among them, not on the total score.

## After

Filled by task 2.8.
