# EPIC: A lighter review, restructured

> **Golden thread.** Parents: the living specs `pr-review-modes`, `epic-delivery` and
> `session-retrospective`; issues #391, #392, #424 and #385. Source: `delivery-economy`'s stage 2 as
> re-shaped on 2026-12-13 (its DEC-7, DEC-8 and DEC-14 to DEC-20, design D-5 to D-7, D-14 and
> D-15), archived under
> [`../archive/2026-12-13-delivery-economy/`](../archive/2026-12-13-delivery-economy/proposal.md).
> Seed: [`inputs/seed.md`](inputs/seed.md); evidence:
> [`inputs/review-investigation.md`](inputs/review-investigation.md); answers:
> [`inputs/qa.md`](inputs/qa.md).
> **Starts after:** `workflow-engine` archived. Siblings: `flow-delivery` and `evidence-scope` edit
> `epic-delivery` too; neither waits, whichever lands second rebases.

> **Folded in, 2026-12-13, after the gate:** the former EPIC `retire-scenario-sign-off` (the owner's
> request to stop signing off scenarios; rule R-0033 already stops the step in practice) is task 2.10.
> Its seed and hand-over are in
> [`inputs/retire-scenario-sign-off-seed.md`](inputs/retire-scenario-sign-off-seed.md) and
> [`inputs/retire-scenario-sign-off-handover.md`](inputs/retire-scenario-sign-off-handover.md).

## Appetite

**LARGE** (DEC-1). A boundary moves inside one skill and its agent, five lenses becoming three; the
navigator's lens ids, the workflow file's review sets, `epic-delivery`'s review text and
`session-retrospective`'s cost record follow; the id change is breaking. No new skill, agent or
bundle. Four elicitation rounds at most; round 1 is answered.

## Why

Reviews cost little but return little. Over the two weeks to 2026-12-13, review, checker and tester
runs cost about $374 of $7,965 (4.7 %), and the leads accepted 41 of 462 reviewer findings and 2 of
34 checker findings (`retro-2026-12-13.md`). Over runs that recorded acceptance the rate is 25 %
(310 of 1,225), and most of what was accepted was not Critical. Five lenses report one defect at
several scales, each run walking its whole catalogue region. `delivery-economy` re-shaped this
review and the owner re-planned it as its own EPIC, so that no stage waits for `workflow-engine`'s.
The investigation (`inputs/review-investigation.md`) then checked the re-shape against every
accepted Critical and found it holds, with three adjustments, which this EPIC folds in.

## Solution outline

Outcomes, read on the next two EPICs delivered under the new text (DEC-8).

1. **Three lenses, each run reading the diff.** `correctness`, `design` and `security` replace L1
   to L5; a run reads the diff, the spec and the gate report and reports real defects, skipping what
   a named static check enforces (DEC-2, DEC-3).
2. **Fewer runs, none where nothing is unseen.** One `correctness`+`design` run per stage; from
   LARGE up a small stage gets none, counted so that skill Markdown counts; the epic end reads only
   what no stage's review saw (DEC-4, DEC-5).
3. **Security goes where it was caught.** On a security surface the adversarial tester runs with the
   security checklist; the checker confirms the lead's security-surface line; the `security` lens
   runs only in the three-run deep review on a recorded risk. The five-lens deep review is retired
   (DEC-6).
4. **Reports that can be acted on.** Every Critical in full, at most five Warnings per lens, floor
   items to one follow-up issue; a named option fixes every finding (DEC-7).
5. **Our own numbers decide the next step.** Each EPIC records its review runs, tokens and accepted
   findings per lens, and the combined run's recall per region; a miss restores two runs (DEC-8).

The total saving is small, about $0.59 to $0.70 per stage; the gain is fewer runs with nothing
to accept and a lead who reads less.

## Key decisions

The decisions of `delivery-economy` are carried over with the owner's answers of its round 3; its
ids are given so the spec deltas' citations stay valid.

- **DEC-1**: LARGE, one EPIC. Reason: a boundary moves inside a skill and its agent, code changes
  in the navigator and `session-retrospective`, and the change is breaking. Rejected: MEDIUM
  (owner, round 1).
- **DEC-2** *(was DE DEC-14)*: Three lenses: `correctness` (L2's region), `design` (L3, L4 and L5)
  and `security` (L1). Word ids, so a renamed lens is never read as an old one and `architecture`'s
  L1 to L4 levels no longer collide. The `cosmic-python` catalogue is regrouped, not edited.
  Rejected: one review with no lenses; keeping five; keeping the L ids.
- **DEC-3** *(was DE DEC-15)*: A run is diff-driven: read the diff, the spec and the gate report,
  look for defects, cite a catalogue id where one applies, stay silent where nothing is wrong, skip
  entries a static check named in the brief enforces. Rejected: exhaustive minus static checks.
- **DEC-4** *(was DE DEC-16, amended by the investigation)*: From LARGE up, a stage that is not the
  last build stage, has no recorded risk, touches no security surface and adds at most 150 lines
  outside `tests/` and `docs/` gets no review run; the checker stays and the epic-end runs read it.
  Markdown counts like any other file: D-5's `*.md` exclusion is dropped, since a skill stage of
  1,044 added lines counted 15 and would have been skipped, missing Critical 1. Rejected: a skip at
  any appetite; a per-repository list of counted paths; a skillery-only rule (owner, round 1).
- **DEC-5** *(was DE DEC-17)*: The epic-end set, `correctness` and `design` as two runs, reads only
  what no stage's review saw: the last stage's own diff, files listed by two or more of the EPIC's
  PRs, stages skipped under DEC-4, the docs, the spec deltas, and earlier accepted findings.
  Rejected: the whole diff again.
- **DEC-6** *(was DE DEC-18, amended by the investigation)*: On a security surface the tester runs
  with the security checklist and writes its attacks as tests; in `workflow-engine` stage 2 it found
  the same bypasses as the L1+L2 run. The checker checks the PR body's security-surface line, since
  that line now decides whether security is reviewed at all. The `security` lens runs only in the
  deep review, three runs from LARGE up on a recorded risk; the five-lens deep review is retired
  (118 single-lens runs, about $47, raised no Critical). Rejected: a `security` run on every
  security surface; keeping the five-lens deep review.
- **DEC-7** *(was DE DEC-7 and DEC-8)*: One edit of `meaningfy-code-review` carries DEC-2 and DEC-3,
  the cap (every Critical, at most five Warnings per lens, no Suggestions unless refactoring is
  asked), the Critical calibration, #424's repeated-test Warning and the `AP-SPARQL-FROM-STRINGS`
  line. Floor items go to one follow-up issue per EPIC; a named per-EPIC option fixes every finding
  and lifts the cap. Rejected: several edits; no cap.
- **DEC-8** *(was DE DEC-19, amended by the investigation)*: Each delivered EPIC records its review
  runs, tokens and findings raised and accepted per lens in `evidence/review-cost.md`, read by
  `session-retrospective` from result lines and from counts written in evidence files. It adds the
  combined run's recall per region and the deep review's yield. Success on the next two EPICs:
  review runs and tokens per stage down, and no accepted Critical found later (by checker, tester,
  CI or after merge) in a region a run covered or a stage skipped. A miss in the combined run's
  region restores two runs per stage, `correctness` and `design`, by a `D-n` in the EPIC that saw
  it. Rejected: a new counting tool; leaving the fallback open (owner, round 1).
- **DEC-9** *(was DE DEC-20)*: The re-shape is a logged event: the bet changed from "trim the
  five-lens sets" to "restructure the review and trim it" (DE `inputs/qa.md`, round 3). The
  investigation's adjustments amend DEC-4, DEC-6 and DEC-8 and change no bet.

## Rabbit-holes

- A perfect small-stage threshold: 150 lines stays assumed; DEC-8 tunes it.
- A perfect definition of a security surface: the lead judges it per stage, the checker checks the
  line.
- Re-wording old result lines or archived changes that name L1 to L5: old lines stay legal.
- Re-deriving the review statistics: the investigation is the evidence, DEC-8 the check. Its
  caveats stand: 445 of 677 runs recorded no acceptance, and no epic-end run exists to test DEC-5.
- The risks of the world (a lighter set misses a defect; a red CI unseen) are `delivery-economy`'s
  RISK entries for stage 2 (its T-8), re-read in the PLAN.

## No-gos

- No new catalogue entry and no edit of the `cosmic-python` catalogue (DEC-2).
- No new reviewer or agent; the tester stays an opt-in builder brief (DEC-6).
- No change to the content of the full gates or to any CI definition.
- No change to the severity floor or its enforcement; the 263 accepted non-Critical findings are a
  follow-up, not this EPIC.
- No moving of clean-code and naming findings to Suggestions beyond DEC-7's cap.
- No work in `workflow-engine`'s engine or in the test-control part of `role-rules`.

---

## What Changes

- `meaningfy-code-review` and the `code-reviewer` agent: three lenses, the diff-driven procedure,
  the cap and calibration, the static-check skip, the repeated-test Warning, the SPARQL line, the
  accepted default sets.
- `epic-delivery` and `epic-delivery.workflow.json`'s `reviews` block: the sets per appetite, the
  small-stage skip and its count, the scoped epic-end input, the tester's security condition and
  checklist, the checker's security-line check, the follow-up issue, the fix-everything option.
- `mods/navigator`: the three lens ids with the old-id map in the error, `epic_end`, a
  `small_stage` with no reviewer.
- `stage-check`: the security-surface line among the items checked.
- `session-retrospective`: the *Review cost* section, including recall per region and counts from
  evidence files.
- **BREAKING** (for repositories that override locally): the lens ids, the default review sets and
  the report cap change; a workflow override naming L1 to L5 is reported invalid until renamed; the
  CHANGELOG gives the map.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `pr-review-modes`: three lenses, the diff-driven run, the sets, the cap and calibration.
- `epic-delivery`: the loop's scaling, the floor and its follow-up issue, the checker's
  security-line check.
- `session-retrospective`: the review-cost record.

## Impact

Skills `meaningfy-code-review`, `epic-delivery`, `stage-check`, `session-retrospective`, and the
pointers in `guardrails`; agent `code-reviewer`; the `navigator` mod; features
`review-sets.feature`, `review-report-cap.feature` and `epic-delivery.feature`; `trigger_probes.yaml`;
CHANGELOG and the user manual; `make bundles`, `make skill-inventory`, `make validate`.
