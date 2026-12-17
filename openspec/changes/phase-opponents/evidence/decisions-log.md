# Decisions log: phase-opponents

## Shaping and planning

2026-12-16 · DEC-1 to DEC-11 · Shaped from four roadmap candidates (`release-opponents`, `docs-opponents`, `devops-opponents`, `design-opponents`); `commercial-opponents` and `decision-package-method` deferred with `commercial-portfolio`; `review-profiles` stays its own EPIC. Owner away: every DEC decided by recommendation, to validate (R-0027) · `inputs/qa.md`.
2026-12-16 · DEC-12 to DEC-21 · Strengthened by an opponent's read before planning; the bet holds, the shape is corrected, not re-bet. FC-3 relocated to `write`, one covering read per workflow at its latest phase, devops adds no read · `inputs/qa.md#strengthening-pass-2026-12-16`.
2026-12-16 · plan · PLAN derived and gated the same day (`design.md`, `tasks.md`, `evidence/clarity-gate.md`). Next: stage 1 (`handover.md`).
2026-12-16 · DEC-1 · Rejected: four EPICs, each re-deciding the same rule; R-0022 favours more EPICs only when one would grow, and here the merge shrinks the total (MEDIUM against three SMALL and one MEDIUM) · R-0022.
2026-12-16 · DEC-12 · The pre-fix text stays a valid failure case: the defect shipped and was reported; 201ac9a5 removed it from the tree, not from history; the fixture is a frozen copy of the page at 0618da7b · rejected: dropping FC-3 because the ticket is fixed.
2026-12-16 · DEC-13 · Dropped from the shaping draft: documentation `write` "covered" by the `cold-read` (a paper opponent); architecting `domain` covered by the modelling read (another run, which may never start); modelling `generate` by `reviewer-single` (a second agent read in one run) · DEC-6.
2026-12-16 · DEC-14 · `infrastructure-operations` is not edited; `infra-reviewer` is mandatory only for non-trivial changes, so a trivial run would have a paper opponent · `inputs/qa.md`.
2026-12-16 · DEC-21 · The lead renames the four old `none_yet` ids to `phase-opponents` in `workflow-contract` (A-1) · the lead.
2026-12-16 · migration · Rewritten to the lean shape: the status banner and the provenance tags moved here; `design.md`'s empty `## Delivery decisions` moved below; a quotation of `stage-sessions`' frozen `docs-owed.md` ("updated with D-39") now cites `stage-sessions` D-39 · `plan-shapes.md`, the MEDIUM budget.
2026-12-16 · DEC-22 · Appetite MEDIUM → LARGE: the faithful lean form is 27,348 bytes against the MEDIUM budget of 22,528 · the owner chose it over moving the deliverable text into the spec deltas.

## Delivery decisions

2026-12-17 · D-11 · The §3 brief keeps its Review-profile criteria wording and adds the phase-read variant after it, so offer, contract and post reads keep a worded slot; D-4 said three lines change, this widens the criteria line only · stage 1 task 1.6 builder flag. Undo: restore the D-4 line.
2026-12-17 · D-12 · `make worktree-setup` links the venv (the worktree had none) · gates need it. Merge policy `merge-on: local-gates; ci-lanes: partial` (P-0009).
