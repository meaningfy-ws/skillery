# Acceptance report: epic-portfolio-review

## 1. In short

On 2026-12-16 a review of the nine open EPICs (planned pieces of work) found their status text disagreeing with the repository in every group. The review worked but ran on one person's improvisation and cost a whole session. This EPIC adds a method for it: a skill, `epic-portfolio-review`, and a script that prints the facts first (what git and the files say), so no status line can contradict them. The planner agent gains the review as its one separate kind of session. Any session can now review all open EPICs in one sitting and end with the owner's decisions applied and one hand-over note per group.

## 2. What was done

- **Stage 1** ([#692](https://github.com/meaningfy-ws/skillery/pull/692), [#695](https://github.com/meaningfy-ws/skillery/pull/695)): the frozen test fixture, the scenario and the planning corrections; the blocker on the size budget cleared.
- **Stage 2** ([#699](https://github.com/meaningfy-ws/skillery/pull/699)): the review skill and its facts script, eight checks (PF-1 to PF-8), layered as the repository's architecture rule asks.
- **Stage 3** ([#702](https://github.com/meaningfy-ws/skillery/pull/702)): the method's assets (overlap taxonomy, deferral note, cluster brief, cluster record), the planner agent text, four Gherkin scenarios, the boundary lines in `epic-planning` and `spec-stewardship`, the changelog line.

## 3. How it was done

Test-first, one stage per session. The script only reads (it never writes). A frozen fixture built from commit `f6274ee9` proves it flags the eight seed rows and not a clean control. Each stage had reviewers and a checker; local gates passed on every merged head.

## 4. Decisions to vet

DEC-1 to DEC-16, INV-1 to INV-5 and the scenario sign-off (OQ-1) were never validated one by one; they stand by recommendation (decisions log, closing round). Recommendation: accept them, reopen any you disagree with. Delivery decisions:

- **D-12 / D-15**: 4.2 KB of repeated prose was cut from the change files to meet the LARGE size budget; they may not grow. Recommendation: accept.
- **D-27**: a design review found the first planner text split shaping and planning into two sessions, which undid an earlier decision (`lean-shaping-planning` DEC-2). Fixed: one shaping-and-planning session stays; the review is the only separate kind. Recommendation: accept.
- **D-28**: eight review findings below the severity floor, kept as notes, no issue opened. Recommendation: accept; (a), a two-way dependency between `epic-planning` and the new skill, is the one worth a later look.
- **D-29**: task 3.9 was ticked on the facts run alone. Recommendation: accept.

## 5. Demo and assessment

Run: the facts script on the repository (`evidence/acceptance.md`, `evidence/portfolio-report.md`): exit 0, nothing skipped, 857 of 2,437 commits carry a trace line, three open changes listed, 37 flags with evidence on every row. Seen: it finds the same kinds of mismatch the hand review of 2026-12-16 found (a task not ticked while its files changed, siblings named as open after archiving, changes naming each other's scope). Partly shown, not passed in full: a real review with you in the loop, the hand score of the 2026-12-16 session (the *without* baseline) and the *with* arm were **not run** (no model spend approved, RISK-4).

## 6. Measurements

The PLAN's target (all eight seed rows flagged, a clean control not flagged, every skipped check listed) is held by the fixture tests, which pass in `make validate`. The *with* versus *without* score is not measured.

## 7. Left open

- The *with* arm and the baseline need your approval row (OQ-2), or acceptance of "not run".
- The eight under-floor findings of D-28 and five of D-24 (for example a malformed `roadmap.yaml` raises a traceback instead of a skip).
- Release: this is a new skill, so the next release is a minor version.

## 8. Your answer

Reply `accept epic-portfolio-review` or `reject epic-portfolio-review: <what is wrong>`. To accept without the *with* arm, say so; the report then records "not run".
