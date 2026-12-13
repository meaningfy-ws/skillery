# Review investigation: a lighter review that still catches every accepted Critical (2026-12-13)

Input for shaping `review-restructure`, read before task 2.1 (`seed.md`). The owner asked: how can
delivery reviews get lighter without losing what they catch? Answered per lens or group and per
model: what was accepted, which runs found nothing that was accepted, what each run cost, and the
lightest review set that would still have caught every accepted Critical.

Counts only. The `session-retrospective` digest (792 local sessions, 29 November to 13 December
2026, all repositories) is kept outside the repository. Repositories other than skillery are named
B, C and D, plus two smaller ones that produced no Critical. No finding text from those
repositories is quoted. The re-shape this feeds is DEC-20.

**Terms.** Lens ids follow D-14: L1 is `security`, L2 is `correctness`, and L3, L4 and L5 together
are `design`. A **raised Critical** is a finding the reviewer labelled Critical and the lead
accepted; there are 27 (23 in the digest, 4 in `workflow-engine` stage 2). A **relabelled
Critical** is a Warning or Suggestion the lead accepted as Critical or must-fix with a reason; there
are 99. **The floor** is `epic-delivery`'s rule that only Critical findings are fixed (stage loop,
step 4). The **combined run** is DEC-14's one `correctness`+`design` run per stage.

## Answer

**On this evidence, `delivery-economy`'s re-shaped set (DEC-14 to DEC-18) is the lightest set that
covers all 27 raised Criticals, and no lighter set would.** That set is the combined run per stage,
the adversarial tester with the security checklist on a security surface, the checker unchanged,
and the epic-end runs. The claim rests on one thing not yet measured: the combined run must keep the
recall the two grouped runs had. 19 of the 23 digest Criticals depend on it.

Three adjustments go with it:

1. **The small-stage count must include Markdown where Markdown is the product.** D-5 counts the
   added lines for DEC-16 outside `tests/`, `docs/` and `*.md`, and skillery's own stages then
   count almost nothing. The `generic-task-test-profiles` stage 2 that produced Critical 1 (a LARGE
   EPIC, not its last stage) added 1,044 lines and counts 15. Without a recorded security surface
   it would have been skipped, and its Critical missed.
2. **Drop the five-lens deep review.** 118 single-lens runs (about $47) produced no raised Critical;
   5 of them had a relabelled one. DEC-18's three-run deep review on a recorded risk has no data
   either way, so DEC-19 should measure it.
3. **Measure the combined run's recall.** No run here covered `correctness` and all of `design`
   together. The nearest evidence is the L2+L3 single pass, which leaves out L4 and L5 and produced
   8 of the 23 digest Criticals, layering and library-misuse defects included. DEC-19's record on
   the next two EPICs is the check.

**Model.** Keep the combined run on Opus. Of the 20 digest Criticals whose run's model is known, 16
came from Opus runs, 3 from Sonnet and 1 from a session that used both. Per measured run, though,
the rates are close (L2+L3: Opus 5 in 27, Sonnet 3 in 9), so the data does not separate the
models. Opus is kept because the combined run covers the widest region, and DEC-19 can test Sonnet.
Keep the checker on Sonnet. At $0.39 it is among the cheapest runs, and its brief (checking the
gate evidence) is the only net under a skipped stage (Critical 21). No checker catch of a Critical
was observed in this data.

The money at stake is small. All review, checker and tester runs cost about $374 of $7,965 in the
window (4.7 %). The change saves about $0.59 to $0.70 per MEDIUM or LARGE stage, and some lead
context.

## Method

- `session_digest.py --days 14` and `epic_report.py` from this repository's `session-retrospective`;
  the 691 rows of `rounds.tsv`.
- Each worker result line was joined to its subagent in `agents.jsonl` for model, duration and
  tokens. Cost is the skill's estimate: session cost shared out by weighted tokens. There are 677
  worker runs; the other 14 rows are lead-only lines.
- For the 173 lead lines with `accepted` > 0, the lead's text before the line and the run's full
  report were pulled from the transcripts. Four readers (Sonnet) classified each accepted finding:
  the run, the finding's own lens tag, the severity as raised, whether the lead relabelled it
  Critical with a reason, the category, and whether another run in the stage raised it.
  Duplicate sections were removed, leaving 385 unique accepted findings: 246 matched to the lead's
  text, 139 inferred from the count.
- The lead checked three raised-Critical rows against the sources (all held) and added
  `workflow-engine` stage 2 from `../../workflow-engine/evidence/review-stage-2.md`. That stage's
  counts sit in an evidence file, not in a transcript line, so the digest reads it as unmeasured.
- Stage size is the added lines of the stage's PR outside `tests/`, `docs/` and `*.md` (D-5's
  count for DEC-16), from the merge commit. The branch comes from the result lines, so "n/m" marks a stage
  whose branch could not be matched.

## Caveats

- **Two thirds of the runs are unmeasured.** 445 of 677 runs have no lead count. Unmeasured does
  not mean nothing was accepted: `workflow-engine` stage 2 accepted 34 findings and reads as
  unmeasured.
- **The 9 % rate is partly an artefact.** The retrospective (`../../delivery-economy/evidence/`)
  divided 41 accepted by all 462 findings over four days, so unmeasured rounds counted as zero. Over measured runs, reviewers' findings were accepted 310 of 1,225 times (25 %). The true
  rate lies between the two. The 385 classified findings are larger than 310 because they include
  the checker (57), the tester (2) and lead-only lines.
- **Accepted is not always Critical.** Leads accepted 263 findings that were neither raised nor
  relabelled Critical, so the floor is applied unevenly.
- 7.5 % of transcript records are of unknown types, so totals are lower bounds. 139 of the 385
  classifications are inferred, and no second reader checked the categories.
- **A small sample.** There are 27 raised Criticals, 17 of them in repository B.

## Per lens or group and per model

All runs, with the measured ones (those that have a lead count). "Nothing" counts measured runs that
had no finding accepted. "Crit runs" counts measured runs with at least one accepted Critical,
raised or relabelled.

| Run | Model | Runs | Est. cost | $/run | Median min | Measured | Nothing | Crit runs | Raised Critical |
|---|---|---|---|---|---|---|---|---|---|
| L1+L2 | Opus | 64 | $58 | 0.91 | 2.9 | 29 | 3 | 15 | 8 |
| L1+L2 | Sonnet | 40 | $23 | 0.56 | 1.6 | 9 | 4 | 4 | 0 |
| L3+L4+L5 | Opus | 64 | $44 | 0.68 | 2.2 | 30 | 10 | 9 | 3 |
| L3+L4+L5 | Sonnet | 32 | $13 | 0.40 | 1.1 | 10 | 4 | 2 | 0 |
| L2+L3 (single pass) | Opus | 57 | $51 | 0.89 | 2.6 | 27 | 5 | 13 | 5 |
| L2+L3 (single pass) | Sonnet | 49 | $25 | 0.51 | 1.4 | 9 | 2 | 2 | 3 |
| L1 alone | Sonnet | 34 | $13 | 0.39 | 1.5 | 12 | 8 | 1 | 0 |
| L2 alone | Sonnet | 31 | $18 | 0.58 | 1.4 | 10 | 0 | 2 | 0 |
| L3 alone | Sonnet | 33 | $10 | 0.30 | 0.7 | 10 | 6 | 0 | 0 |
| L4, L5, L4+L5 | both | 42 | $18 | 0.44 | 0.6 to 2.2 | 13 | 4 | 2 | 0 |
| UX and other | both | 26 | $14 | 0.53 | 0.6 to 1.9 | 7 | 1 | 2 | 0 |
| Checker | Sonnet | 190 | $74 | 0.39 | 0.8 | 62 | 38 | 0 | 0 |
| Tester | Sonnet | 15 | $13 | 0.84 | 3.0 | 4 | 3 | 0 | 0 |

"Raised Critical" counts Criticals, not runs. Three Criticals (12 to 14 below) come from runs with no
model recorded, and one (1) from a session that used both models. The table leaves out
`workflow-engine` stage 2's L1+L2 run and its four raised Criticals (see below). The single-lens
runs are L1 34, L2 31, L3 33, L4 10 and L5 10, 118 in all.

## What the accepted findings were

385 unique accepted findings: 23 raised Critical, 99 relabelled Critical or must-fix by the lead,
263 neither.

| Category | Accepted | Raised Critical | Relabelled | Mostly from |
|---|---|---|---|---|
| Doc disagreement | 103 | 0 | 25 | checker, L2+L3, L1+L2, L3+L4+L5 |
| Missing or weak test | 57 | 1 | 17 | L2+L3, L1+L2, L2 |
| Spec divergence | 45 | 9 | 21 | L1+L2, L2+L3 |
| Other | 41 | 1 | 11 | L3+L4+L5, L1+L2, UX |
| Spine bookkeeping (ticks, PR body, evidence) | 40 | 0 | 1 | checker, L1+L2 |
| Duplication and reuse | 30 | 0 | 4 | L4+L5, L3, L3+L4+L5 |
| Clean code and naming | 21 | 0 | 0 | L3+L4+L5, L4 |
| Security and safety | 16 | 4 | 9 | L1+L2, L2+L3 |
| Data loss or integrity | 13 | 1 | 7 | L1+L2, L3+L4+L5 |
| API contract misuse (our libraries) | 8 | 4 | 2 | L3+L4+L5, L1+L2, L2+L3 |
| Gate or CI configuration | 6 | 2 | 1 | L3+L4+L5, L2+L3 |
| Architecture and layering | 5 | 1 | 1 | L3+L4+L5 |

- By the finding's own lens tag, the 122 Criticals (raised or relabelled) are L2 for 63, L1 for 14,
  L3 for 15, L4 for 12 and L5 for 7; the other 11 are untagged or UX.
- **Lenses bleed.** Grouped runs raised findings outside their region. L1+L2 raised layering and
  library-workaround defects, L5 raised doc agreement, and L3+L4+L5 raised access defects. 15 of
  the 122 Criticals were raised by two runs of the same stage.
- **The checker's 57 accepted findings include no Critical.** They are doc disagreement (25), spine
  bookkeeping (19), test gaps (7) and gate evidence.
- **Clean code and naming (21) were accepted only as plain Warnings**, never as a Critical.

## Runs that found nothing that was accepted

- **The checker.** 38 of 62 measured runs had nothing accepted, and none of its accepted findings
  was Critical. It is still the cheapest run ($0.39) and the only four-eyes pass of a skipped
  stage.
- **Single-lens runs: L1 (8 of 12 measured), L3 (6 of 10), L5 (1 of 2).** Across the 118
  single-lens runs, no raised Critical was accepted.
- **L3+L4+L5 on Opus, 10 of 30.** That is the highest share among the Opus grouped runs, but the group
  also found 3 raised Criticals that no other run found (Criticals 5, 9 and 17).
- **The tester, 3 of 4 measured runs in the digest.** But `workflow-engine` stage 2's tester had 26
  of 31 findings accepted, rolled into fixes C-1 to C-9. No other run in the window had more than 11
  accepted. Its attack tests found the same guard bypasses as the L1+L2 run's four Criticals on
  their own (ADV-1 to ADV-7 and ADV-10 against R1-1 to R1-4).
- **Sonnet grouped runs.** L1+L2 on Sonnet had nothing accepted in 4 of 9 measured runs and raised
  no accepted Critical. The samples are small: 9 measured runs against Opus's 29.

## Every accepted Critical, and what in the proposed set catches it

The 23 Criticals in the digest, as raised by the reviewer. "Size" is DEC-16's count of added lines.

| # | Repo | Size | Found by (model) | Lens tag | Category | Also raised by | Caught in the proposed set by |
|---|---|---|---|---|---|---|---|
| 1 | skillery | 15 (1,044 with Markdown) | L1+L2 (both) | L1 | security-safety | - | tester (security surface) |
| 2 | D | 517 | L2+L3 (Sonnet) | L2 | security-safety | - | combined run |
| 3 | B | 557 | L1+L2 (Opus) | L2 | spec-divergence | - | combined run |
| 4 | B | n/m | L1+L2 (Opus) | L2 | spec-divergence | - | combined run |
| 5 | B | n/m | L3+L4+L5 (Opus) | L3 | architecture-layering | - | combined run |
| 6 | B | n/m | L1+L2 (Opus) | L1 | other (performance) | L3+L4+L5 | combined run; tester |
| 7 | B | 717 | L2+L3 (Opus) | L3 | api-contract-misuse | - | combined run |
| 8 | B | n/m | L1+L2 (Opus) | L1 | security-safety | L3+L4+L5 | combined run; tester |
| 9 | B | 2,518 | L3+L4+L5 (Opus) | L3 | spec-divergence | - | combined run |
| 10 | B | n/m | L1+L2 (Opus) | none | data-loss-or-integrity | - | combined run |
| 11 | B | n/m | L1+L2 (Opus) | L2 | missing-or-weak-test | - | combined run |
| 12 | B | n/m | L1+L2 (?) | L2 | spec-divergence | - | combined run |
| 13 | B | n/m | L1+L2 (?) | L2 | api-contract-misuse | L3+L4+L5 | combined run |
| 14 | B | n/m | L3+L4+L5 (?) | L3 | api-contract-misuse | L1+L2 | combined run |
| 15 | B | 1,691 | L1+L2 (Opus) | L2 | spec-divergence | - | combined run |
| 16 | B | 2,435 | L1+L2 (Opus) | L2 | spec-divergence | - | combined run |
| 17 | B | 395 | L3+L4+L5 (Opus) | L4 | api-contract-misuse | - | combined run |
| 18 | B | 5,862 | L2+L3 (Sonnet) | L2 | spec-divergence | - | combined run |
| 19 | B | 5,862 | L2+L3 (Sonnet) | L2 | spec-divergence | - | combined run |
| 20 | C | 2,239 | L2+L3 (Opus) | L2 | spec-divergence | - | combined run |
| 21 | C | 38 | L2+L3 (Opus) | L2 | gate-or-ci-config | - | checker (gate evidence); the stage would be skipped |
| 22 | C | 2,583 | L2+L3 (Opus) | L2 | security-safety | - | combined run |
| 23 | C | 575 | L2+L3 (Opus) | L2 | gate-or-ci-config | - | combined run |

Plus 4 Criticals in skillery's `workflow-engine` stage 2 (R1-1 to R1-4: guard bypasses through
refspecs, `cd`, `~` and `xargs`), raised by L1+L2 on Opus. The tester found the same classes on
its own, so on a security surface they are caught by the tester and the combined run.

"Combined run" is the one `correctness`+`design` run per stage. The 99 relabelled Criticals follow
the same pattern. The 11 tagged L1 are mostly spec, doc and test defects, which the `correctness`
region owns. The exception is 3 security findings raised only by a security-lens run: an agent
escaping its tool ceiling, a wrapped wait loop escaping a hook, and a forgeable write path. Each
sits on a trust boundary the lead would record as a security surface, so the tester covers them,
provided the surface is recorded.

## Why nothing lighter works

| Leave out | What would have been missed |
|---|---|
| The `design` region per stage (correctness only, design at the epic end) | Criticals 5, 9 and 17, found mid-EPIC by L3+L4+L5 alone, in stages too large to skip. DEC-17's epic-end input reads a reviewed stage again only through files touched by two PRs, so it may not see them |
| The `correctness` region per stage | 14 of 23 Criticals tagged L2 |
| The tester on a security surface | Critical 1 and the three security-lens-only must-fix findings; in `workflow-engine` stage 2 the tester was the stronger finder |
| The checker | The only check left, by its brief, for Critical 21 on a stage the small-stage rule would skip |
| The small-stage skip as worded (`*.md` excluded) | Critical 1, unless its security surface was recorded; in skillery every stage counts near zero |

## What it costs

| Per MEDIUM or LARGE stage | Now | Proposed |
|---|---|---|
| Review runs | two grouped Opus runs, about $1.59 ($0.91 + $0.68) | one combined Opus run, about $0.89 to $1.00 (the L2+L3 Opus run as proxy; L4 and L5 may add to it) |
| Checker | $0.39 | $0.39 |
| Tester | on its condition, $0.84 | on its condition, plus every security surface |
| Deep review on a recorded risk (LARGE and up) | five single runs, about $1.95 (5 × the $0.39 mean of a single-lens run) | three runs (DEC-18), unmeasured |

In the window the two kinds of grouped run (L1+L2 and L3+L4+L5, both models) cost about $138, and
the single-lens runs about $47. Halving the first saves about $69; dropping most of the second adds
up to $47. The proposal would have saved about $70 to $115 of the $374 spent on review, out of
$7,965 overall. It would not have changed the L2+L3 single passes (about $76), which are already
one run. The larger
saving is outside the dollar figure: 3,727 findings at a median report of about 3,800 characters
landed in leads' contexts, and between three quarters and nine tenths of them were not acted on.

## For shaping (no skill changed here)

1. **D-5 (DEC-16's count):** count Markdown under `skills/` and `agents/` (or let a project name
   what it counts as code), or skillery's own stages never reach 150 lines. Critical 1 is the case.
2. **DEC-18 stands:** the evidence supports the tester on every security surface, and
   `workflow-engine` stage 2 is a ready scenario for its feature. One addition: the security-surface
   line in the PR body now decides whether security is reviewed at all, so the checker should
   check it.
3. **DEC-15 and D-6:** clean code and naming were never Critical. They can go to the end of the
   combined run's report, as Suggestions under D-6's report cap, at no cost to Critical recall.
4. **DEC-19:** the record must catch counts written to evidence files as well as transcript lines,
   or `workflow-engine`-style stages read as unmeasured. Add the combined run's recall per region
   to its success read, and the deep review's yield.
5. **The floor:** 263 accepted findings were neither Critical nor relabelled with a reason. Either
   the floor is enforced or the "fix every finding" option is recorded as a `D-n`. Otherwise the
   accepted rate does not measure what the review catches.

## Not done

- No Critical was checked against code; three were checked against the transcripts.
- Stage sizes are missing for 10 of the 23 (branch not matched). Appetites outside skillery were
  not read, so whether DEC-16 would apply there is not known.
- No epic-end runs exist in the window, so DEC-17 is untested by this data.
- Defects found after merge (escapes) were not counted. Only what the reviews found and the leads
  accepted is here.
