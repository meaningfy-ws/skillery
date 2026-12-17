# Clarity gate: orca-binding

## EPIC readiness check (lightweight), 2026-12-15: pass

Problem stated (a lead idles; the next stage waits for the developer); appetite named (MEDIUM,
DEC-3); every open point of the sliced EPIC decided as a `DEC-` (DEC-3 to DEC-13) or left to the
owner under X-9; no-gos present; golden-thread parents cited.

## Plan attack (inline, MEDIUM), 2026-12-15

| # | Counterexample | Fix |
|---|---|---|
| 1 | The developer starts the hand-over Prompt by hand while the automatic lead runs: two leads | Every session claims; `--claim [<change>]`; the Prompt starts with it (D-5, INV-1, error row) |
| 2 | The new worktree is cut from a local `develop` that lacks the merged note | `--base-branch origin/<base>` (D-7) |
| 3 | A stage merged with a task of the same stage still named: a claim per stage blocks it | Claim key is the named task, `<id> <n>.<m>` (D-5) |
| 4 | `gh run list` run outside the repository has no repo context | The script runs from `<repo>` (D-5) |
| 5 | `flock` missing on macOS; the precheck past 60 s | Exit 2, run skipped, error row; macOS waits for a server EPIC (X-9) |
| 6 | `gate-create` needs an Orca task id, not a `tasks.md` id | `task-create` first when none exists (D-6) |
| 7 | A merged-lens reviewer runs at the agent's model, not the role's | The role's model where `team-and-briefs.md` says so (D-4) |

Sinking assumptions: S-3 (the lead is woken after ending its turn) and S-6 (precheck semantics on a
project automation). Both are go criteria of the spike (D-1); false means a no-go re-shape (DEC-13).

## Runs

- run 1, 2026-12-15, 9.1/10, pass (epic-planner, inline; MEDIUM, P-0006)
- run 2, 2026-12-16, 9.0/10, pass at LARGE (DEC-17): the plan amended by DEC-14 to DEC-16 (stall
  sweep); `design.md` is 16,105 bytes, inside LARGE's 16,384 (over MEDIUM's 12,288)

## Re-shape, 2026-12-16 (group B merged, DEC-18 to DEC-25): not re-gated

Plan attack by `plan-attacker` (LARGE), 10 findings, folded into `design.md` D-1, D-5, D-7, D-9,
D-10 and DEC-25 except those listed as todos (`tasks.md` OT-15 to OT-18): (1) a merged stage's
claim blocked the next: a line now holds only while the note names its task; (2) stage 1 could not
claim: `--claim` takes the first open task without a note; (3) a pending gate started a paid session
hourly, `--release` emptied the daily cap and could delete another's claim: live sign (5), Open
`none`, the `starts` file, a release token; (4) a replayed event before the bot claims: install
order (D-10, DEC-25); (5) local roadmap and `uv` writes: an `origin/<base>` export and
`.venv/bin/python -B`, `PATH` rendered, exit 2 visible in `automations runs`; (6) row matching and
other repositories folded, stage disagreement open (OT-15); (7) `parent.parent` and `named_tasks`
folded, symlink check open (OT-18); (8) the project kind dropped (DEC-25), `<R>` run in a test;
(9) task sizing partly folded (3.1 to 3.5), the rest open (OT-16); (10) the SOUL.md guards apply
through the bot kind; the spec deltas are not updated (OT-17).
No gate run 1 or 2: the owner stopped the work as good enough. The last score is run 2 below,
9.0/10, on the PLAN before the re-shape; it does not cover DEC-18 to DEC-25 (`tasks.md` OT-10).
`design.md` is 15,3xx bytes, inside LARGE's 16,384.

## Run 2: the score (the amendment)

Items 1 to 13 hold after three fixes made during the run: a circular definition of a fresh claim
(D-5 against D-9), the liveness list copied into DEC-15 (now a link to `design.md#d-9`), and
"recently active" in DEC-15 and the spec (now `--stale-hours`). Item 10's invariants clause holds
(INV-1 to INV-5, six kinds each, a test per path; the new manual checks are `@manual` scenarios to
add in task 3.4). Minimums LARGE: 8 anti-patterns, 15 error rows, 3 worked examples.

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 9.2 |
| Specificity | 0.20 | 8.6 |
| Consistency | 0.15 | 9.2 |
| Structure | 0.15 | 9.2 |
| Disambiguation | 0.15 | 9.0 |
| Reference clarity | 0.10 | 8.8 |

Remaining deductions: the roadmap command line's output is unread (task 3.7 reads it first) and S-8
is unseen (a spike row, with RISK-7 as fallback); the caps' values are defaults awaiting the owner
(OQ-4). The byte budget was the blocker: the amendment adds about 4 KB, so the plan fits LARGE, not
MEDIUM. The owner chose DEC-17 on 2026-12-16: the appetite is LARGE and the sweep stays in this EPIC.
The weighted sum is 9.01; the margin is thin, so any further growth of `design.md` (283 bytes of room)
needs a trim first. No accepted-gap `DEC-`.

## Run 1: the score

Items 1 to 13 hold; item 10's invariants clause holds (INV-1 to INV-4, six kinds each, a test per
path; manual checks are `@manual` scenarios in tasks 2.4 and 3.4). Minimums MEDIUM: 6 anti-patterns,
11 error rows, 2 worked examples. `design.md` within the MEDIUM budget of 12,288 bytes.

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 9.3 |
| Specificity | 0.20 | 9.0 |
| Consistency | 0.15 | 9.3 |
| Structure | 0.15 | 9.2 |
| Disambiguation | 0.15 | 9.0 |
| Reference clarity | 0.10 | 8.6 |

Remaining deductions: the flags of `gate-list` and `task-create` are left to the spike (S-5), not
designed; the spec deltas cite `design.md#d-n` in backticks rather than relative links. One small gap
folded in (the `team-and-briefs.md` anchor). No accepted-gap `DEC-`.

## Scenario sign-off

Skipped under R-0033; recorded in `tasks.md` OT-7. The acceptance demo (task 3.6) is the person's check.
