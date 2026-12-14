> Derives from: EPIC `review-restructure` ([`proposal.md`](proposal.md)), DEC-1 to DEC-9. Breakdown in [`tasks.md`](tasks.md), tables in [`plan-tables.md`](plan-tables.md).

# Design: a lighter review, restructured

## Context

The work is `delivery-economy`'s stage 2, whose design (D-5, D-6, D-7, D-14, D-15 of
[its design](../archive/2026-12-13-delivery-economy/design.md)) this PLAN carries over, with the
three adjustments of [the investigation](inputs/review-investigation.md). State on 2026-12-13:

- `workflow-engine` is in delivery (its stages 1 and 2 merged; task 4.1 migrates
  `epic-delivery.workflow.json`). This EPIC starts after it is archived, so it edits the migrated
  file and the navigator with no owner but itself.
- Today's `reviews` block: two grouped runs (`L1`+`L2`, `L3`+`L4`+`L5`) from MEDIUM up, five on a
  risk, a `small_stage` of 600 lines that keeps both runs. The navigator's `LENSES` is `L1` to `L5`
  (`lib/workflow.ts:231`); its small-stage allowance counts every added line of the branch
  (`io.ts:249`), is shown and never enforced (`lib/dispatch.ts:77`).
- `epic_report.py` reads result lines into rounds keyed by session, stage, role and lens, with no
  tokens, Criticals, risk or evidence files.
- Siblings `flow-delivery` and `evidence-scope` edit `epic-delivery`; whoever lands second rebases.

## Goals / Non-Goals

**Goals:** three lenses and fewer, lighter runs for the same accepted Criticals; a small stage
counted so that skill Markdown counts; security caught where it was caught; a cost record that
measures the combined run's recall. Proof: the scenarios of
[T-3](plan-tables.md#t-3-proof-of-the-scenarios).

**Non-Goals:** the EPIC's [no-gos](proposal.md#no-gos); the floor's enforcement; other
repositories' overrides.

## Decisions

### D-1: Two stages, the record first

Stage 1 builds the review-cost record (DEC-8); stage 2 restructures the review (DEC-2 to DEC-7).
The record goes first so that stage 2, the large one, is the first stage it measures with recall.
Stage 2 is one PR: the lens ids change in the skill, the agent, the navigator and the workflow
file at once, since an old navigator reports the new file invalid (T-6). This EPIC is itself
reviewed under the sets in force when each stage runs, the old ones (RISK-10). Rejected: the
restructure first (its own stage would go unmeasured); three stages (the stage-check item is part
of the sets and ships with them).

### D-2: The small-stage count is data, read by the lead and the navigator alike (DEC-4)

`small_stage` gains `exclude`, optional, a list of top-level folders, each matching `^[^/]+/$`;
`["tests/","docs/"]` in the default file; absent or empty, every line counts. The lead counts
`git diff --numstat <mb>...HEAD`, `<mb>` the merge base with the PR's base branch, summing the added
column over paths that start with no `exclude` entry (a binary file's `-` counts 0), and writes
the count and the command in the PR body. The plan signal gains `smallAdded`, computed by the same
`--numstat` command, uncapped, on the navigator's merge base (the first of `origin/develop`,
`origin/main`, `develop`, `main`), and stored in the state beside `planAdded`;
`smallStageAllowance` reads it and ignores `planTruncated`. Plan drift still reads the capped
`-U0` diff. The skill text points to the field and names no folder. The two counts can still
differ when the PR's base is not the navigator's first ref; then the lead's count in the PR body
rules, since the navigator only shows the allowance (T-6). A repository that overrides the workflow
file may change `exclude`, as it may already change `max_added_lines`. Rejected: the folders
written in `stage-loop.md` and in code (two sources); the navigator counting everything.

### D-3: The review sets (DEC-2, DEC-4 to DEC-6)

The values of `reviews` are in [T-4](plan-tables.md#t-4-the-review-sets). Carried from
`delivery-economy` D-5, unchanged except for `exclude` and the deep review's three runs:

- **Small stage**: no run when it is not the last build stage, has no recorded risk and no security
  surface, and its count (D-2) is at most `max_added_lines` (`<=`). The PR body says the count and
  "review: skipped (small stage)". The checker still runs.
- **Epic end** is the last build stage's Challenge, in place of its run. Its input (DEC-5): the last
  stage's own diff; files listed by at least two of the EPIC's PRs, the open one included
  (`for n in <prs>; do gh pr diff $n --name-only; done | sort | uniq -d`, the PRs from the hand-over
  note); the full diff of each skipped stage; changed docs; spec deltas; earlier accepted findings.
  A one-stage EPIC has only this set, over its whole diff. With a recorded risk from LARGE up the
  deep review takes its place.
- **Security** (DEC-6): the tester's condition in Prepare gains "the stage touches a security
  surface"; its brief carries the `security` checklist and asks for attacks as tests. Every PR body
  records "security surface: yes/no" with the reason.
- **Model roles stay keyed on roles**: a run with `design` or a group uses `reviewer-merged`;
  `correctness` or `security` alone uses `reviewer-single` (`team-and-briefs.md:17`).
  `skills/guardrails/assets/role-inventory.json` and `matrix` do not change.
- **The navigator** learns the data: `LENSES` becomes the three ids; `reviewError` accepts
  `epic_end` (lens groups) and a `small_stage` with `reviewers: 0`, empty `lenses` and `exclude`
  as above; `ceiling` takes the largest of `reviewers`, `epic_end`'s length and, with a risk,
  `risk_reviewers`: 1 at TINY and SMALL, 2 at every stage from MEDIUM up (the navigator does not
  know the last stage, RISK-11), 3 on a risk from LARGE. An old id is reported with the map of
  D-4. `register.tsx` calls `readPlanSignal` today; task 2.1 re-reads the caller after
  `workflow-engine`.

### D-4: The id map and old references (DEC-2)

| Old | New |
|---|---|
| L1 | `security` |
| L2 | `correctness` |
| L3, L4, L5, and every group of them | `design` |
| L1+L2 | `correctness`, plus `security` only on a named surface or risk |
| L2+L3 | `correctness`+`design` |

The map is in the CHANGELOG entry, the navigator's error message and the reviewer's answer to an
old id (`agents/code-reviewer.md`, its feature, the `pr-review-modes` delta), nowhere else; the
report holds it as data (D-5). Live text that names a lens is renamed in task 2.7 (the files of
[T-1](plan-tables.md#t-1-files-per-stage)). A remaining `L[1-5]` match is accepted only when it is
a level, not a lens (`architecture`, `test-strategy`), each listed in the PR body.

### D-5: The review-cost record (DEC-8)

`epic_report.py` gains, test-first, with no new script and no new digest field; `session_digest.py`
changes only its result-line expression:

- **Rounds carry more.** A worker round keeps its agent id, so its weighted units and estimated
  cost come from `agents.jsonl`, shared equally between the lens rows of a grouped run; the lead's
  line may add `critical=<n>` (absent: read as `accepted`). A round is flagged `risk` when the last
  mark of its session before it holds ` risk=recorded`, read from the mark event's stored line text.
- **Late Criticals.** `RESULT_RE` gains the role `late`, so the lead's `role=late
  source=<checker|tester|ci|after-merge> lens=<id>` line reaches the digest; it is a round of its
  own, never filled by a worker, keyed on its source too, so a checker and a CI Critical with equal
  counts stay two rounds. A Critical is late when it is accepted from anything but a reviewer run
  of its stage. The lead names its lens by D-4's map from the region the finding belongs to.
- **Old ids.** A round with an old lens id is reported under D-4's ids, a group split into its ids
  (`L1+L2` gives `security` and `correctness`, `L3+L4+L5` gives `design`) with its cost shared as
  above, so this EPIC's own record (RISK-10) reads in the new ids.
- **Evidence files.** `epic_report.py DIGEST [--evidence FILE ...]` reads, with the same
  expression, the `result:` lines outside code fences of the named Markdown files
  (`evidence/review-cost.md`, `evidence/acceptance.md`). The epic is the folder that holds
  `evidence/`, an archive's `YYYY-MM-DD-` prefix stripped. Such a line counts only when no
  transcript round has the same epic, stage, role, lens and, for `late`, source.
- **Output.** `review-cost.tsv`: per epic, stage, role, lens and risk flag, the runs, units, cost,
  findings, accepted and critical. Per epic and lens, recall = Criticals of the covering review
  runs / (those + late Criticals of that lens), `-` when the denominator is 0. A `REVIEW COST`
  block in `signals.txt` prints the per-epic totals, one `RECALL MISS: <epic> stage=<s> lens=<id>
  source=<src>` line per late Critical in `correctness` or `design` in a stage that had a run
  naming that lens, and one `SKIP MISS` line, same fields, per late Critical in a stage that had no
  run.
- The lead runs it before each archive and copies the epic's rows into `evidence/review-cost.md`:
  counts, never text. An `after-merge` find counts only until the archive.

The result-line block in `team-and-briefs.md` (its one definition) gains the two forms in stage 1,
before the lens rename of stage 2.

### D-6: What a recall miss does (DEC-8)

A `RECALL MISS` line makes the lead record a `D-n` under `## Delivery decisions`: the EPIC's
remaining stages get two runs, `correctness` and `design`. A `SKIP MISS` line makes the `D-n`
"no small-stage skip for the remaining stages". The lead reads the lines at each stage's note,
from the last run of the report, and before the archive (task 3.1). The shared default does not
change here: a later EPIC reads the records in `evidence/review-cost.md`. Rejected: the EPIC
editing the shared workflow file (a default changes for every repository, not by one EPIC's lead);
an issue opened per miss (beyond DEC-8).

### D-7: One edit of `meaningfy-code-review` (DEC-3, DEC-7)

As `delivery-economy` D-6: three rows (`correctness` is L2's; `design` unites L3 to L5 with their
catalogue ids, ADR Confirmation and the refactoring investigation; `security` is L1's plus
`AP-SPARQL-FROM-STRINGS`, never skipped on a Semgrep pass); the four-step diff-driven procedure
(scope in with the brief's skip list, gather with blast radius, look for defects, emit); the cap,
one calibration example per lens, the repeated-test Warning under `correctness`. Modes: standalone
default `correctness` and `design`, plus `security` on a named surface or risk; the deep review is
three single runs; the five single lenses are gone and a request for them is answered with D-4's
map. `agents/code-reviewer.md` gets the ids, groups, refusal text and "three runs", no method. The
skill's body ends smaller than it starts.

### D-8: The checker's security item (DEC-6)

`stage-check`'s *Read* section adds the PR body to what the checker reads, and two items. The
security-surface line, tested against the diff and the definition in the `epic-delivery` delta,
and on "yes" a tester result line. Each Critical accepted before the check from the tester or CI
has its `role=late` line. Both are unmet items when they fail, decided like any other. A Critical
accepted after the check (CI on the fix pass, after the merge, the checker's own) gets its line
from the lead at once; task 3.1 reads them at the archive (RISK-7).

### D-9: The floor's list and the option (DEC-7)

As `delivery-economy` D-7: one follow-up issue per EPIC, linked under `## Delivery decisions`; later
stages add to it. The developer's option **fix every finding** is a `D-n`; it lifts the cap in the
briefs, not the one fix pass or the checker, and obliges `critical=` on the lead's lines.

## Algorithm / approach

A stage after this EPIC, changes in bold: Prepare (**security-surface line; tester condition; the
count of D-2**) → Build → full gates → PR → Challenge (**`correctness`+`design`, none for a small
stage, the scoped epic-end set, or the three-run deep review; the tester on a security surface**)
→ Decide (**floor to the issue, or fix every finding; `role=late` lines**) → fix pass → Check
(**security line, late lines**) → note → Merge. Before the archive: **`epic_report.py --evidence`
into `evidence/review-cost.md`**.

**Idempotency.** The report rewrites its outputs on each run and reads its inputs only; an evidence
line twinned by a transcript round is dropped, so re-running with the same files counts nothing
twice. The follow-up issue is found by its link before one is opened; a miss already answered by
a `D-n` adds none.

**Example, the count.** Stage 2 of `generic-task-test-profiles` added 1,044 lines under `skills/`
and 0 under `tests/` and `docs/`: today 15 counted, now 1,044, so no skip. A stage adding 90 lines
in `lib/` and 400 in `tests/` counts 90: skipped, the checker runs, the epic end reads it.

**Example, recall.** Stage 3 of an EPIC: one `correctness`+`design` run, lead lines
`lens=correctness accepted=2` and `lens=design accepted=1`; the checker then finds a layering
Critical, line `role=late source=checker lens=design accepted=1`. Recall: correctness 2/2,
design 1/2; `RECALL MISS: <epic> stage=3 lens=design source=checker`; the lead records the `D-n` of
D-6. **Example, runs:** [T-8](plan-tables.md#t-8-reviewer-runs-worked-example).

### Anti-patterns

In [T-5](plan-tables.md#t-5-anti-patterns).

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | The navigator's `LENSES` equals the ids of `meaningfy-code-review`'s Lenses table | both `correctness, design, security`; the skill adds `ux` as a fourth row and `LENSES` does not | create: a new lens row; update: a renamed id in either file; replace, delete, bulk or import, internal: none | `workflow.test.ts`, one example per file read |

Nothing else is kept twice: the sets and the counted folders live in the workflow file (D-2), the
result-line forms in `team-and-briefs.md`.

## Error matrix

In [T-6](plan-tables.md#t-6-error-matrix).

## Risks / Trade-offs

RISK-1 to RISK-11, with likelihood, impact and handling, in [T-7](plan-tables.md#t-7-risks).

## Open Questions

None open. The developer signed off the scenarios of T-3 at the gate on 2026-12-13, which also
closes the sign-off left open by `delivery-economy`.

Scope added after the gate (2026-12-13): task 2.10, retiring the scenario sign-off step (folded in
from `retire-scenario-sign-off`). The gate's 9.2/10 did not cover it; re-check it at the start of
stage 2.

## Delivery decisions

Taken by the lead, under P-0010, unless the entry names the owner. They override the text above
where they differ; each names its undo.

- **DD-1 Merge on local gates (stage 1).** Rule P-0009: `merge-on: local-gates`,
  `ci-lanes: partial`; merged with `merge-ready.sh local-gates` and `--admin`, which overrides
  "merge only on green CI" (#415). Undo: merge with `merge-ready.sh ci`.
- **DD-2 A split old group's counts sit on its first id (stage 1, 1.2).** D-5 shares the cost but
  not the counts; copying them would double them. Findings, accepted and critical go on the first
  old id in the line's order (`L1+L2` → `security`); units and cost are shared. Undo: `cost_rows`.
- **DD-3 One miss line per late round (stage 1, 1.2).** `accepted=2` prints one `RECALL MISS` or
  `SKIP MISS`; recall counts both. Undo: one line per Critical in `review_lines`.
- **DD-4 Stage 1 findings under the floor.** No Critical; all rejected (`epic_report.py`):
  - L2 W1 `:149` a late line repeated in a second session counts twice (one session per EPIC).
  - L2 W2 no test for ignoring an agent's late line. L1/L2 W4 no test for "no prompt text".
  - L1/L2 W3 `:211` an evidence file outside `evidence/` is filed under its grandparent.
  - L2 S5 a capped twin still adds a warning. L2 S9 an evidence-only row is never `risk`.
  - L1 S6 an unreadable evidence file gives a traceback, not exit 2. L1 S7 an unknown lens warns not.
  - L5 W `:213` `evidence_rounds` repeats `session_digest.py`'s parse; L5 S `agent_usage` recomputes
    the cost; repeated test steps; the archive step lacks a *Review cost* pointer (task 2.4).
  - L4 W `:142` `add_round` does four jobs, `:227` `expand` is dense; L4 S free-string literals,
    a fake event, terse names, 11 parameters. L2 S8 led to DD-2's corrected wording.
- **DD-5 Task 2.10 scope (stage 2 start).** Its three `epic-delivery` files, plus the delta's
  *People validate once per EPIC* and the skill's two other sign-off mentions. The seed's other
  places (`bdd-gherkin`, `test-strategy`, `epic-planning`, `project-setup`, `epic-shape`) are other
  owners' text: a follow-up, R-0033 holding until then. No cap or DEC breaks, so no re-gate.
  Undo: widen 2.10 to the seed's list.
- **DD-6 The floor delta takes flow-delivery's defaults (2.4).** A second `blocked` fixer, an unmet
  item, a late finding and a disputed re-label stop or are fixed once as a `D-n`, as
  `stage-loop.md` steps 4 and 5 say, not asked (`inputs/from-flow-delivery.md`). Undo: the questions.
- **DD-7 Over the design budget.** This change joins `.design-budget-exempt`, as `workflow-engine`
  did. Undo: remove the line and cut the delivery decisions.
- **DD-8 The `apply` criteria (2.3).** T-4 names no wording: `succeeds` adds the security-surface
  line and, on a skipped review, the small-stage count; `fails` adds a missing security-surface
  line. Undo: the old two sentences.
- **DD-9 Stage 2 security surface: yes, no tester (L1 W6).** `io.ts` adds a `git diff --numstat`
  subprocess: fixed argv, no shell, base from `git merge-base`, `exclude` checked by `^[^/]+/$`.
  Under RISK-10 the old tester condition governs and does not hold; the L1 run read the call and
  found it safe. Undo: run the tester on `readPlanSignal`.
- **DD-10 Report-cap scenario 3 is unprovable as phrased.** A passed import-linter leaves no
  layering violation to omit; both runs reported a planted one as a contradicted pass. The rule
  (`meaningfy-code-review` *skip list*) stands; the feature's wording goes to the follow-up. Undo:
  rephrase the scenario and run it again.
- **DD-11 Stage 2 findings under the floor.** Criticals: L2 C1 (red spine log, fixed `bda55478`),
  L2 W3 raised to Critical (D-4 group rows, fixed `f6a6fc24`). The rest, for the follow-up issue
  (filed only on the owner's yes):
  - L2 W1 `io.ts:251` a failed numstat or no base gives `smallAdded` 0, not null; untested.
  - L2 W2 no adapter test of `readPlanSignal`'s numstat argv and `exclude`.
  - L2/L3 W4 `agents/code-reviewer.md:63` *Not checked* still asks for the untraversed region.
  - L2 W5 `checker.feature:34` no row for a missing security line. L2 S1 delta `:152` wording.
  - L2 S2 agent `:7` "by default the group" holds inside an EPIC only. L1 S3 numstat quotes odd paths.
  - L3 W `meaningfy-code-review` `:60` points to the agent for the map (skill depends on agent).
  - L4 W delta requirement "The default review is two grouped runs" keeps its old title.
  - L4 W `dispatch.test.ts:105` old-set fixture and comment. L4 W `team-and-briefs.md:17` single
    vs merged wording contradicts itself for `design` alone.
  - L5 W `workflows.md:162` restates `small_stage` values. L5 W `review-sets.feature:98` keeps a
    map table outside D-4's homes. L5 W `planAdded`/`planTruncated` now unread.
  - L4 S `challenge` "under the limit" reads as `<`; `SKILL.md:127` "leaves out"; `workflow.ts`
    lens-group checks repeated; `smallAddedOf` name. L5 S `reviewOf` placement.
  - Manual runs: `stage-check` *unmet item → question* vs DD-6; report-cap severity calibration
    unstable on planted test and doc findings; `findings=` count with left-out Warnings unstated.
- **DD-12 The tester runs after all (overrides DD-9's "no tester").** The checker held item 4
  unmet: "yes" needs a tester line. Settled once (DD-6): the tester ran on `readPlanSignal`, 22
  tests, 12 failing first. F2, `smallAdded` 0 on a failed numstat (also L2 W1), is a late
  Critical, fixed in `46f3b94c`. Under the floor, their tests `todo`: F1 merge-base output not
  checked as a sha; F3 dot segments; F4 quoted paths; F5 an empty `exclude` entry; F6, F7
  `TOP_FOLDER` accepts leading dashes, dot folders and control characters. Undo: revert `46f3b94c`.
- **DD-13 The recall miss of stage 2 changes no stage (D-6).** The report flags
  `RECALL MISS stage=2 lens=correctness source=tester`: F2 came late. The correctness run did name
  it, as L2 W1, but below Critical. D-6 would give the remaining stages two runs, and none remain;
  the record is `evidence/review-cost.md`, for the next EPIC to read. The report also drops the
  lead's stage 2 counts for L1 to L4 when they reach only the PR body; the file corrects them by hand.
  This goes into the 3.3 follow-up. Undo: delete this line.
- **Follow-up (3.3, D-9):** filed on the owner's yes as
  [#512](https://github.com/meaningfy-ws/skillery/issues/512): DD-5, DD-10, DD-11, DD-12, DD-13.
