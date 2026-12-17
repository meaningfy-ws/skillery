## Context

Eight checks: `inputs/qa.md` Q6. A throwaway prototype ran the D-3 to D-7 rules on `f6274ee9`: every
seed row flags, the extras are the calibration example; the rules below are the build's.

## Decisions

### D-1 Fixture (DEC-9)
In the scenario's `input/`: `history.json` (`{"commits": [{"date", "message", "source", "files":
{path: text}}]}`, dates non-decreasing) and `replay.py` (stdlib): builds `./repo`, one commit per
entry, `git -c user.name=fixture -c user.email=fixture@invalid`, author and committer date from
`date`, so hashes repeat; writes `repo.head` (HEAD's hash) beside `repo`; refuses when `repo` exists.
JSON, so the lint link check never reads it. Commits: (1) base, 2026-06-01, an empty marker per
archive folder, skill, agent, mod and spec name at `f6274ee9`; (2) per open change, at its real
dates: one commit adding `proposal.md`, one adding the rest (last touch); `stage-sessions` gets only
`deviations.md`; (3) replays in date order: `1ed56ff5` (`openspec/roadmap.yaml` `issues:` only,
`navigator.md` at `201ac9a5^`, `CHANGELOG.md` at `401c3f21^`), `401c3f21` (`CHANGELOG.md`), `8179cb04`
(message with `Refs:`, a stub `tools/roadmap/derive.py`), `201ac9a5` (`navigator.md`, `Refs:` line);
(4) `control-clean`, 2026-12-15, fabricated: header "PLAN gated" with `- run 1, 2026-12-15, 9.2/10,
pass`; a line naming `hook-driven-sessions`, `skill-types` with `archive/` links; "New skill
`skills/control-probe/`"; `agents/verifier.md`; task `- [ ] 1.1`; `## Next` "Task 1.1".

### D-2 Report (DEC-6; INV-2, INV-3)
`portfolio_facts.py [--repo PATH] [--json]` (the entrypoint of D-11). Per open change (by id): shaped (D-4), last touch, ticks
`x/n` (D-5 sections), last run line, lines saying "by recommendation", position (D-8), header =
`proposal.md` text before the first `## `, collapsed (shown cut at 120 characters; PF-1 reads it
whole). Markdown: `# Portfolio facts`, *Skipped*, trace-line count `n of m` (RISK-3), *Changes* table,
*Flags* table (check, change, evidence, detail; sorted). `--json`: same keys, `sort_keys`, indent 2.
No clock, no absolute path. Exit 0 when a report prints; 2 on no `openspec/changes/` or bad arguments.
Git: list arguments, `GIT_OPTIONAL_LOCKS=0`, read commands only (INV-1).

### D-3 PF-1, header behind the facts
Header phrases (case-insensitive): `not\s+(yet\s+)?gated`, `gate\s+(run\s+\d+\s+)?waits?`. Flag when the
last run line of the gate log is a pass (as `derive._gate_score`). Evidence: both `file:line`. A pass
voided in prose still flags (RISK-8).

### D-4 PF-3 archived change named as open, PF-4 archived since shaping and never named
One partition, so not every archived name flags (150 noisy rows). Shaped = oldest commit adding `proposal.md` (`--follow`, so a `git mv` counts); none: the change is
listed under *Skipped* for PF-3 and PF-4. Siblings = ids under `archive/YYYY-MM-DD-<id>` dated
strictly after shaped, minus skill, agent and mod names. Scope: `proposal.md`, `design.md`,
`tasks.md`, `handover.md`. Named on a line without `archive/` or "archived": PF-3 (every line in
`--json`, the first plus "and N more" in Markdown). Named nowhere: PF-4 (newest first, ten in
Markdown, "and N more (--json)"; RISK-5). Without git both are skipped.

### D-5 PF-2, work landed in an open folder
Tasks = checkboxes in numbered `## N.` sections only (as `derive._sections`); PF-8 uses the same.
`tasks.md` with at least one task, all ticked: flag. No task ticked and a `^(Refs|Trace): <id>\b`
commit touching a path outside `openspec/`, `CHANGELOG.md`, `docs/development/roadmap.`: flag (hash,
first path).

### D-6 PF-5, a roadmap ticket a later commit fixed
Per `issues` entry: backticked paths in the title; the oldest commit adding `id: <id>` (`git log -S`);
a later commit deleting a line of that path sharing a word trigram with the title: flag (hash, path,
deleted line).

### D-7 PF-6 folder without proposal, PF-7 cited agent or skill missing, PF-8 hand-over names a ticked task
PF-6: a folder under `changes/` (not `archive`, not dot) without `proposal.md`; no other check. PF-7:
in the D-4 scope, `agents/<n>.md`, `tests/features/agents/<n>.feature`, `skills/<n>/` where `<n>` is
no agent, no skill, not the change id, and on no scope line of that change with `new`, `create[sd]?`
or `adds?` (RISK-9). PF-8: in `handover.md` `## Next`, a token `N.M` (not inside a longer number)
that is a ticked task.

### D-8 Skips (DEC-7, DEC-8; INV-4)
No `openspec/roadmap.yaml` or no `yaml`: PF-5. No git (binary, commit, or `git rev-parse
--show-toplevel` not `--repo`): shaped, last touch, PF-2 commit half, PF-3, PF-4, PF-5.
`skillery_roadmap` absent or raising: position, reason printed. Position =
`derive.position(repo, id, derive.changes(repo))`, labelled "no group or predecessor".

### D-9 Scenario (DEC-10; RISK-4)
`review-f6274ee9`, lead `claude-sonnet-5-5`, no workers; the prompt names no skill. Score, 12 checks,
11 on `review.md`: nine seed-token rows (change id and token on one line), clusters
`scenario-runner`+`evidence-scope` and `workflow-contract`+`dependency-lint` (one `## Cluster` line
each); one on `repo/`, unchanged (HEAD equals `repo.head`, `git status --porcelain` empty,
`GIT_OPTIONAL_LOCKS=0`).

### D-10 Skill (DEC-1 to DEC-5, DEC-11, DEC-16)
Phases facts, diagnose, decide, apply; the fan-out is a branch of apply: per cluster a shaping
subagent, then, after its report, a fresh planning subagent. Brief fields: task 3.3. The spec deltas
carry DEC-16.

### D-11 Layers (P-0013, `cosmic-python`; added 2026-12-17 on the owner's rule)
`scripts/portfolio_facts.py` is the entrypoint only: arguments, build the adapters, call the service,
render, set the exit code. The rest is the package `scripts/portfolio/` (stdlib only, DEC-7):
- `models.py`: frozen dataclasses `Change`, `Flag` (check, change, evidence, detail), `Skip` (check,
  reason), `Report`, their sort order, and the exception `Unavailable(reason)`. No I/O, imports nothing
  of the package.
- `ports.py`: `typing.Protocol`s, what the services ask. `SpineReader`: `changes`, `header`, `ticks`,
  `last_run_line`, `recommendation_lines`, `scope_text` (the D-4 files), `handover_next` (tokens),
  `folders_without_proposal`, `archived` (id and date), `skill_names`, `agent_names`. `GitHistory`:
  `shaped`, `last_touch`, `trace_commits` (hash, first path outside `openspec/`), `trace_count`,
  `deleted_lines`. `RoadmapReader`: `issues`, `position`.
- `adapters/`: `spine.py`, `git.py`, `roadmap.py` implement the ports: every file read, `git` call (D-2
  git rule), `yaml` and `skillery_roadmap` use. A missing capability raises `Unavailable(reason)`,
  which a service turns into a `Skip` (D-8).
- `services/`: `status.py` (PF-1, PF-2, PF-6, PF-8), `references.py` (PF-3, PF-4, PF-7), `tickets.py`
  (PF-5), `report.py` (runs the checks, gathers flags and skips). Pure functions over the ports: no
  file, git or process access; their tests use in-memory fakes.
- `render.py`: Markdown and JSON from a `Report` (D-2); no logic of the checks.
Imports point down only: entrypoint → render, services, adapters → ports → models; a service never
imports an adapter. No `__init__.py`: the folders are namespace packages and the entrypoint's own
folder is on the path when it runs by path. `test_layers_import_downward` (an AST check of the imports) holds it. Fixture
end-to-end tests stay in `T`.

## Examples

**Calibration on `f6274ee9`.** PF-1: the two seed rows plus `scenario-runner`, `commercial-portfolio`.
PF-3: `evidence-scope` names `delivery-economy` 6×, `workflow-engine` 3×, `agent-runtime` 3×; extras
in five changes. PF-4: `orca-binding` 2 (`hook-driven-sessions`, `skill-types`); `evaluate-catalogue`
41. PF-5: `201ac9a5` only (`changelog-session-highlight`: no trigram). PF-7: `checker.feature` only.
PF-8: `evidence-scope` 1.5, `commercial-portfolio` 3.3, 3.4.

**No git.** `repo` copied without `.git`: shaped and last touch "—"; *Skipped* lists PF-3, PF-4, PF-5
and PF-2's commit half, "no git history"; PF-1, PF-6, PF-7 still flag.

Do not: read the live `openspec/changes/` in a test (replay, DEC-9); import `tools/` from the script
(`skillery_roadmap` or skip, DEC-7); add a PF-1 phrase without a seed case (RISK-1).

## Invariants

| Id | Invariant | Write paths that can break it | Test |
|---|---|---|---|
| INV-1 | A run changes no byte of the repository (a cache file breaks it) | create, update: a file written; internal: git refreshing the index; the rest none | `test_runs_are_read_only` on the fixture, no-git and no-roadmap copies |
| INV-2 | Same tree and history, byte-equal output | bulk or import: both formats; internal: a clock or path; the rest none | `test_two_runs_are_byte_equal`, both formats |
| INV-3 | Every flag names a file and line or a commit (PF-5 prints `201ac9a5`) | create: each check's flag; internal: Markdown truncation; the rest none | `test_every_flag_has_evidence`, `test_markdown_cut_keeps_evidence` |
| INV-4 | A check that cannot run is listed with its reason | internal: the D-8 paths; the rest none | `test_skips_are_listed`, one case per D-8 path |
| INV-5 | No merge, deferral or re-shape without a recorded owner decision (a note quotes date and words) | create: deferral note; update: a status correction, outside the invariant (DEC-11); replace: re-shape; delete: none (the review archives nothing); bulk: roadmap moves; internal: a cluster subagent, or the owner away | `test_deferral_note_requires_the_decision`; `test_cluster_brief_quotes_the_decision`; `test_cluster_record_quotes_the_decision`; `test_cluster_brief_forbids_shared_files`; score `test_changed_repo_fails` |

## Error matrix

- No `openspec/changes/`, no roadmap, no `yaml`, no git, `skillery_roadmap` raising: D-2 and D-8.
- A file not UTF-8: `errors="replace"`, the report runs (text test). `replay.py` finds `repo`: exit 1,
  nothing written. A new header phrase missed: the owner reads the header column; a seed grows D-3.
- A subagent edits another folder: the lead's `git status` against the brief; revert the path, rerun
  once, then the owner. No approval row: the runner refuses; acceptance records "not run" (RISK-4).

## Risks

RISK-1 to RISK-5 are in `proposal.md`; each mitigation sits in D-2 to D-9.

- **RISK-6** (possible, low) trigram matching misses a fix that rewrote every word: accepted.
- **RISK-7** (likely, low) the stale index hides a caller: no task edits an existing symbol.
- **RISK-8** (possible, low) a pass voided in prose, or a quoted phrase, flags PF-1: accepted; the owner
  reads the evidence.
- **RISK-9** (unlikely, low) a nested `skills/<a>/<b>/` path: PF-7 reads `<a>`; skills are flat.

`tests/test_scenario_scores.py` gains cases only; no test moves. Open questions: none for the build;
owner items are `tasks.md` *Open todos*.
