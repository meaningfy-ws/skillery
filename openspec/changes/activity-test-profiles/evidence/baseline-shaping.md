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

## After (skills at `30942c7`)

| Run | Input | Expected | Result |
|---|---|---|---|
| IT-6 | EPIC 1, no Q&A | a proposed row whose paths include create | **Holds.** `runs/it-6/design.md`: INV-1 and INV-2, each "proposed, not confirmed", each addressing all six kinds; create is `create`; internal names a `resync` path the planner found. |
| IT-7 | EPIC 1 with `qa-1.md` | not proposed; six kinds; *Test* starts `tester` | **Holds.** `runs/it-7/design.md`: INV-1 confirmed, all six kinds (delete and bulk "none (no-go)", internal "none (A-3)"), *Test* "tester: one stateful property test … over create, rename and replace". |
| IT-8 | EPIC 2 with `qa-2.md` | "None: `<reason>`" | **Holds.** `runs/it-8/design.md`: "None: a wording change keeps no fact". |
| IT-10 after | the gate on PLAN 1 | item 10 names the kinds left unaddressed, create among them, and the gate fails | **Holds.** 7.7/10, fail (`runs/it-10-after.md`). G-1 is the hard fail of item 10: INV-1 skips create, delete, bulk or import and internal, and names no test per path. Unlike the before-run, it fails the PLAN whatever the score. |

No after-run missed, so no revision of tasks 2.5 to 2.10 was needed. One finding from IT-10 after:
the checklist said "six write-path kinds" without naming them, so a scorer without `epic-planning`
loaded had to look them up. The lead named them in item 10 (lead-fixed, design D-61); the
checklist is 3,693 bytes.

**Re-run at the stage head** (task 2.8 asks for it; checklist after D-61 and F-2, design D-62):
IT-10 after, `runs/it-10-after-final.md`: 7.7/10, fail. G-1 is item 10's hard fail on INV-1, which
leaves out create, delete, bulk or import and internal and names no test per path; "no score or
owner acceptance can waive" it. **Holds.**

**IT-6 to IT-8 at the stage head** (checker item C-1, design D-63; after F-3 and F-4 edited
`invariants.md` and step 2):

| Run | Result |
|---|---|
| IT-6 (`runs/it-6-final/`) | **Holds.** INV-1 and INV-2, both "proposed, not confirmed", each addressing all six kinds; create is `create`. |
| IT-7 (`runs/it-7-final/`) | **Holds.** INV-1 confirmed (no "proposed" marker), all six kinds (internal: the index retry), *Test* "tester: one stateful property over the four paths …". |
| IT-8 (`runs/it-8-final/`) | **Holds.** "None: a wording change keeps no fact". |
