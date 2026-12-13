# Seed: delivery-economy ("Faster, cheaper delivery")

**Secondary input, never groomed.** Seeded 2026-12-11 from the lead's three proposed stages and
the open issues below (read in full with `gh issue view <n> --comments`, 2026-12-11). The EPIC
(`proposal.md`) is the primary truth and supersedes this file.

## Intent (the lead's direction)

Delivery by `epic-delivery` costs too much wall time and too many reviewer runs. Three clusters:

1. **Test control for parallel sessions** (#360 umbrella): #363 project-setup templates (queued
   parallel lanes, `test-seed`, testmon `test-changed`); #366 lead seeds at stage start and
   builder briefs carry the test guards; #367 hook denying `tail --pid` / `timeout` waits and
   heavy lanes in builder sessions; #411 test-suite-care mapper batch too big for one subagent;
   #434 `phase_times` keeps only the last pytest session.
2. **Review set**: #391 review set from evidence; #392 Criticals in full, cap the rest, floor
   items to one follow-up issue; #424 L2 flags a repeated test; #385 owner decision (fix
   findings below Critical in the same EPIC).
3. **CI and merge policy per repository**: #451 repository chooses merge on green CI or on local
   gates; #407 watch-and-merge can merge before CI runs; #395 CI on the head as the full run (its
   open question "how a project declares its CI runs every lane" is the #451 setting); #412
   escalation in an unattended session.

Ordering: after `agent-runtime` (shaped in parallel), which brings a machine-readable inventory
per role (tools, model, effort), hook enforcement for subagents, and retires the navigator mod.

## Facts from the issues (sources)

- **#360** (traces, 2026-11-22..25): 4-5 sessions at once, `pytest -n auto` each, load 23-50 on
  20 cores; `make check-all` 38 min vs 13 idle; builders' "narrow" gate was the full fast lane in
  8 of 9 PRs; two builders spent ~2.5 h in `timeout 590 tail --pid=... -f /dev/null` waits.
  Mechanism proven in rdf-persistence (`tests/queue.py`, `testmon_data.py`, `changed.py`,
  Makefile); measured 38 -> 6-8 min full lanes, builder gate 36 % of the suite. Comment 2: the
  same rule learned in two repos (run a seed only where builders will use it; a seed pass is the
  unit/feature result; one `make check-all` per stage); asks `test-strategy` and `epic-delivery`
  to state it.
- **#363**: tooling stays in `rdf_persistence.testkit` (#362 decided); template pins
  `rdf-persistence>=0.16.0`. Open: a scaffold without rdf-persistence either keeps serial lanes or
  takes it as a test-only dependency. `test-strategy` gate ladder and `project-setup`
  `testing-setup.md` already exist (#401).
- **#366**: stage-start step (reindex, background `make test-seed`, briefs); guards line in the
  brief (builders never run `test-fast|test|check-all|test-seed|pytest --testmon`, wait for the
  notice, only the lead runs `uv sync`/`make generate`); T1 re-brief rule until the hook exists.
- **#367**: part 1 (deny `tail --pid`, `tail -f | grep -m1`, `timeout` around a wait, every
  session) depends on nothing; part 2 (deny heavy lanes and `uv sync` in builder sessions) needs
  role and gate definitions. Today `mods/no-poll-loops` catches sleep loops only.
- **#411**: a ~400-test chunk does not fit one mapper; at ~130 tests 7 of 9 mappers hit the 8192
  output limit writing the whole CSV in one Write; fix is batch size ~100-150 and rows in parts of
  at most ~40. `scenario-map.md` says 300-500 per mapper today.
- **#434**: `phase_times.py` opens its out file with `"w"` per session; a multi-session `make
  test` keeps only the last.
- **#391**: counted over 42 merged PRs: L2+L3 per stage 34 runs, 27 % accepted; at epic end L3
  0.4 accepted per run, L1 overlaps the adversarial tester, L4/L5 mostly lint-able. Proposes
  per-stage L2+L3, epic end `[[L2],[L3,L4,L5],[L1 on a security surface]]`, skip catalogue entries
  static checks enforce, accept L2+L3 in the reviewer's contract. Comment: PR #416 (reviewer
  accepts lenses an active project rule names) covers the general mechanism; default sets left to
  #391. Comment: the per-EPIC import-contract L3 judgement left `harden-checks-and-tests`
  (its D-57, DEC-17) and is this EPIC's to decide.
- **#392**: 92 % of 147 findings went under the floor in five epic-end reviews; proposes Criticals
  in full, at most five Warnings per lens, no Suggestions, Critical calibration examples per lens,
  floor items in one follow-up issue (one count line in the PR body), result line unchanged.
- **#424**: L2 rates a test repeating an equivalence class or lower tier as a Warning (testing
  checklist rules 18, 19, 22); handed here with the L1 line for `AP-SPARQL-FROM-STRINGS` (D-51,
  D-61) and #391 item 2. Tension with #392: a Warning that the cap drops.
- **#385**: owner decision pending; (a) named developer option to fix everything below Critical
  in the same EPIC, or (b) keep it a repository override.
- **#451**: `SKILL.md` *Authority* says "merge only on green CI" for every repository (with a
  carve-out for a grant naming a green full-gates run, `stage-loop.md` step 6); a repository
  whose Actions cannot run forced two owner stops. Wants the repository to set it, default green
  CI, merge report says CI did not run.
- **#407**: `gh pr checks` can list only a third-party check while the repository's own workflow
  runs are queued; the watch returns at once and the guard passes. Fix: watch the head commit's
  runs (`gh run list --commit`, `gh run watch --exit-status`), require at least one run.
- **#395**: deferred by `epic-delivery-test-gates` DEC-11; risk rated medium; decide how a
  project declares its CI runs every lane and what happens when it does not.
- **#412**: a PLAN-level escalation reached mid-stage with nobody present; skill is silent; wants
  a default under a merge grant: stop and hand over the question, or proceed on a recorded,
  cheaply undoable decision.

## Repo state read

- `skills/epic-delivery/references/stage-loop.md`: floor (step 4), T1/T3, `fixer_max_red_runs`
  and "the navigator warns" (lines 106-113), merge step 6 with watch-and-merge and the
  full-gates grant variant (`--admin`).
- `skills/epic-delivery/assets/workflows/epic-delivery.workflow.json`: `reviews` per appetite;
  MEDIUM and LARGE run `[[L1,L2],[L3,L4,L5]]`.
- `skills/project-setup/assets/templates/root/Makefile.tmpl`: serial lanes, folder-rule
  `test-changed`, no `test-seed`.
- `skills/test-suite-care/scripts/phase_times.py` (opens out file `"w"`),
  `references/scenario-map.md` (chunk of 300 to 500).
- `mods/no-poll-loops`, `hooks.yaml`.
- Archived and built on: `2026-11-29-epic-delivery-test-gates` (DEC-1 covers #390 except item 7
  and #393; #366 was deliberately left; DEC-10 gates run in the background; DEC-11 T3 stays),
  `2026-12-05-harden-checks-and-tests` (DEC-17: no edit to `meaningfy-code-review`; #424 and the
  L3 judgement handed on). Active changes (`commercial-portfolio`, `evaluate-catalogue`,
  `example-spine-roundtrip`, `generic-task-test-profiles`, `orchestrate-external-skills`) do not
  touch these files as far as read; `agent-runtime` is not yet in `openspec/changes/`.
