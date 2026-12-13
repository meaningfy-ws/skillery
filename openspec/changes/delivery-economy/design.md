> Derives from: EPIC `delivery-economy` ([`proposal.md`](proposal.md)), DEC-1 to DEC-13. Breakdown in [`tasks.md`](tasks.md), tables in [`plan-tables.md`](plan-tables.md).

# Design: faster, cheaper delivery

## Context

Three stages: merge policy, review set, test control. State of the siblings on 2026-12-12 (none has
merged since the EPIC was shaped):

- `workflow-engine`: planned. Migrates `epic-delivery.workflow.json` (its task 4.1) and makes
  `full-gates` guard ship and merge at the git tree of the PR head. Stage 2 here waits for it.
- `agent-runtime`: shaped, no PLAN. Gives the role inventory and the enforcement for subagents.
  Stage 3 here waits for it; until then this PLAN can cite only its
  [proposal](../agent-runtime/proposal.md#key-decisions).
- `evidence-scope`: in delivery. Its [D-3](../evidence-scope/design.md#d-3) makes a pasted gate
  result name its commit. Whoever lands second rebases.

## Goals / Non-Goals

**Goals:** each repository says how a merge is earned; fewer reviewer runs and shorter reports for
the same accepted defects; parallel sessions stop fighting over tests. Proof: the eight scenarios of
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
the reason. The two commands are in [T-4](plan-tables.md#t-4-the-two-merge-commands); the script's draft is
[`inputs/merge-ready.draft.sh`](inputs/merge-ready.draft.sh), its trial with a stub `gh` beside it.

- The script never merges: `workflow-engine`'s gate and a person must see `gh pr merge` in the command.
- `ci`: wait for the runs of the head commit and for the checks, then confirm both. The waits prove
  nothing (`gh run watch --exit-status` fails on a *skipped* run), so only the confirmations decide.
- `local-gates`: refuse if any file but the hand-over note differs between `<gate-sha>` and the head, if
  a required review is missing, or if a check is red. An Actions job that failed with no steps never
  started (billing, #451; seen on two real runs) and does not count; a cancelled one does (D-16). The note costs no second gate run.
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

### D-5: The review sets gain one key, `epic_end` (DEC-6)

The values of `reviews` in `epic-delivery.workflow.json` are in
[T-5](plan-tables.md#t-5-the-review-sets): one L2+L3 run per stage; from MEDIUM up `epic_end`
holds the groups L2, L3+L4+L5 and L1; `risk_reviewers` becomes 4 from LARGE up.

- `small_stage` leaves the file: the default is already one run. The navigator still reads the key.
- **The epic end is the last build stage's Challenge**, in place of its L2+L3 run. Its diff is `gh pr diff
  <n>` of each merged PR of the EPIC (the hand-over note lists them) plus `git diff
  origin/<base>...HEAD`; a range from the EPIC's start would hold the siblings' work. The brief names
  these commands. Accepted findings go to that stage's one fix pass. A one-stage EPIC from MEDIUM up
  has only this set. With a recorded risk (LARGE and up) the deep review takes its place.
- **The navigator must learn the key.** `reviewError` rejects an unknown key and `overspawn` would flag
  three reviewers where one is allowed (a denial, once the engine lands). Change: accept and check
  `epic_end` (lens groups, as `lenses`); `ceiling` is the largest of `reviewers`, `epic_end`'s length
  and, with a risk, `risk_reviewers`: an upper bound, since the navigator does not know the last stage.
  This is data the EPIC owns, not engine work; made after the engine's migration, logged to that EPIC.

### D-6: One edit of `meaningfy-code-review` (DEC-7, DEC-8)

Cap, Critical calibration, skip list, the L2 repeated-test Warning (checklist rules 18, 19 and 22) and
the L1 `AP-SPARQL-FROM-STRINGS` line. The skip list is in the **brief**: the lead names the static checks
that passed; the catalogue is not edited (no-go). `agents/code-reviewer.md` gets the new groups, the new
refusal text and "four runs", and no method. Texts: the
[`pr-review-modes` delta](specs/pr-review-modes/spec.md).

### D-7: The floor's list moves to one follow-up issue (DEC-7)

One issue per EPIC, linked under `## Delivery decisions`; later stages add lines to it. The issue is
opened under the approval that opens the PR. The developer's option is named **fix every finding**; it is a `D-n`, lifts the cap in the
briefs and changes neither the one fix pass nor the checker.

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

The list of the [`test-control` delta](specs/test-control/spec.md) is data added to that EPIC's file, without a
schema change. Deny at once, not warn first: its DEC-14 limits warn first to its own new rules. The
denial holds in a builder's own worktree too: `uv run` creates the environment there without `uv sync`.
Stage 3 starts by reading the merged mechanism (task 3.1); if it cannot tell a builder from the lead, stop and
ask. T1 covers sessions without the hook.

The guards line and the seed go to `epic-delivery` (`builder-brief.md` beside **Gate**,
`stage-loop.md` step 1). A deviation from the EPIC's Impact: `guardrails` is not edited. Its waiting text
stays true, it has 724 bytes left, and `evaluate-catalogue` is scoring it (RISK-8).

### D-11: The queue profile is one optional make file (DEC-4)

- `Makefile.tmpl`: `-include test-control.mk`, `PYTEST ?= uv run pytest`, each lane calls `$(PYTEST)
  … $(PARALLEL)`, and today's `test-changed` sits in `ifndef TEST_CONTROL`. Without the file the lanes behave as today.
- `scaffold.sh --test-queue` writes `test-control.mk` (runner, workers, `ifdef CI` plain pytest, `test-seed`,
  testmon `test-changed`), `tests/unit/test_lanes.py` and the pins. `tests/changed.py` stays as it is, unused.
- The packages are not on PyPI (checked 2026-12-12). The pin is a git source with a tag and
  `subdirectory = "test-control"`, as an existing consumer does. Task 3.5 takes the newest tag and copies no queue code.
- The profile's documentation is the header of `test-control.mk`, because the skill has 31 bytes left of its
  24,576-byte prose budget; `testing-setup.md` gets one line, paid for by a cut there.

### D-12: Deltas and order

MODIFIED only where the living text would become false; no sibling modifies those requirements
(checked 2026-12-12, again at each stage start). `subagent-dispatch` joins the capabilities because
its living text says that the wait hook denies "sleep loops only". The requirement *The default review is two grouped runs* keeps its name, since a
MODIFIED block must match it. The deltas are the final text of all three stages and archive once.
Stages 1, 2, 3, one PR each. If stage 2 or 3 is still blocked when the one before it merges, the session ends; it does
not start early.

### D-13: Baseline and success measure

Scenario 8 compares one stage already delivered with the old sets and one comparable stage delivered
with the new ones: reviewer runs, findings raised and accepted, wall time, read by
`session-retrospective`. "Comparable": same appetite and added lines within a factor of two. The DEC-8
measure is read on the next two EPICs and gates nothing. Its "about a third" is what the sets give from
five stages up; by stage count the expected change is in Example 3, and the reading compares with that.

## Algorithm / approach

Order of a stage after this EPIC, changes in bold: Prepare (**read the policy; re-index, seed, briefs with guards**)
→ Build → full gates → PR → Challenge (**L2+L3, or the epic-end set, or the deep review**) → Decide
(**floor to the issue, or fix every finding**) → fix pass → T3 (**unless `ci-lanes: all`**) → Check → note → Merge (**D-2**).

**Idempotency.** Both merge commands are safe to run again: the script only reads, and a merged PR is not merged twice. Re-running the seed replaces its file by a swap. The follow-up issue is
found by its link in `design.md` before one is opened. The scaffold keeps its existing re-run rules.

**Example 1, `local-gates`.** Gates green on `a1b2c3d`, pasted. The note is committed as `e4f5a6b`.
The diff `a1b2c3d..e4f5a6b` without the note is empty → merge, report "CI did not run". Had the fixer
changed `models/order.py` after `a1b2c3d`, `git diff --quiet` exits 1 and nothing merges.

**Example 2, the #407 case.** The PR lists one passing secret scan; the CI run is `queued`. Today: the watch
returns, the guard sees one pass, the PR merges. New: the script waits for the queued run; if it ends
in failure, the confirmation refuses and nothing merges.

**Example 3, reviewer runs.** A LARGE EPIC of three build stages, no risk, stage 1 parses uploads. Today
2 + 2 + 2 = 6 runs. New: 1 + 1 + 3 = 5 (17% fewer). Five stages: 10 against 7 (30%). One stage: 2
against 3, or 2 with no security surface: no saving.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Put the merge inside the script | confirm in the script, merge in the command | it would pass the engine's merge gate unseen |
| Treat "no check listed" as green | need at least one run and one check | #337, #407 |
| Take a red Actions job as "did not run" without looking | count its steps | a real failure would merge |
| Add the epic-end set on top of the stage's L2+L3 | run it in its place | pays twice for L2 and L3 |
| Deny `timeout` or `tail -f` in general | deny the three shapes, test the near misses | a false denial stops a builder |

## Invariants

None: the EPIC writes no data that two places keep. The review set has one source (the workflow file), the merge
condition is read from GitHub at merge time, and the selection data is rdf-persistence's.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Head commit has no run yet | run list empty twice, 60 s apart | start again, three times at most, then ask |
| Head commit never gets a run (`[skip ci]`, no workflow) | still empty after that | ask; recommend `local-gates` if CI cannot run there |
| A required review is missing under `local-gates` | `reviewDecision` | refuse; the developer gets the review |
| A run is cancelled or needs approval | conclusion not in the list | nothing merges; re-run it (`gh run rerun`) or ask |
| A push lands during the wait | `--match-head-commit` refuses | start again for the new head |
| `gh` fails or loses the network | non-zero exit at that link | read the PR state; if `MERGED`, stop; else start again |
| Code changed after the pasted local result | `git diff --quiet` exits 1 | run the full gates, paste again |
| `<gate-sha>` is unknown after a rebase | `git diff` exits 128 | run the full gates on the new head |
| The last build stage was not known in advance | the EPIC stops early | run the epic-end set before the demo (spec) |
| The epic-end diff is too large for one run | the reviewer names files it did not read | split that run by folder, record a `D-n` |
| Old navigator reads a file with `epic_end` | file reported invalid | ship both in one release; the PR changes both |
| The seed fails or is still running | no swap; old data stays | builders' selection falls back to the fast lane; the lead reads the log once |
| Queue package missing or tag gone | `uv sync` fails at scaffold | remove `test-control.mk`, `test_lanes.py` and the two pins: the standard lanes return |
| The hook itself errors | its exit | allow the command (fail open) |

## Risks / Trade-offs

| Risk | Likelihood, impact | Handling |
|---|---|---|
| RISK-1 the lighter set misses a defect; a security flaw may sit on `develop` until the epic end | medium, high | deep review on a recorded risk; L1 at the end; DEC-8 measure |
| RISK-2 a red CI goes unseen | low, high | opt-in; a check that ran red still stops; the report says CI did not run |
| RISK-3 the hook denies a legitimate command | low, medium | exact shapes, near-miss tests, fail open |
| RISK-4 `agent-runtime` slips or differs; both edit `stage-loop.md` and `hooks.yaml` | high, medium | stage 3 last; task 3.1; D-12 |
| RISK-5 testmon misses non-Python files; a seed per tree costs minutes | medium, low | accepted (R5); the full gates catch it; stated in the template |
| RISK-6 a heavy dependency in a scaffold | low, medium | opt-in |
| RISK-7 the cap hides a real Warning | medium, low | the count of left-out Warnings; the follow-up issue; the lift |
| RISK-8 a merge spoils `evaluate-catalogue`'s comparison | low, medium | none of its four scored artefacts is edited; task 3.1 checks again |
| RISK-9 `workflow-engine` merges with a gate the note commit breaks | medium, high | O-1 |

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
