# Decisions log: roadmap-dates

## Shaping and planning

2026-12-16 · DEC-1 to DEC-7 · Shaped with the owner in two rounds, re-shaping the candidate `roadmap-dates` (`roadmap-spine` OQ-1); DEC-7 by recommendation, to validate (OT-2) · `inputs/qa.md`.
2026-12-16 · plan · The PLAN was derived and gated (`evidence/clarity-gate.md`) · the proposal's banner said "PLAN not derived yet" before that.
2026-12-16 · order · The owner ordered this EPIC after `branch-discipline`, which derives a live EPIC's branch (DEC-5) and edits the same files · same files.
2026-12-16 · migration · Rewritten to the lean shape (`lean-shaping-planning` D-9): the status banner moved here; Why before Appetite; parents on one line; slug anchors replaced by short ids; the DEC form · the skeletons of `plan-shapes.md`.
2026-12-16 · order · Starts after none: `branch-discipline` was merged into `roadmap-lead`, and the owner chose that both start and the second to land rebases (`roadmap-lead` DEC-15) · the closing round of `roadmap-lead`.
2026-12-22 · plan · The PLAN was revised against today's repository and needs a new gate run; the scores of 2026-12-16 are of the earlier PLAN. It stays, not dropped as the parked form asks, by the owner's decision to refresh and re-gate · `inputs/portfolio-review-2026-12-22.md`.
2026-12-22 · DEC-1 · The stage line moves from the last commit before the merge to the commit of the stage's last task; assumed, to validate (OT-2) · `merge-ready.sh` refuses a merge when another file changed after the gates.
2026-12-22 · DEC-3 · The rate counts every archive folder with a readable appetite; the start is the later of the two dates (already in D-4 of the gated PLAN); the scope is assumed, to validate (OT-2) · archived EPICs leave `roadmap.yaml`.
2026-12-22 · A1 · Fixed: bars are tagged by position, a deferred EPIC gets no forecast, nor does one waiting for an EPIC with no end (DEC-3, assumed, OT-2); the deferred-or-waiting test keeps every assertion · halted work was drawn as live.
2026-12-22 · A2 · Fixed: the gate date is the last passing run not later than the first stage line (DEC-1, assumed, OT-2; D-2) · a new gate during delivery hid the work before it and shrank the rate. Not covered: a change without a stage log, which has no date to compare with (RISK-1).
2026-12-22 · A3 · Fixed: no `crit`, a sentence above the chart, a note for a past end, sizes read without bold (task 2.3, new; the living spec asks no bold) · the forecast read as a commitment. The rate is now 40 days over 197 units, 49 folders. OT-3 is open again and 2.4 waits for the owner's answer.
2026-12-22 · A4 · Fixed: every EPIC with a date has an actual bar, a gated one on its gate day (D-3) · the success measure broke.
2026-12-22 · A5 · Fixed: D-2 reads the last passing run line, as DEC-1 and the spec say · a later failed run erased the date.
2026-12-22 · A6 · Fixed: 1.7 and 2.7 tell the lead to add this change's own stage line; RISK-5 says the date is the end of building · the installed skill may lack the rule.
2026-12-22 · A7, A8 · Fixed: D-3 gives the note's condition; D-5 gives actual and planned bars distinct ids · same finding as G5 and G1. The three surplus anti-pattern rows are cut.
2026-12-22 · gate run 4 · The six gaps are fixed: no dated line at all; a target behind an EPIC with no end, and INV-4; the target note's condition; which notes give way under 3 rated EPICs; who finds a bad log date; the "no" branch of OT-3, below. The planned bar's start rule moves from D-4 to D-3, since target bars need it. OT-3 is now asked before stage 2, as 2.1 writes types that depend on it · `evidence/clarity-gate.md`.

2026-12-22 · OT-3, DEC-3 · Closed, no forecast. The owner (Eugeniu Costetchi), in the lead's question round, as the lead relayed it: "Drop the forecast: keep target and actual bars only. Tasks 2.3 and 2.4, the rate and its invariants go; the PLAN gets smaller and its largest open ambiguity closes. It can come back as its own change once there is more rate data." The list below is applied; the start rule moves to DEC-2; tasks 2.5 to 2.7 are now 2.3 to 2.5, the other ids keep their numbers. Beyond the list: `units`, `_UNITS` and their test go in 2.4, since only the relative chart used them. The lines above keep the old numbers · RISK-2, 1 day up to LARGE.

### If OT-3 is answered no

Applied 2026-12-22, kept as the record of what a later forecast change starts from. The planner cuts:

- **EPIC:** DEC-3 and the forecast in the outline and in What Changes.
- **`design.md`:** D-4, INV-3, RISK-2; in D-1 `units`, `deferred`, `forecast`, `rated`, `days`; D-3's notes
  `no forecast` and `forecast end has passed`; D-5's `forecast` text, sentence and single line; `b` in
  example 1; the `no forecast` notes in example 2, where `d` and `e` stay; INV-4's test moves to 2.2; the
  `forecast` assertion in D-9.
- **`tasks.md`:** 2.3, 2.4, OT-3; the forecast EPIC in the pinned text of 2.5.
- **`specs/roadmap-dates/spec.md`:** every forecast sentence; the scenarios "A forecast after a
  dependency", "Too few archived EPICs" and "An archived EPIC the roadmap no longer lists"; in "A deferred
  EPIC and the one that waits for it", all but the bar that is not marked active.

What stays: D-3's start rule, for target bars (DEC-2), where an end is then an archive date or a `target`;
`newest`, still over every archive folder; both `target` notes; INV-4. An EPIC without a target has only
its actual bar, or the line `not drawn`.

### Re-shape of 2026-12-22

The owner changed the direction: stages instead of dates, one HTML page. His words, and what moved:
`inputs/reshape-2026-12-22.md`. The lines above are of the EPIC before it.

2026-12-22 · re-shape · EPIC and PLAN rewritten under the same id; the capability `roadmap-dates` and the `epic-delivery` delta are gone, `branch-lifecycle` is new; the parked line goes · the owner's words.
2026-12-22 · DEC-1 · Dropped: dated lines, the stage line, `evidence/stages.md` · it served dates only.
2026-12-22 · DEC-2 · Dropped with its invariant INV-2: no `target` · it served dates only.
2026-12-22 · DEC-3 · Stays dropped, no forecast · the owner, earlier the same day.
2026-12-22 · DEC-4, DEC-5, DEC-6 · Kept; the lanes take the page's own order, the branch goes to the HTML page, the title is the last stage so that it can be cut · none of them is about dates.
2026-12-22 · DEC-7 · Dropped: the initiative's typed `branch` stays · never validated, and neither goal needs it.
2026-12-22 · DEC-8, DEC-9, DEC-10 · New: the stage as the unit, one HTML page, Mermaid from a pinned CDN; the scale, the end of `--format` and the CDN are assumed, to validate (OT-1) · the owner's words and `evidence/spike.md`.
2026-12-22 · invariants · INV-1 kept, INV-4 restated in slots, INV-5 new (every EPIC in the tables, the graph and the Gantt) · `design.md`.
2026-12-22 · DEC-8 · Changed by the owner: "bar per epic, apetitie and number of stages must influce the "duration"/length of the epic"; the formula, appetite units + stages, is assumed, to validate (OT-1); INV-6 is new, INV-4 counts units · `inputs/reshape-2026-12-22.md`.
2026-12-22 · DEC-9 · Decided by the owner: "Local checkout" for reading the page, and "Yes, remove it" for the Markdown output and `--format`; RISK-1 accepted · same file.
2026-12-22 · DEC-10 · Decided by the owner: "Pinned CDN" · same file.
2026-12-22 · D-11 · New: a size is read without bold, since 12 of 21 bars would ignore the appetite; the axis ticks every seven units · `evidence/spike.md`, *Length*.
2026-12-22 · D-1 to D-11 · Revised once after gate run 7 (4 gaps) and the plan attack (10 findings): stages as the generator counts them today; both diagrams after the "General" section, at a fixed size; ticks by chart length; a deferred bar says so; the browser check has an owner and a file; `HTML_PAGE` keeps its name, `PAGE` goes; the summary shows on narrow screens and its owner's facts move to `notes`; RISK-5 and RISK-6 new, RISK-2 folded into the error matrix · `evidence/clarity-gate.md`.

## Delivery decisions

2026-12-22 · D-1 · Stage 1, tasks 1.3 to 1.8 built by one bundled builder in one tree and committed as one commit, not six · the tasks share files and the page tests fail between them; one gate run covers the six.
2026-12-22 · D-2 · Stage 1 review (PR #884, correctness and design, 0 Critical, 2 Important, 4 Minor): all six rejected under the floor, listed in issue #885 · only a Critical is fixed; the browser check on the stage head (I1) stays with OT-2, and the README and CHANGELOG lines (I2) are tasks 2.6 and 2.10.
2026-12-22 · D-3 · `tools/roadmap/diagrams.py` imports `view` relatively · the first full gates failed three tests because the installed package `skillery_roadmap` could not import `tools.roadmap.view`.
2026-12-23 · D-4 · Stage 2 (PR #890) security surface stays `no` after the checker's one finding · the diff only changes a constant page file name in existing git calls of `merge-ready.sh` and `roadmap-merge-hook.sh`; no subprocess is added, no input reaches it, so no tester runs. Minor wording left over is under the floor.
2026-12-23 · D-5 · Stage 3 (PR #895) security surface `no`, tester `no`; the review's two Minor findings (a missing space at derive.py:479, proposal titles that repeat the EPIC id) are under the floor, listed in issue #885; the checker passed with unmet=0 · the diff reads one title line from proposal.md.
2026-12-23 · D-6 · At the archive the page requirement is removed and re-added as "The roadmap is one generated page, kept fresh", its text and scenarios unchanged · a MODIFIED delta may not drop the two Markdown-page scenarios, so `openspec validate --strict` refused it. Undo: revert the archive PR.
