# Clarity gate: epic-portfolio-review PLAN

PLAN = `design.md` + `tasks.md`, appetite MEDIUM. The lead asked for subagents (P-0006): the plan
attack by `plan-attacker`, run 1 by `gate-runner`, run 2 inline by the planner on run 1's gaps only.

- run 1, 2026-12-16, 8.9/10, fail
- run 2, 2026-12-16, 9.2/10, pass
- run 3, 2026-12-17, 8.4/10, fail
- run 4, 2026-12-17, 9.0/10, pass

Run 3 is `gate-runner` run 1 on the PLAN revised for the layered script (D-11, rule P-0013; stage 2
renumbered 2.1 to 2.12). Gaps: 2.7, 2.9, 2.10 and 2.11 break the three-files limit or omit files they
need; the shaped date is built in 2.3 and again in 2.7; the adapters lack methods the checks read (PF-2
commit half, scope text, hand-over `## Next`, folders without `proposal.md`, trace-line count);
`Unavailable` and the `__init__.py` files have no task; the Verification `pytest` line omits `TL`,
`TS`, `TA`; `proposal.md` still names one script file; this log claims anchors the files do not show.
Fixed in `bed64c6b` (stage 2 is now 2.1 to 2.15, the riskiest task 2.8). Run 4 is the planner's inline
read of those gaps only, as in 2026-12-16 (the reader's contract allows one scoring): every stage 2
task names at most three files, tests counted; the shaped date is built once (2.4); every port method
has a building task (2.3, 2.4, 2.10); `Unavailable` is placed (2.2, 2.13, 2.14); the `pytest` line,
`proposal.md`, the anchor note, INV-5 and 2.1's inventory run are corrected; stage 2 sums to 460.
The score is the planner's own estimate, not an independent reading.

Accepted gaps: none (no `DEC-` needed).

## Plan attack (before run 1) and how it was folded

17 findings, 3 critical; the sinking assumption was "the D-3 to D-7 wording equals the prototype's
rules" (answered: the build's rules are the PLAN's, `design.md#d-3` to `#d-8` now say each case).

| # | Finding | Fold |
|---|---|---|
| 1 | the agent body is at the 40-line cap; the review adds about 8 | 3.6 holds the full text, *Sessions* folded into *Goal*; checked on a scratch copy: 40 lines, no lint finding |
| 2 | `S` loads before `score` exists | 1.2 writes `score` and `expected.md`; `scenario.yaml` lands last (1.3) |
| 3 | the *without* arm at stage 1 refuses (covers hash, approvals in that tree) | D-11 d: the traced session is the hand-scored baseline; 3.9 |
| 4 | replay identity and hashes | D-1: fixed identity and dates, `repo.head`; `test_replay_is_reproducible` |
| 5, 6 | PF-1 scanned text; any pass versus the last run | D-2 header text before the first `## `; D-3 last run line; RISK-8 |
| 7 | PF-2 vacuous "all ticked"; which sections count | D-5 numbered sections, at least one task; 2.5 cases |
| 8 | `git mv` loses the shaped date | D-4 `--follow`; none → skipped per change; 2.4 case |
| 9 | 11 checks, not 12 | D-9 and 1.2: 12 |
| 10 | INV-5's test never runs | template tests 3.2 to 3.4, score `test_changed_repo_fails` |
| 11 | one subagent shaping and planning breaks the one-session rule | D-10 and D-11 e: a shaping then a fresh planning subagent; spec deltas amended |
| 12 | *Side effects* omit `CHANGELOG.md`, `make roadmap` | 3.6 text |
| 13 | ownership rows prove little, `<date>` never matches | 3.1: regex, scope stated |
| 14 | a copy without `.git` inside another repository | D-8 top-level check; 2.8 case |
| 15 | PF-7 flags this EPIC's own example; nested layout | D-7 any scope line with new/create/add; RISK-9 |
| 16 | limits keys | 1.3 exact keys |
| 17 | coarse PF-5 fixture | D-1: `navigator.md` at `201ac9a5^`, `CHANGELOG.md` via `401c3f21` |

## Run 1 gaps and their fixes (run 2 read only these)

| # | Item | Gap | Fix |
|---|---|---|---|
| 1 | 10 | INV-5 and INV-3 had no test per path | each path names a test or "none" with its reason; `test_markdown_cut_keeps_evidence` (2.7 since the 2026-12-17 renumbering), `test_cluster_brief_forbids_shared_files` (3.3), `test_cluster_record_quotes_the_decision` (3.4) |
| 2 | 12 | 2.9 had no `design.md#d-n` anchor | `design.md#d-1` added |
| 3 | 12 | bare references to `inputs/qa.md`, `tasks.md` 3.3, `specs/epic-shape/spec.md` | anchored as written then; the plain references in `design.md` (`inputs/qa.md` Q6, "task 3.3", `proposal.md`) are the current form (run 3 noted the difference; the lint link check passes on plain paths) |
| 4 | 2 | "12 checks on `review.md`" | "12 checks, 11 on `review.md`", one on `repo/` |

Run 2 (inline): the four gaps are closed; item 10 passes (every INV row names a test or a reasoned
"none" per path), item 12 passes; consistency and reference clarity rise to 9; score 9.2/10.
