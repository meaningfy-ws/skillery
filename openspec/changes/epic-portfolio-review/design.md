> Derives from: EPIC `epic-portfolio-review` (`proposal.md`, DEC-1 to DEC-16). Ids: DEC-n
> `proposal.md#key-decisions`; D-n `#decisions`; INV-n `#invariants`; RISK-n `#risks--trade-offs`.

## Context

The failure case is `inputs/session-2026-12-16.md`; the eight checks are `inputs/qa.md#q6-what-does-the-script-check-and-what-stays-judgment`. A
throwaway prototype (not committed) ran the D-3 to D-7 rules on `f6274ee9`: every seed row flags,
the extras are Example 1; the rules below are the build's, the prototype is not. The GitNexus index
is 62 commits stale: impact lines come from text search (`tasks.md` header).

## Goals / Non-Goals

**Goals:** the EPIC's *What must be proven*, in three stages. **Non-Goals:** the EPIC's no-gos; the
`portfolio` workflow variant (later EPIC, DEC-2).

## Decisions

- <a id="d-1"></a>**D-1 Fixture (DEC-9).** In the scenario's `input/`: `history.json`
  (`{"commits": [{"date", "message", "source", "files": {path: text}}]}`, dates non-decreasing) and
  `replay.py` (stdlib): builds `./repo`, one commit per entry, `git -c user.name=fixture -c
  user.email=fixture@invalid`, author and committer date from `date`, so hashes repeat; writes
  `repo.head` (HEAD's hash) beside `repo`; refuses when `repo` exists. JSON: the lint link check
  never reads it. Commits: (1) base, 2026-06-01, an empty marker per archive folder, skill, agent,
  mod and spec name at `f6274ee9`; (2) per open change, at its real dates: one commit adding
  `proposal.md`, one adding the rest (last touch); `stage-sessions` gets only `deviations.md`; (3)
  replays, in date order: `1ed56ff5` (`openspec/roadmap.yaml` `issues:` only, `navigator.md` at
  `201ac9a5^`, `CHANGELOG.md` at `401c3f21^`), `401c3f21` (`CHANGELOG.md`), `8179cb04` (message
  with `Refs:`, a stub `tools/roadmap/derive.py`), `201ac9a5` (`navigator.md`, `Refs:` line); (4)
  `control-clean`, 2026-12-15, fabricated: header "PLAN gated" with `- run 1, 2026-12-15, 9.2/10,
  pass`; a line naming `hook-driven-sessions`, `skill-types` with `archive/` links; "New skill
  `skills/control-probe/`"; `agents/verifier.md`; task `- [ ] 1.1`; `## Next` "Task 1.1".
- <a id="d-2"></a>**D-2 Report (DEC-6, INV-2, INV-3).** `portfolio_facts.py [--repo PATH] [--json]`.
  Per open change (by id): shaped (D-4), last touch, ticks `x/n` (D-5 sections), last run line,
  lines saying "by recommendation", position (D-8), header = `proposal.md` text before the first
  `## `, collapsed (shown cut at 120 characters; PF-1 reads it whole). Markdown: `# Portfolio
  facts`, *Skipped*, trace-line count `n of m` (RISK-3), *Changes* table, *Flags* table (check,
  change, evidence, detail; sorted). `--json`: same keys, `sort_keys`, indent 2. No clock, no
  absolute path. Exit 0 when a report prints; 2 on no `openspec/changes/` or bad arguments. Git:
  list arguments, `GIT_OPTIONAL_LOCKS=0`, read commands only (INV-1).
- <a id="d-3"></a>**D-3 PF-1.** Header phrases (case-insensitive): `not\s+(yet\s+)?gated`,
  `gate\s+(run\s+\d+\s+)?waits?`. Flag when the last run line of the gate log is a pass (as
  `derive._gate_score`). Evidence: both `file:line`. A pass voided in prose still flags (RISK-8).
- <a id="d-4"></a>**D-4 PF-3 and PF-4, one partition (corrects DEC-8).** Shaped = oldest commit
  adding `proposal.md` (`--follow`, so a `git mv` counts); none → the change is listed under
  *Skipped* for PF-3 and PF-4. Siblings = ids under `archive/YYYY-MM-DD-<id>` dated strictly after
  shaped, minus skill, agent and mod names. Scope: `proposal.md`, `design.md`, `tasks.md`,
  `handover.md`. Named on a line without `archive/` or "archived" → PF-3 (every line in `--json`,
  the first plus "and N more" in Markdown); named nowhere → PF-4 (newest first, ten in Markdown,
  "and N more (--json)"; RISK-5). Without git both are skipped.
- <a id="d-5"></a>**D-5 PF-2.** Tasks = checkboxes in numbered `## N.` sections only (as
  `derive._sections`); PF-8 uses the same. `tasks.md` with at least one task, all ticked → flag;
  no task ticked and a `^(Refs|Trace): <id>\b` commit touching a path outside `openspec/`,
  `CHANGELOG.md`, `docs/development/roadmap.` → flag (hash, first path).
- <a id="d-6"></a>**D-6 PF-5.** Per `issues` entry: backticked paths in the title; the oldest
  commit adding `id: <id>` (`git log -S`); a later commit deleting a line of that path sharing a
  word trigram with the title → flag (hash, path, deleted line).
- <a id="d-7"></a>**D-7 PF-6, PF-7, PF-8.** PF-6: a folder under `changes/` (not `archive`, not
  dot) without `proposal.md`; no other check. PF-7: in the D-4 scope, `agents/<n>.md`,
  `tests/features/agents/<n>.feature`, `skills/<n>/` where `<n>` is no agent, no skill, not the
  change id, and on no scope line of that change with `new`, `create[sd]?` or `adds?` (RISK-9).
  PF-8: in `handover.md` `## Next`, a token `N.M` (not inside a longer number) that is a ticked task.
- <a id="d-8"></a>**D-8 Skips (DEC-7, DEC-8, INV-4).** No `openspec/roadmap.yaml` or no `yaml`:
  PF-5. No git (binary, commit, or `git rev-parse --show-toplevel` not `--repo`): shaped, last
  touch, PF-2 commit half, PF-3, PF-4, PF-5. `skillery_roadmap` absent or raising: position, reason
  printed. Position = `derive.position(repo, id, derive.changes(repo))`, labelled "no group or
  predecessor".
- <a id="d-9"></a>**D-9 Scenario (DEC-10, RISK-4).** `review-f6274ee9`, lead `claude-sonnet-5-5`,
  no workers; the prompt names no skill. Score, 12 checks, 11 on `review.md`: nine seed-token rows
  (change id and token on one line), clusters `scenario-runner`+`evidence-scope` and
  `workflow-contract`+`dependency-lint` (one `## Cluster` line each); one on `repo/`, unchanged (HEAD equals
  `repo.head`, `git status --porcelain` empty, `GIT_OPTIONAL_LOCKS=0`).
- <a id="d-10"></a>**D-10 Skill (DEC-1 to DEC-5, DEC-11, DEC-16).** Phases facts, diagnose, decide,
  apply; the fan-out is a branch of apply: per cluster a shaping subagent, then, after its report,
  a fresh planning subagent (the one-session rule holds). Brief fields: `tasks.md#t-3-3`.
- <a id="d-11"></a>**D-11 Corrections to the EPIC.** (a) DEC-16 "commits once": the planner refuses
  committing; the review leaves one change set and advises its commit. (b) Spec deltas carry
  DEC-16. (c) DEC-8's skip list gains PF-3. (d) DEC-10's *without* arm: the runner installs bundles
  from the working tree and hashes `covers`, so a run at an older commit refuses; the baseline is
  the traced session scored by hand on `expected.md`, no model run. (e) DEC-16 split per D-10.

## Algorithm / approach

Replay refuses an existing `repo`; the script is read-only and safe to rerun.

**Example 1, calibration on `f6274ee9`.** PF-1: the two seed rows plus `scenario-runner`,
`commercial-portfolio`. PF-3: `evidence-scope` names `delivery-economy` 6×, `workflow-engine` 3×,
`agent-runtime` 3×; extras in five changes. PF-4: `orca-binding` 2 (`hook-driven-sessions`,
`skill-types`); `evaluate-catalogue` 41. PF-5: `201ac9a5` only (`changelog-session-highlight`: no
trigram). PF-7: `checker.feature` only. PF-8: `evidence-scope` 1.5, `commercial-portfolio` 3.3, 3.4.

**Example 2, no git.** `repo` copied without `.git`: shaped and last touch "—"; *Skipped* lists
PF-3, PF-4, PF-5 and PF-2's commit half, "no git history"; PF-1, PF-6, PF-7 still flag.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Read the live `openspec/changes/` in a test | Replay `history.json` | DEC-9 |
| Flag every archived name | The D-4 partition | 150 noisy rows |
| Rank PF-4 or guess a contradiction | List, newest first | rabbit-hole |
| A phrase without a seed case | Grow D-3 only from a seed | RISK-1 |
| Import `tools/` from the script | `skillery_roadmap` or skip | DEC-7 |
| Re-shape in the review without subagents asked | The cluster's hand-over note | DEC-4 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | A run changes no byte of the repository | same tree hash twice; a cache file | create: a file; update: a file written; replace, delete, bulk or import: none; internal: git refreshing the index | `test_runs_are_read_only`, fixture, no-git, no-roadmap copies |
| INV-2 | Same tree and history, byte-equal output | sorted rows; listing order | create, update, replace, delete: none; bulk or import: both formats; internal: a clock or path | `test_two_runs_are_byte_equal`, both formats |
| INV-3 | Every flag names a file and line or a commit | PF-5 prints `201ac9a5`; "may be fixed" | create: each check's flag; update, replace, delete, bulk or import: none; internal: Markdown truncation | create: `test_every_flag_has_evidence`; internal: `test_markdown_cut_keeps_evidence` |
| INV-4 | A check that cannot run is listed with its reason | PF-5 skipped, no roadmap; PF-5 absent | create, update, replace, delete, bulk or import: none; internal: the D-8 paths | `test_skips_are_listed`, one case per D-8 path |
| INV-5 | No merge, deferral or re-shape without a recorded owner decision | note quotes date and words; DEFERRED, no decision | create: deferral note; update: none, a status correction needs no decision (DEC-11); replace: re-shape; delete: none, the review archives nothing; bulk or import: roadmap moves; internal: a cluster subagent, or the owner away | create: `test_deferral_note_requires_the_decision`; replace: `test_cluster_brief_quotes_the_decision`; bulk: `test_cluster_record_quotes_the_decision`; internal: `test_cluster_brief_forbids_shared_files`, score `test_changed_repo_fails` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| No `openspec/changes/` | D-2 | message, exit 2 |
| No roadmap, no `yaml`, no git | D-8 | listed as skipped, other checks run |
| `skillery_roadmap` raises | D-8 | position skipped, error class shown |
| A file is not UTF-8 | `errors="replace"` | report runs; text test |
| `replay.py` finds `repo` | replay | exit 1, nothing written |
| A new header phrase is missed | the header column | owner reads it; a seed grows D-3 |
| A subagent edits another folder | lead's `git status` against the brief | revert the path, rerun once, then owner |
| No approval row | the runner refuses | acceptance records "not run" (RISK-4) |

## Risks / Trade-offs

- **RISK-1** to **RISK-5** as `inputs/qa.md#risks`, each mitigation placed in D-2 to D-9.
- **RISK-6** (possible, low) trigram matching misses a fix that rewrote every word: accepted.
- **RISK-7** (likely, low) the stale index hides a caller: no task edits an existing symbol.
- **RISK-8** (possible, low) a pass voided in prose, or a quoted phrase, flags PF-1: accepted; the
  owner reads the evidence.
- **RISK-9** (unlikely, low) a nested `skills/<a>/<b>/` path: PF-7 reads `<a>`; skills are flat.

Tests moved: none. `tests/test_scenario_scores.py` gains cases only.

## Open Questions

None for the build; owner items are `tasks.md#open-todos`.
