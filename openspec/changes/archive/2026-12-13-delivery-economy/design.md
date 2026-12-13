> Derives from: EPIC `delivery-economy` ([`proposal.md`](proposal.md)), DEC-1 to DEC-20 (DEC-6 superseded by the 2026-12-13 re-shape). Breakdown in [`tasks.md`](tasks.md), tables in [`plan-tables.md`](plan-tables.md).

# Design: faster, cheaper delivery

## Context

Three stages: merge policy, review set, test control. State of the siblings on 2026-12-13:

- `workflow-engine`: stage 1 merged (#453); its task 4.1 migrates `epic-delivery.workflow.json`
  and makes `full-gates` guard ship and merge at the git tree of the PR head. Stage 2 here waits
  for that task.
- `agent-runtime`: PLAN signed off (#454), its stage 2 merged (#458). Gives the role inventory and
  the enforcement for subagents. Stage 3 here waits for its stages 2 to 4.
- `evidence-scope`: in delivery. Its [D-3](../../evidence-scope/design.md#d-3) makes a pasted gate
  result name its commit. Whoever lands second rebases.

## Goals / Non-Goals

**Goals:** each repository says how a merge is earned; three lenses in place of five, fewer and
lighter reviewer runs and shorter reports for the same accepted defects; parallel sessions stop
fighting over tests. Proof: the eight scenarios of
DEC-13, mapped in [T-3](plan-tables.md#t-3-proof-of-the-eight-scenarios-dec-13).

**Non-Goals:** the EPIC's [no-gos](proposal.md#no-gos). Also not here: `guardrails` text (D-10) and
the retirement of other repositories' overrides, such as rdf-persistence's P-0005.

## Decisions

### D-1: The merge setting is one line of text (DEC-9)

`- **Merge policy:** merge-on: local-gates; ci-lanes: partial` in `AGENTS.md` or a rule. The lead
finds it by searching both places for `merge-on:` and `ci-lanes:`, once, in Prepare, and writes the
values in the PR body. No parser and no template line: silence means the defaults. Unknown value or
disagreement → default, reported. The grant of `SKILL.md` *Authority* that names full gates as the
merge condition becomes "`merge-on: local-gates` for this EPIC": one path, two ways to choose it.

### D-2: One read-only script confirms, the visible command merges

`skills/epic-delivery/scripts/merge-ready.sh` prints the head commit that may be merged, or refuses with
the reason (shipped in stage 1, tested by `tests/test_merge_ready.py`). The two commands are in
[T-4](plan-tables.md#t-4-the-two-merge-commands).

- The script never merges, so the engine's gate and a person see `gh pr merge`.
- `ci`: wait for the runs of the head commit and for the checks, then confirm both. The waits prove
  nothing (`gh run watch --exit-status` fails on a *skipped* run), so only the confirmations decide.
- `local-gates`: refuse if any file but the hand-over note differs between `<gate-sha>` and the head, if
  a required review is missing, or if a check is red. An Actions job that failed with no steps never
  started (billing, #451) and does not count; a cancelled one does (D-16). The note costs no second gate run.
- `--match-head-commit` closes the race with a late push. `--admin`, only under `local-gates`, passes a
  protection that demands the CI that cannot run; it would also pass a missing review, hence that check.
- No run registered: the script looks again once after 60 seconds, then refuses. The lead starts the
  command at most three times, then asks.

### D-3: `ci-lanes: all` drops T3 only; the engine's merge gate must follow

The full gates before the PR stay; T3 goes; CI on the head commit is the full run. The checker then
takes that run as its gate evidence. With `local-gates`, T3 always runs.

Once `workflow-engine` has landed, its strict merge gate asks for a local pass at the head's tree.
Two consequences:

- A repository with `ci-lanes: all` overrides the gate in `docs/navigator/`: `full-gates` guards
  `ship` only, and an inline `check` gate `head-runs` guards `merge`, its `run` being
  `merge-ready.sh ci`. The example goes into the navigator guide in the first stage that merges after
  the engine (task 1.1 or 2.6).
- **In every strict repository** the hand-over commit changes the tree after T3, so the engine would
  refuse the merge. That belongs to `workflow-engine`, not here: see O-1.

### D-4: An unattended question stops the stage (DEC-10)

The rule goes to `SKILL.md` *Authority*. The mark in a PLAN or a grant is literal:
`reversible: <how to undo>`. Without it, or when anything leaves the company: stop before the merge,
write the question with options and a recommendation under *Open* in `handover.md`, commit, push if
the grant covers it, end the session.

### D-5: The review sets (DEC-14, DEC-16 to DEC-18)

The values of `reviews` in `epic-delivery.workflow.json` are in
[T-5](plan-tables.md#t-5-the-review-sets): one `["correctness","design"]` run per stage; from
MEDIUM up `epic_end` holds `[["correctness"],["design"]]`; from LARGE up `small_stage` is
`{max_added_lines: 150, reviewers: 0, lenses: []}` and `risk_reviewers` is 3.

- **The small stage** (DEC-16) gets no review run when it is not the last build stage, has no
  recorded risk and no security surface, and adds at most `max_added_lines` lines (the navigator's
  `<=`), counted by `git diff --numstat origin/<base>...HEAD` outside `tests/`, `docs/` and `*.md`.
  The PR body says the count and "review: skipped (small stage)". The checker still runs.
- **The epic end is the last build stage's Challenge**, in place of its per-stage run. Its input
  (DEC-17): the last stage's own diff; every file listed by at least two of the EPIC's PRs, the open
  last-stage PR included (`for n in <prs>; do gh pr diff $n --name-only; done | sort | uniq -d`,
  the PRs from the hand-over note); the full diff of each stage skipped under DEC-16; the changed
  docs; the spec deltas; the accepted findings of earlier stages. The brief names the commands and
  the list. A one-stage EPIC has only this set, over its whole diff. With a recorded risk (LARGE
  and up) the deep review takes its place.
- **Security** (DEC-18): the tester's condition in Prepare gains "the stage touches a security
  surface", as the [`epic-delivery` delta](specs/epic-delivery/spec.md) defines it. The brief then
  carries the `security` checklist and asks for attacks as tests. Every PR body records "security
  surface: yes/no" with the reason. `tester` keeps its text; only its condition changes.
- **Model roles stay keyed on roles.** A run with `design` or a group uses `reviewer-merged`;
  `correctness` or `security` alone uses `reviewer-single`. Task 2.4 rewords
  `team-and-briefs.md:17`; `model-matrix.json` and `matrix` do not change.
- **The navigator learns the data.** `LENSES` becomes the three ids, read by `lensGroups`;
  `reviewError` accepts `epic_end` (lens groups) and a `small_stage` with `reviewers: 0` and empty
  `lenses`; `overspawn` and `ceiling` take the largest of `reviewers`, `epic_end`'s length and,
  with a risk, `risk_reviewers` (an upper bound: the navigator does not know the last stage). An
  old id is reported with the D-14 map. Made after the engine's migration, logged to that EPIC.

### D-6: One edit of `meaningfy-code-review`

Carries DEC-7, DEC-8, DEC-14 and DEC-15.

One edit, so the skill is never half old and half new:

- **Lenses.** Three rows. `correctness` is L2's row; `design` unites L3, L4 and L5's rows, with
  their catalogue ids, ADR Confirmation and the refactoring investigation; `security` is L1's row
  plus `AP-SPARQL-FROM-STRINGS`, never skipped on a Semgrep pass (Semgrep sees only f-strings, not
  `+=` or `join`). At TINY and SMALL the one `design` pass now also covers L4 and L5. Two MECE
  boundaries: correctness against specs; design and security against principles, security owning
  trust boundaries and secrets.
- **Procedure** (DEC-15), four steps: scope in (the run's region; the brief's skip list of what
  static checks enforce); gather, blast radius included; look for defects in the diff, reading a
  catalogue entry when a defect needs its id or rule; emit. "Traverse exhaustively" goes.
- **Output.** Cap, Critical calibration (one example per lens), the repeated-test Warning under
  `correctness` (checklist rules 18, 19, 22), the skip list in the **brief**.
- **Modes.** Standalone default: `correctness` and `design`, plus `security` on a named security
  surface or risk; the deep review is three single runs; one run naming all three is refused.
- `agents/code-reviewer.md` gets the ids, the groups, the refusal text and "three runs", no
  method; a brief naming L1 to L5 is answered with the D-14 map. Texts: the
  [`pr-review-modes` delta](../../review-restructure/specs/pr-review-modes/spec.md). P-0003's budget is checked by `make lint`.

### D-14: The id map and old references (DEC-14)

| Old | New |
|---|---|
| L1 | `security` |
| L2 | `correctness` |
| L3, L4, L5, and every group of them | `design` |
| L2+L3 | `correctness`+`design` |

The map is in the CHANGELOG entry and in the navigator's error message, nowhere else. Live text
that names a lens is renamed in task 2.6 (the files of [T-1](plan-tables.md#t-1-files-per-stage)).
Task 2.6 accepts a remaining `L[1-5]` match only when it is a level, not a lens (as in
`architecture` and `test-strategy`), each listed in the PR body. `session-retrospective` matches
new result lines by "review" or "lens" in its role pattern; `L[1-5]` stays for old lines.

### D-15: The review-cost record (DEC-19)

`session-retrospective` already writes `agents.jsonl` with each subagent's tokens and an estimated
share of the session's cost. Task 2.7 adds a *Review cost* section to its report: per stage, the
reviewer runs, tokens, estimated cost, and findings raised and accepted per lens, from the result
lines (`role=reviewer lens=…`; a grouped run may write one line per lens, same fields) and
`agents.jsonl`. The lead runs it before each archive into `evidence/review-cost.md`; the first is
this EPIC's stage 2 (task 2.10). No new script, no new line format.

### D-7: The floor's list moves to one follow-up issue (DEC-7)

One issue per EPIC, linked under `## Delivery decisions`; later stages add lines to it. The issue is
opened under the approval that opens the PR. The developer's option **fix every finding** is a
`D-n`; it lifts the cap in the briefs, not the one fix pass or the checker.

### D-8: Three rules in `test-strategy`, beside the ladder

They go in `references/software.md`, *The gate ladder*, as three bullets. The same edit replaces the stale
`rdf_persistence.testkit.run_queue` with `rdf_persistence_test_control.run_queue`.

### D-9: `no-poll-loops` learns three `tail` shapes (DEC-5)

`tokenise` also records whether a command is piped into the next (`|` or `|&`, not `||`). `check` denies:
`tail` with an option starting `--pid`; a following `tail` with a later `grep` in the same pipeline
that has `--max-count`, `--quiet`, `--silent` or a short-option word holding `m` or `q` (`-m1`, `-m 1`, `-qE`, `-Eq`); a following `tail` behind `timeout`. `timeout` around anything
else passes, so `timeout 600 gh run watch 1` stays the allowed blocking wait. A following `tail` alone
passes. Fail open and the 64 KB limit stay.

### D-10: Builder denials use `agent-runtime`'s mechanism (DEC-5, DEC-11)

The list of the [`test-control` delta](../../test-control/specs/test-control/spec.md) is data added to that EPIC's file, without a
schema change. Deny at once, not warn first: its DEC-14 limits warn first to its own new rules. The
denial holds in a builder's own worktree too: `uv run` creates the environment there without `uv sync`.
Stage 3 starts by reading the merged mechanism (task 3.1); if it cannot tell a builder from the lead, stop and
ask. T1 covers sessions without the hook.

The guards line and the seed go to `epic-delivery` (`builder-brief.md` beside **Gate**,
`stage-loop.md` step 1). `guardrails` is not edited, a deviation from the EPIC's Impact: its
waiting text stays true and `evaluate-catalogue` is scoring it (RISK-8).

### D-11: The queue profile is one optional make file (DEC-4)

- `Makefile.tmpl`: `-include test-control.mk`, `PYTEST ?= uv run pytest`, each lane calls `$(PYTEST)
  … $(PARALLEL)`, and today's `test-changed` sits in `ifndef TEST_CONTROL`. Without the file the lanes behave as today.
- `scaffold.sh --test-queue` writes `test-control.mk` (runner, workers, `ifdef CI` plain pytest, `test-seed`,
  testmon `test-changed`), `tests/unit/test_lanes.py` and the pins. `tests/changed.py` stays as it is, unused.
- The packages are not on PyPI (checked 2026-12-12). The pin is a git source with a tag and
  `subdirectory = "test-control"`, as an existing consumer does. Task 3.5 takes the newest tag and copies no queue code.
- The profile is documented in `test-control.mk`'s header (the skill's prose budget is full);
  `testing-setup.md` gets one line, paid for by a cut there.

### D-12: Deltas and order

MODIFIED only where the living text would become false; no sibling modifies those requirements
(checked 2026-12-12, again at each stage start). `subagent-dispatch` joins the capabilities because
its living text says the wait hook denies "sleep loops only". MODIFIED requirements keep their
names and living scenario names, as the fork demands. The deltas are the final text of all three
stages and archive once. Stages 1, 2, 3, one PR each; a stage still blocked when the one before
merges ends the session.

### D-13: Baseline and success measure

Scenario 8 compares a stage delivered with the old sets and a comparable one (same appetite,
added lines within a factor of two) with the new: reviewer runs, tokens, findings raised and
accepted, wall time, read as in D-15.
The DEC-19 measure is read on the next two EPICs and gates nothing; the expected change by stage
count is in [T-9](plan-tables.md#t-9-reviewer-runs-worked-example), and the reading compares with that. A defect accepted later in a region a
skipped or scoped run did not read is named in `evidence/review-cost.md` and reopens DEC-16 or
DEC-17 with the owner.

## Algorithm / approach

Order of a stage after this EPIC, changes in bold: Prepare (**read the policy; re-index, seed, briefs with guards**)
→ Build → full gates → PR → Challenge (**`correctness`+`design`, none for a small stage, the scoped epic-end set, or the deep review; the tester on a security surface**) → Decide
(**floor to the issue, or fix every finding**) → fix pass → T3 (**unless `ci-lanes: all`**) → Check → note → Merge (**D-2**).

**Idempotency.** The merge commands re-run safely (the script only reads; a merged PR is not
merged twice); the seed swaps its file; the follow-up issue is found by its link before one is
opened; the scaffold keeps its re-run rules.

**Example 1, `local-gates`.** Gates green on `a1b2c3d`, pasted. The note is committed as `e4f5a6b`.
The diff `a1b2c3d..e4f5a6b` without the note is empty → merge, report "CI did not run". Had the fixer
changed `models/order.py` after `a1b2c3d`, `git diff --quiet` exits 1 and nothing merges.

**Example 2, the #407 case:** [T-4](plan-tables.md#t-4-the-two-merge-commands).

**Example 3, reviewer runs:** [T-9](plan-tables.md#t-9-reviewer-runs-worked-example).

### Anti-patterns

In [T-6](plan-tables.md#t-6-anti-patterns).

## Invariants

The three lens ids live in two places, `meaningfy-code-review`'s Lenses table and the navigator's
`LENSES`; `workflow.test.ts` fails when they differ. Nothing else is kept twice: the review set's
source is the workflow file, the merge condition is read from GitHub at merge time, the selection
data is rdf-persistence's.

## Error matrix

In [T-7](plan-tables.md#t-7-error-matrix).

## Risks / Trade-offs

RISK-1 to RISK-14, with likelihood, impact and handling, in [T-8](plan-tables.md#t-8-risks).

## Open Questions

- **O-1** (answered by the owner, 2026-12-12): the key of `workflow-engine`'s merge gate leaves out
  `openspec/changes/*/handover.md`. That PLAN must take it in before its gate lands.
- **O-2** (owner, before task 3.8): the cost and approval of the baseline, scenario 8.
- **O-3** (answered yes, 2026-12-12): P-0009 is restated as `merge-on: local-gates`, by a rule PR.
- **O-4** (owner, before task 3.4; blocks nothing): a stopping rule for a builder's task (`inputs/qa.md`, Q26).

## Delivery decisions

- **D-16** (2026-12-13, owner) Under `local-gates` a cancelled check stops the merge even with no
  step; only a failed job with no step counts as never started (stage 1 checker; test case
  "lg cancelled job without steps").
