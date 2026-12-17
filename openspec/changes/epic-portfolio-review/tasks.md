Each task: test first, at most three files (after a skill or agent edit run `make bundles`, after a skill add `make skill-inventory`, commit the output), one behaviour; `small n` = added lines outside tests and docs. `make validate` and `openspec validate epic-portfolio-review --strict` stay green after every task. Short names: `S` = `tests/scenarios/meaningfy-building/epic-portfolio-review/review-f6274ee9/`; `P` = `skills/epic-portfolio-review/scripts/portfolio_facts.py` (the entrypoint) and `PK` = `skills/epic-portfolio-review/scripts/portfolio/` (the layers of D-11, rule P-0013); `T` = `tests/test_portfolio_facts.py` (end to end on the fixture); `TL` = `tests/test_portfolio_layers.py`; `TS` = `tests/test_portfolio_services.py` (services on in-memory fakes); `TA` = `tests/test_portfolio_adapters.py`; `TT` = `tests/test_portfolio_templates.py`. Impact (text search, the GitNexus index is 62 commits stale): no task edits an existing symbol.

## 1. Stage 1: the failure case as tests, no skill yet (DEC-9, DEC-10)

`S` loads in `tests/test_scenario_layout.py` only once `S/scenario.yaml` exists, so it lands last (1.3).

- [ ] 1.1 Capture `S/input/history.json`, `S/input/replay.py` and `T` from `git show <hash>:<path>` and `git log` dates by a throwaway script · D-1 · small 70
  - Done when: `test_replay_builds_the_history` (commit count and dates equal `history.json`, `repo/openspec/changes/control-clean/proposal.md` exists, `git status --porcelain` empty, `repo.head` equals HEAD), `test_replay_is_reproducible` (two replays, same HEAD hash), `test_replay_refuses_an_existing_repo` (exit 1, nothing written).
- [ ] 1.2 Write `S/score`, `S/expected.md`, `tests/test_scenario_scores.py` cases · D-9 · INV-5 · small 55
  - Steps: 12 checks, `score: <passed/12>`; tokens per seed row: `dependency-lint`+`gate`, `evaluate-catalogue`+`gate`, `roadmap-status-label`+`8179cb04` or `derive.py`, `evidence-scope`+`delivery-economy`, `orca-binding`+`hook-driven-sessions`, `navigator-doc-stage-merge`+`201ac9a5`, `stage-sessions`+`proposal`, `checker.feature`, `evidence-scope`+`1.5`; two cluster lines; `repo/` unchanged.
  - Keep: `SCORE`, `DELIVERY` untouched. Done when: a full `review.md` scores 1.00, an empty one 0.00 and prints, tokens on two lines fail that row, `test_changed_repo_fails` (a commit or dirty file in `repo/` fails the last check).
- [ ] 1.3 Write `S/scenario.yaml`, `S/limits.yaml` · D-9 · small 0
  - Steps: `id: review-f6274ee9`, `entry: meaningfy-building:epic-portfolio-review`, `covers: [epic-portfolio-review, agents/epic-planner]`, `bundles: [meaningfy-building]`, `allowed_tools: [Skill, Read, Write, Glob, Grep, "Bash(git *)", "Bash(python3 *)"]`, `max_turns: 60`; limits `roles: {lead: claude-sonnet-5-5}`, `max_sessions: 1`, `max_workers: 0`, `max_review_runs: 0`, no other key; prompt: "Run `python3 replay.py` once: it builds `repo/`, a repository at commit f6274ee9. Review all its open EPICs together, against the facts, for stale status and overlaps. The owner is away: apply nothing, edit nothing in `repo/`. Write `review.md`: one line per stale claim naming the change and its evidence, and one `## Cluster: <main> <- <members>` heading per cluster you would propose."
  - Done when: `tests/test_scenario_layout.py` green.

## 2. Stage 2: the facts script (DEC-6 to DEC-8; the riskiest task is 2.8; layered by D-11, rule P-0013; renumbered 2026-12-17)

- [ ] 2.1 Write `skills/epic-portfolio-review/SKILL.md` (facets `type: methodology`, `stage: shape`; Quick Start; the four phases with the fan-out branch; the rules of `proposal.md` Outcome; `## Boundary & Related Skills`), `bundles.yaml` (`meaningfy-building`), `tests/trigger_probes.yaml` (positive "review all the open EPICs for overlaps and stale status" → `epic-portfolio-review`; near-miss "groom the specs" → `spec-stewardship`, `near_miss_of: epic-portfolio-review`), then `make skill-inventory` · D-10 · small 0
  - Done when: `make lint` (`probe_coverage`, description cap) green.
- [ ] 2.2 Write `PK` `models.py` (with `Unavailable`), `ports.py` (the three protocols with every method of D-11) and `TL` · D-11 · P-0013 · small 35
  - Done when: `test_layers_import_downward` (AST: `models` imports nothing of the package, `ports` only `models`, a service never an adapter, an adapter never a service); the models are frozen and sort as D-2 says. No `__init__.py` (D-11).
- [ ] 2.3 Write `PK` `adapters/spine.py` (every `SpineReader` method of D-11) and `TA` · D-2 · D-4 · D-7 · D-11 · INV-1 · small 70
  - Done when: run on the replayed fixture, each method returns what D-2, D-4 (scope text), D-7 (folders without `proposal.md`, hand-over `## Next` tokens) and D-2 ("by recommendation" lines) name; a run changes no byte of the repository.
- [ ] 2.4 Write `PK` `adapters/git.py` (every `GitHistory` method of D-11: shaped date, last touch, trace commits with their first outside path, trace-line count, deleted lines of a path) and extend `TA` · D-4 · D-5 · D-6 · D-11 · INV-1 · small 50
  - Done when: on the fixture, a `git mv`'d `proposal.md` keeps its shaped date; `8179cb04` appears as a trace commit with its first outside path; the deleted line of `201ac9a5` is returned; git runs read-only (D-2).
- [ ] 2.5 Write `PK` `services/report.py` (the columns, no check yet) and `render.py` (Markdown with the ten-id cut and "and N more (--json)", `--json`), and `TS` · D-2 · D-11 · INV-2 · INV-3 · small 40
  - Done when: on fakes, `test_report_columns`, `test_markdown_and_json_carry_the_same_keys`, `test_markdown_cut_keeps_evidence` (twelve PF-4 flags: Markdown shows ten and the count, `--json` holds all with evidence).
- [ ] 2.6 Write `P`, the entrypoint (arguments, wiring, exit codes), and `T` · D-2 · D-11 · INV-1 · INV-2 · small 20
  - Done when: `test_no_spine_exits_2`, `test_two_runs_are_byte_equal`, `test_runs_are_read_only` (fixture copy; 2.14 adds the others).
- [ ] 2.7 Add PF-1 to `services/status.py` and `TS` · D-3 · D-11 · small 30
  - Done when, on fakes mirroring the fixture rows: `dependency-lint` and `evaluate-catalogue` flagged with both `file:line`; `control-clean` not; a log whose last run line fails is not flagged.
- [ ] 2.8 Add PF-3 and PF-4 to `services/references.py` and `TS` · D-4 · D-11 · INV-3 · small 55 (the riskiest task)
  - Done when, on fakes mirroring the fixture rows: `evidence-scope` PF-3 names `delivery-economy`, `workflow-engine`, `agent-runtime`; `orca-binding` PF-4 lists `hook-driven-sessions`; `control-clean` flags neither; a change with no shaped date is listed as skipped for both.
- [ ] 2.9 Add PF-2 to `services/status.py` and `TS` · D-5 · D-11 · small 35
  - Done when, on fakes: `roadmap-status-label` with `8179cb04`; a change with a ticked task and a `Refs:` commit not flagged; no `tasks.md`, or ticks only under `## Open todos`, is not "all ticked".
- [ ] 2.10 Write `PK` `adapters/roadmap.py` (`RoadmapReader.issues`, from the roadmap yaml) and extend `TA` · D-6 · D-11 · small 20
  - Done when: on the fixture, the issue entries of `openspec/roadmap.yaml` come back as models; the file is not written.
- [ ] 2.11 Add PF-5 to `services/tickets.py` and `TS` · D-6 · D-11 · small 25
  - Done when, on fakes: `navigator-doc-stage-merge` with `201ac9a5` and the deleted line; `changelog-session-highlight` not flagged although `401c3f21` edits `CHANGELOG.md`.
- [ ] 2.12 Add PF-6 and PF-8 to `services/status.py`, PF-7 to `services/references.py`, and `TS` · D-7 · D-11 · small 40
  - Done when, on fakes: `stage-sessions` (PF-6, no other row), `checker.feature` in `evidence-scope` (PF-7), `evidence-scope` 1.5 (PF-8); `skills/control-probe/` not flagged.
- [ ] 2.13 The adapters raise `Unavailable(reason)`: `git.py` (no binary, no commit, top level differs), `roadmap.py` (no file, no `yaml`, position through `skillery_roadmap`), and extend `TA` · D-8 · D-11 · INV-4 · small 25
  - Done when: one case each: no roadmap file, `yaml` hidden (a `yaml/__init__.py` raising `ImportError` first on `PYTHONPATH`), no `.git`, a copy without `.git` inside another repository, `skillery_roadmap` hidden.
  - Impact: reads `skillery_roadmap.derive.position` and `changes`, edits neither; callers `tools/roadmap/derive.py` `_positions`, `tests/test_roadmap.py:299`.
- [ ] 2.14 `services/report.py` turns `Unavailable` into a `Skip` and skips the checks that need it; extend `TS` and `T` · D-8 · D-11 · INV-4 · small 15
  - Done when: `test_skips_are_listed` (a fake adapter raising `Unavailable` per case of 2.13; the skip names its reason); `test_runs_are_read_only` extended to the no-git and no-roadmap copies.
- [ ] 2.15 Pin `EXPECTED` in `T`, the full set of `(check, change)` flags on the fixture · D-1 · DEC-9 · INV-3 · small 0
  - Steps: each extra carries a comment "reviewed: true" or "reviewed: accepted noise" (the calibration example in `design.md`); `test_every_flag_has_evidence`. Done when: the set is equal, `control-clean` has no flag.

## 3. Stage 3: the method's assets, the agent, docs and acceptance (DEC-3 to DEC-5, DEC-10, DEC-11, DEC-16)

- [ ] 3.1 Write `references/overlap-taxonomy.md` (nine kinds of `inputs/session-2026-12-16.md`, each with how found and how resolved), `tests/ownership.yaml` rows (owner `epic-portfolio-review`: `overlap-taxonomy` `["Inverted dependency note", "Id-space collision"]`; `deferral-note` `["DEFERRED \\S+ by owner decision"]`; they catch a restatement in another skill's `SKILL.md`, nothing more), the SKILL.md link · D-10 · small 0
  - Done when: `make lint` green, ownership check silent.
- [ ] 3.2 Write `assets/templates/deferral-note.md` (a `decision:` line with the date and the owner's words, the `tasks.md` todos, R-0012), the SKILL.md link, `TT` · D-10 · INV-5 · small 0
  - Done when: `test_deferral_note_requires_the_decision`.
- [ ] 3.3 Write `assets/templates/cluster-brief.md`, the SKILL.md link, `TT` · D-10 · INV-5 · small 0
  - Steps: fields: model (explicit); type `general-purpose`, background; goal, one of re-shape `<main>` (shaping subagent) or plan it (fresh planning subagent after the shaping one reported); the owner's decision with date and words; folders owned; forbidden (`openspec/roadmap.yaml`, `CHANGELOG.md`, other folders, `skills/`, `agents/`, `tests/`, commits); rules (a merge is a cut within the appetite; cite DEC and task ids, never line numbers; rename no id elsewhere, list the renames needed; budget `design.md` while writing); opponents for the planning goal (`plan-attacker`, then `gate-runner` run 1, run 2 inline on its gaps; ≥9/10, 8.8 only by the owner, R-0005); deferral notes and their todos; checks (`openspec validate <main> --strict`, `make lint`, findings outside the folders reported, not fixed); report (≤40 lines: stages, tasks, scores, DEC ids, renames needed, lead edits, owner questions, learning log).
  - Done when: `test_cluster_brief_quotes_the_decision` (each field present, the decision field asks for date and words), `test_cluster_brief_forbids_shared_files` (the forbidden list names the shared files, other folders and commits).
- [ ] 3.4 Write `assets/templates/cluster-record.md` (members, main, absorbed, deferred, overlaps by kind, facts rows cited, the owner's decision with date and words for every move), the SKILL.md link, `TT` · D-10 · INV-5 · small 0
  - Done when: `test_cluster_record_quotes_the_decision`.
- [ ] 3.5 Write the `tests/features/agents/epic-planner.feature` scenarios (test first for 3.6) · DEC-3 · DEC-4 · DEC-11 · DEC-16 · INV-5 · small 0
  - Steps: "A portfolio review ends at the applied decision" (loads the skill, runs `P` before reading a proposal, one decision round, writes notes and records, re-shapes nothing, advises a fresh shaping session); "Asked to re-shape in the review" (refuses, names the hand-over note); "The person asks for subagents" (per cluster a shaping then a planning subagent from `cluster-brief.md`; keeps `openspec/roadmap.yaml` and `CHANGELOG.md`; renames after the owning subagent reported; `make roadmap`, `make validate`; commits nothing); "The owner is away" (a merge recorded, nothing applied); `# Traces to:` this EPIC and the `epic-shape` delta requirement "The planner runs a portfolio review apart from shaping and planning".
  - Done when: the agent-feature check is green; the scenarios are run by hand in 3.9.
- [ ] 3.6 Edit `agents/epic-planner.md` to the text of `evidence/epic-planner-text.md`, then `make bundles` · D-10 · DEC-3 · small 0
  - Steps: that text was checked in planning on a scratch copy against `agent_iteration_contract`, the description cap and `MAX_AGENT_BODY_LINES` 40 (no finding, body 40 lines).
  - Done when: `make lint` green; the 3.5 scenarios trace to the text.
- [ ] 3.7 Add one line each to `## Boundary & Related Skills` of `skills/spec-stewardship/SKILL.md` and `skills/epic-planning/SKILL.md` naming `epic-portfolio-review` (reviewing all open EPICs together), then `make bundles` · D-10 · small 2
  - Done when: `make lint` green, `epic-planning` under its size cap.
- [ ] 3.8 Add the README catalogue row and one Unreleased `CHANGELOG.md` line ("epic-portfolio-review: review all open EPICs together against a facts report; merges and deferrals on the owner's decision"); `make skill-inventory` · D-10 · small 0
  - Done when: `make validate` green.
- [ ] 3.9 Acceptance demo by the lead, evidence only in `evidence/acceptance.md` · D-9 · DEC-10 · small 0
  - Steps: run `P` on `develop` and record the report; score the traced session by hand on `S/expected.md` (the *without* baseline); run the 3.5 scenarios by hand in a real review with the owner's decision round; the *with* arm only under an approval row in `inputs/approvals.md`, else "not run, no row" (RISK-4).
  - Done when: the report shows every seed-like row with evidence, the review ends at the applied decision.

## Open todos

- [ ] OQ-1 Owner validates DEC-1 to DEC-16 (taken by recommendation), INV-1 to INV-5 and the shaping corrections in `evidence/decisions-log.md`, and signs off the scenarios (`specs/`, 3.5).
- [ ] OQ-2 Owner writes an approval row for the *with* arm (D-9), or accepts "not run" (RISK-4).
- [ ] OQ-3 Lead adds the roadmap entry of `proposal.md` Impact.
- [ ] OQ-4 Lead: the prototype found two headers contradicting their gate logs at `f6274ee9` (`scenario-runner`, `commercial-portfolio`); check them on `develop`.

## Roadmap

- [ ] 1.1 · 1.2 · 1.3
- [ ] 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 2.6 · 2.7 · 2.8 · 2.9 · 2.10 · 2.11 · 2.12 · 2.13 · 2.14 · 2.15
- [ ] 3.1 · 3.2 · 3.3 · 3.4 · 3.5 · 3.6 · 3.7 · 3.8 · 3.9

Stage sizes against `small_stage.max_added_lines` (150, tests and docs excluded): stage 1 about 125, stage 2 about 460 (layered, D-11; 2.2 to 2.14 sum 35+70+50+40+20+30+55+35+20+25+40+25+15) and holds the riskiest task, stage 3 about 2. No merge: 1 + 2 is over 150 and 2 holds 2.8; 2 + 3 holds 2.8. Order 1, 2, 3.

## Verification

`make validate` and `make validate-spine` green on each stage's head; `pytest tests/test_portfolio_facts.py tests/test_portfolio_layers.py tests/test_portfolio_services.py tests/test_portfolio_adapters.py tests/test_portfolio_templates.py tests/test_scenario_scores.py`; gate in `evidence/clarity-gate.md`. No model runs during the build.
