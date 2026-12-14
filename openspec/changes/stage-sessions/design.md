> Derives from: EPIC `stage-sessions` (`proposal.md`, DEC-1 to DEC-14).

## Context

Delivery today runs one session per EPIC: `epic-delivery` *Sessions* offers `/compact` after a stage
merge and goes on; the navigator's `hygiene.offer` treats a merge with an unticked task as a
compaction (DD-44); `merge-ready.sh local-gates` already merges on a pasted result but still refuses
on a red check (line 36); the lead spot-checks code and runs `impact` twice per stage. The workflow
JSON already holds the small-stage limit (`small_stage.max_added_lines: 150`), and Skillery has no
secret scan in CI or `make validate`. GitNexus impact (index 285 commits behind, so indicative):
`offer` LOW (1 direct caller), `thresholdsFrom` LOW (2 direct). All other tasks edit text, data or
scripts. Tests: `tests/test_merge_ready.py` and the merge-policy feature move; the mod tests run in `make mods`.

## Goals / Non-Goals

**Goals:** the five outcomes of the EPIC's solution outline, in three stages, with every check
quiet and every merge guard kept.
**Non-Goals:** the EPIC's no-gos; the navigator's phase model; budgets; a secret scanner for Skillery.

## Decisions

- **D-1 One wrapper prints the verdict (DEC-11).** `skills/epic-delivery/scripts/quiet-gate.sh <log>
  <cmd...>` runs the command, writes everything to `<log>` and prints `PASS|FAIL <cmd> @<sha7> log:<log>`
  plus, on FAIL, at most 20 failure lines (`grep -a` over `FAILED|FAIL|Error|panic|Traceback|not ok|assert`,
  first matches first; when nothing matches, the last 20 lines of the log). Exit code mirrors the
  command; a run past `QUIET_GATE_TIMEOUT` (default 1800 s) is `FAIL ... timeout`. A dirty tree makes
  the sha `@<sha7>+dirty`, which no merge accepts. stdout and stderr together stay within 25 lines.
  Logs go to `.gates/`, added to `.gitignore` here and in the project-setup template. Projects call it
  from their targets; `make validate-quiet` does so here. Rejected: a log-reading subagent.
- **D-2 Local-gates merge ignores CI state (DEC-4).** In `merge-ready.sh local-gates` the red-check
  loop is replaced by one stderr line `ci: green|red|pending|none (advisory)`; the file guard and the
  review check stay (INV-1). `<gate-sha>` must be 7 to 40 hex characters with no `+dirty`, and `<id>`
  must match `^[a-z0-9-]+$`; anything else, a missing verdict or a gate commit not in the local history
  (a rebase) is a named refusal, never a usage error. The `ci` mode is unchanged. The default mode is
  `local-gates`, read by the lead in Prepare; a repository says `merge-on: ci` to opt out. If the
  merge is refused for branch protection, the lead stops and reports it (OQ-3).
- **D-3 The fresh offer is data (DEC-2).** `session-thresholds.json` gains `fresh_offer_at:
  {"any": ["pr-merged","phase-left"]}`. `thresholdsFrom` validates it (optional); `offer` returns
  `fresh` at those events with no token floor. `pr-merged` counts only when a change is open with an
  unticked task (a stage merge inside an open EPIC; the last stage and any other merge keep today's
  rule). `phase-left` counts only when `cleanTree` holds (work committed). Rejected: a hard-coded
  event, and an event-order input. One offer per boundary: a merge followed by archive offers once.
- **D-4 A stage ends the turn (DEC-1).** After the merge command the lead writes one line, "stage n
  merged; start a fresh session: <Prompt>", and ends the turn; it starts no next Prepare. The hand-over
  template's Prompt already names the model. Rejected: auto-spawning the next session (Orca, no-go).
- **D-5 Nightly run is idempotent (DEC-12).** `validate.yml` gains `schedule: cron "0 3 * * *"` and a
  job `nightly-issue` (`needs: [validate, validate-spine]`, `if: failure() && github.event_name ==
  'schedule'`, job-level `permissions: issues: write`) that comments on the open issue
  (`gh issue list --state open --label nightly`) titled `nightly validate red` or creates it with that
  label. A rerun adds a comment, not a second issue. "Clean" means what the `validate` job covers: the
  reasoning-engine and LinkML tests still run only locally (RISK-1).
- **D-6 The lead reads reports and `--stat` (DEC-3).** The spot-check and the light-chore path are
  removed; every finding is a fixer brief (one fixer per stage). The lead's gate output is the verdict
  line only.
- **D-7 The verifier replaces the checker's full read (DEC-8).** `stage-check` becomes the verifier's
  procedure: it reads the fix diff, the accepted findings and the brief items only, and ends in the
  existing result line, which keeps `role=checker`. In stage 2 the existing `checker` agent runs it;
  stage 3 renames the agent and the inventory row. The workflow role `checker` stays: `dispatch.ts`
  and `workflow.ts` hard-code it, and the no-gos exclude a schema change. Stage 3 changes only data:
  `roles.checker.describe` also matches `verifier`, and `matrix.checker` becomes `verifier`.
- **D-8 Traceability moves into the correctness lens (DEC-8).** `meaningfy-code-review`'s correctness
  region adds one check: each brief item, `DEC-` and spec scenario of the stage has a change and a test.
  Lens content otherwise unchanged. Below MEDIUM nothing changes.
- **D-9 Bundling reuses the small-stage count (DEC-5).** `tasks.md` marks a small task with a trailing
  `· small <n>`, `n` its estimated added lines outside tests and docs. Delivery sends consecutive marked
  tasks of a stage to one builder while the sum of `n` stays within `small_stage.max_added_lines`; the
  riskiest and any unmarked task keep their own builder.
- **D-10 Stage size is a planning rule (DEC-13).** Two adjacent stages merge only when their combined
  added lines stay within the small-stage limit and neither holds the riskiest task, so a merged stage
  is itself a small stage and never grows a session. Reuses the existing number; no new key.
- **D-11 The tester maps invariants to tests (DEC-9).** For each `INV-` the tester names the proving
  test in the feature file or writes one; no distil-and-delete pass.
- **D-12 Opponent roles (DEC-7).** Role rows `attacker` (`plan-attacker`: Read, Grep, Glob),
  `gate-reader` (`gate-runner`: Read, Grep, Glob, Skill) and `verifier` (renamed `checker`: Read, Grep,
  Glob, Bash), all Sonnet, `spawn: named`. They replace the roles `attack` and `gate-run-1` that
  `subagent-dispatch` puts on the large model (DEC-7 declares Sonnet); the delta says so.
- **D-13 Tools follow the audit (DEC-10).** Agents drop the MCP tools the role-inventory audit shows
  unused; `team-lead` loads `epic-delivery` only and drops GitNexus and Serena (no `impact` in
  delivery, DEC-6). No tool is dropped without audit evidence in the task's report.
- **D-14 The proposal's two details corrected.** No new `session-thresholds.json` key for the small
  stage (it exists in the workflow JSON); no secret scan to move for Skillery. The proposal's generic
  secret-scan lines stand for client repositories and are read with this correction.
- **D-15 Two gaps the deltas exposed.** (a) A stage whose review is skipped (small stage) has no
  correctness lens to carry traceability, so the verifier also reads that stage's diff. (b) Delivery
  runs neither `impact` nor `detect_changes` (the lead has no GitNexus tool, D-13); the reviewers see
  the diff. The `AGENTS.md` rule for a session without a lead stays.

## Algorithm / approach

One stage, new shape: Prepare (read PLAN, merge policy) → builders (bundled if small) → full gates once
through `quiet-gate.sh` into `.gates/<stage>.log` → PR → review set → one fixer → gates again only if
the fix changed code → verifier → hand-over note → `merge-ready.sh local-gates <pr> <gate-sha> <id>` →
merge → one-line fresh-session advice → end turn. Every step is safe to retry: `quiet-gate.sh`
overwrites its log; `merge-ready.sh` only reads; the nightly job comments on one issue.

**Example 1, a clean stage.** Gates run once: `PASS make validate @a1b2c3d log:.gates/s1.log`. The
note is committed; `merge-ready.sh` sees only the note differ, prints `ci: pending (advisory)` and the
head sha; the lead merges and ends the turn.

**Example 2, a huge failure.** 40,000 lines, two failures: the context gets the `FAIL` verdict line
and two `FAILED` lines, never the log (INV-4).

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Compact at a stage merge | End the turn and start fresh from `handover.md` | Compaction re-reads the whole context (DEC-1) |
| Let the lead read code or a gate log | Read the report, `--stat` and the verdict line | The costliest context on the costliest work (DEC-3) |
| Spawn a subagent to read logs | Print verdict plus failures from the wrapper | A spawn costs more than the summary (DEC-11) |
| Re-run the full gates after a doc-only note | Run them again only if the fix changed code | One run per head commit is the evidence (DEC-4) |
| Block a merge on any CI state | Report `ci:` in the PR body, follow up on red | CI is advisory (DEC-4) |
| Bundle a risky task with small ones | Give the riskiest task its own builder | One failure must not poison the bundle (DEC-5) |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Under local-gates the merge refuses when any file other than the stage's `handover.md` differs between the gated commit and the head | Holds: only the note differs, merge. Breaks: a code edit after the gates merges | create: new commit after gates; update: amend; replace: force-push; delete: file removed; bulk: rebase; internal: the pathspec exclude | `test_merge_ready.py`: property over changed-file sets, refuse iff a file other than the note differs |
| INV-2 | A stage merges only on a green full-gates verdict that names the head commit or a commit differing from it only in the note | Holds: verdict `@e4f5a6b` on head. Breaks: merge on `@a1b2c3d` after a fix | create: verdict pasted; update: PR body edited; replace: force-push; delete: verdict removed (refuse); bulk: none; internal: `quiet-gate.sh` sha | one `test_merge_ready.py` example per path; the internal path's example is `test_quiet_gate.py` (the verdict line holds the head sha) |
| INV-3 | A fresh session given `handover.md` and the PLAN reaches the next brief with no question about the previous stage | Holds: `Next` names an existing task id. Breaks: a decision only in the old session | create: the lead writes it; update: edits; replace: re-commit as last; delete: removed; bulk: none; internal: template | one property in `test_handover.py` over every note the template and the lead produce, whether created, edited, re-committed as last, or removed (a removed note makes the fresh session refuse and name it): five headings in order, `Next` names a task in `tasks.md`, `Prompt` names the change folder, each `D-n` of the note exists in `design.md`; the last stage's acceptance demo is the behavioural check |
| INV-4 | Every wrapped gate prints at most 25 lines (stdout and stderr together) to its caller whatever the command printed | Holds: 40,000 lines in, 23 out. Breaks: the wrapper echoes the log | create: a run; update: rerun overwrites the log; replace: none; delete: log missing, verdict still prints; bulk: output of any size; internal: project targets calling the wrapper | `test_quiet_gate.py`: property over generated outputs, `len(stdout) <= 25` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Code changed after the gates | `merge-ready.sh` file guard | Refuse; run the full gates again (INV-1) |
| Wrapped command not found or killed | `quiet-gate.sh` exit code not 0 and no verdict | Verdict `FAIL <cmd>` with the shell error line; log kept |
| Review missing on the PR | `reviewDecision` not empty or APPROVED | Refuse; ask for the review (unchanged) |
| Nightly job reruns after a red day | `gh issue list` finds the open issue | Comment on it; open no second issue |
| A fresh session lacks a decision | Fixture test fails on `Next` or `Prompt` | Fix the template or note; no decision lives only in a session |
| Gate commit rebased away, malformed or `+dirty`, or no verdict | `merge-ready.sh` argument and `git cat-file` check | Refuse naming the reason; run the full gates again |
| Failing run prints no keyword, or binary bytes | Zero matched lines, or `grep -a` | Last 20 lines of the log; never "binary file matches" |
| A command never exits | `QUIET_GATE_TIMEOUT` | `FAIL <cmd> timeout`, log kept |
| Log committed by accident | `.gates/` ignored; INV-1 guard would also trip | Fix `.gitignore`; no log in a PR |
| Branch protection refuses `--admin` | `gh pr merge` exits non-zero | Stop, report, ask the owner (OQ-3) |
| Fresh offer at a non-stage merge or a dirty phase exit | `openUnticked` false or `cleanTree` false | No offer; today's rule applies |
| Two merge-policy places disagree | The lead's Prepare read | Use `ci`, report both places (spec, unchanged) |
| The stage is over the small limit | Numstat count above `max_added_lines` | Split the bundle at planning or give the task its own builder |

## Risks / Trade-offs

- **RISK-1 Environment drift** (medium likelihood, a broken `develop` for a day) → DEC-12's nightly run.
- **RISK-2 Start-up cost of tiny stages** (medium, tokens) → D-10; re-measure after stage 1.
- **RISK-3 The EPIC changes the rules it is delivered under** (certain, confusion) → stage 1 under
  the old rules with a fresh session forced by hand; own rules from stage 2.
- **RISK-4 Bundled builder drifts** (low, a rework) → the small-stage cap and one report section each.
- **RISK-5 Branch protection blocks `--admin`** (medium on client repositories, every merge fails after
  stage 1) → the lead stops and reports on the first refusal; the owner allows it (OQ-3).
- **RISK-6 The stage-3 rename misses a name** (low, a false "second check missing" warning) → the
  workflow role `checker` stays; only data and the agent change, and task 3.5 tests the dispatch match.

## Open Questions

- **OQ-1 closed (owner, planning round, took the recommendation):** DEC-11's verbose-output check is
  carried by the `quiet-tools` mod (task 1.3); the navigator part is dropped, because the navigator
  sees only hook events and `quiet-tools` already warns on `-v` runs. RISK-1 to RISK-6 are accepted;
  the merge policy for this repository stays `local-gates` (P-0009).
- **OQ-2** Re-measure one week after stage 1 merges (owner, with `token_anatomy.py`).
- **OQ-3** Branch protection must allow the owner's `--admin` merge (owner action, not code).

## Delivery decisions

Stage 1, under the rules in force before this EPIC (RISK-3). Undo in brackets.

- **D-16** `local-gates` merge without CI (P-0009, overrides #415). [`ci`]
- **D-17** `quiet-tools` ignores piped gate runs. [drop the exemption]
- **D-18** An unreadable CI state merges as `ci: none`. [refuse]
- **D-19** Beyond task lists: `subagent-reports.md` (1.6), Makefile `validate-quiet` (1.16). [revert]
- **D-20** `stage-loop.md` default and the docs merge command follow the skill.
- **D-21** The nightly issue holds the run URL, not a verdict line. [extract it]
- **D-22** Two navigator test fixtures drop `fresh_offer_at`. [restore, rewrite five tests]
- **D-23** `risk=recorded` (RISK-3): three single reviews. **D-24** No stage-start impact.
- **D-25** Fixed as Critical: the repeated fresh offer, `SKILL.md` and briefs text against D-2 and
  D-6, INV-4 on a newline, the exit 137 timeout, a `handover.md` directory passing INV-1.
- **D-26** Under the floor: the other 18 findings, in follow-up issues; D-2's trust model stands.

Stage 2, under the new rules. No risk, no security surface, no tester. Undo in brackets.

- **D-27** 2.14 deferred: readers index `reviews[appetite]`, so one entry needs a schema change
  (a no-go; none moved). [follow-up adds `same_as`]
- **D-28** Beyond the list: `SKILL.md` team sentence (2.5); distil test, `test-suite-care` line,
  distillation scenarios (D-11). [revert]
- **D-29** The code-index run went with `impact` (2.4). [restore]
- **D-30** Planner scenarios sit in `agents/epic-planner.feature`.
- **D-31** Verifier: 3 stale lines (`SKILL.md` x2, `stage-loop.md`), fixed once. [revert]

Stage 3, under the new rules. Last build stage: the epic-end review set. Undo in brackets.

- **D-32** `risk=recorded`: RISK-6 names the stage (the rename); the five single lenses run, the
  mitigation is task 3.5's dispatch-match test. [none]
- **D-33** Beyond the list: `UC-W18` `served_by` and the `skill-orchestration` building row name
  `verifier`, `plan-attacker`, `gate-runner` (lint). [revert]
- **D-34** Beyond the list: `tests/fixtures/role-lookup.json` rows for the three agents. [revert]
- **D-35** 3.11 drops Serena from `code-reviewer` (audit: 0 calls in 177 runs); the spec's "reviewers
  keep the Serena read tools" is read as a ceiling. `role-inventory.json` `reviewer-single` and the
  activity rows follow; four rows hold `agents: []`. 3.8 and 3.10 found no further evidence: nothing
  else dropped (ast-grep has no audit column). [restore the tools and rows]
- **D-36** `epic-planning` `SKILL.md` follows `agents/epic-planner.md` (shaping ends at
  `proposal.md`, a fresh session plans). The living `epic-shape` spec still says the old order:
  a follow-up, under the floor. [revert]
- **D-37** `roles.checker.agents` also lists `verifier` in the workflow JSON, because `roleOf`
  matches the agent name only against `agents` (no TypeScript change). [revert]
- **D-38** Tasks 3.1 to 3.4 share one commit (they are lint-coupled and share `bundles.yaml`).
