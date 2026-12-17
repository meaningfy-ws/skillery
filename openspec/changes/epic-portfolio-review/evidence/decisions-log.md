# Decisions log: epic-portfolio-review

## Shaping and planning

2026-12-16 · DEC-1 to DEC-16 · Shaped from the session record `inputs/session-2026-12-16.md` in a subagent session that could not ask, so every DEC was decided by recommendation, to validate; the roadmap entry is the lead's to add · R-0027, `inputs/qa.md`.
2026-12-16 · DEC-16 · The owner chose both paths, which amends DEC-4 (it conflicted with P-0006: the owner asks for subagents) · P-0006.
2026-12-16 · PLAN · Derived and gated: plan attack 17 findings, run 1 8.9 fail, run 2 9.2 pass; the lead asked for subagents (P-0006) · `evidence/clarity-gate.md`.
2026-12-16 · DEC-16 · Corrected in the PLAN: the planner refuses committing, so the review leaves one change set and advises its commit instead of "commits once" · the agent's *Refuses* list.
2026-12-16 · DEC-16 · Split in the PLAN: per cluster a shaping subagent, then a fresh planning subagent, never one subagent for both · the one-session rule.
2026-12-16 · DEC-8 · Its skip list gains PF-3 · PF-3 reads git history, as PF-4.
2026-12-16 · DEC-10 · The *without* arm is the traced session scored by hand, no model run · the runner installs bundles from the working tree and hashes `covers`, so a run at an older commit refuses.
2026-12-16 · DEC-16 · The spec deltas `epic-portfolio-review` and `epic-shape` carry DEC-16 · the PLAN corrections.
2026-12-16 · migration · Rewritten to the lean shape: the STATUS banner moved here, slug anchors became short ids, the PLAN corrections of the former `design.md` D-11 were folded into DEC-8, DEC-10, DEC-16 and D-10, the planned text for `agents/epic-planner.md` moved to `evidence/epic-planner-text.md` · the skeletons of `plan-shapes.md`.
2026-12-16 · DEC-13 · Appetite MEDIUM → LARGE, scope unchanged: the faithful lean form is 30,940 bytes against the MEDIUM budget of 22,528 · the owner chose it over splitting the scenario stage out.
2026-12-17 · closing round · answered · The owner resumed the EPIC and kept the facts script, with the layered design D-11 under rule P-0013 (stage 2 renumbered 2.1 to 2.15, gate run 4); allow-listed the captured fixture in the opencode lint; and asked for stage 2 onwards to go to the bot. DEC-1 to DEC-16, INV-1 to INV-5 and the scenario sign-off (OQ-1) were not validated one by one: they stand by recommendation, assumed accepted by the instruction to delegate; the owner may reopen any of them · the owner's instruction to add this line.

## Delivery decisions

2026-12-17 · D-12 · Stage 1, `make lint` was red before any build: `change_budget` C4, 36,907 bytes in `proposal.md`, `design.md` and `tasks.md` against the LARGE budget of 32,768 (the 2026-12-17 resume added the absorbed EPIC and D-11). The lead cut 4.2 KB of duplicated and history prose (no decision, id, invariant or task changed; tasks 1.2 and 1.3 now point to `S/score` and `scenario.yaml` for the tokens and the prompt); now 32,735 bytes, 33 under the budget, so later stages must not grow the three files. Undo: restore the three files from `38db56bb` and take the owner's choice (re-shape or raise the budget) · `change_budget`.
2026-12-17 · D-13 · Stage 1 judged `security surface: yes` (`replay.py` and `S/score` run `git` as a subprocess), so the small-stage skip does not apply: one review run (correctness and design) and the tester condition holds; no PR is opened and nothing is merged (owner's instruction for this session) · stage loop, Prepare.
2026-12-17 · D-14 · `.venv` of the worktree is the symlink `make worktree-setup` makes to the main checkout's environment; nothing in the main checkout is written · `worktree-setup.sh`.
2026-12-17 · D-16 · Stage 2 runs in one session of the lead with no helper workers (the dispatch forbids them), so the lead builds each task test-first itself; reviews stay a separate read at the stage end · stage loop, Prepare.
2026-12-17 · D-17 · Task 2.1 also touches `README.md`, `use-cases/UC-W18-programming-team-lead.md`, `skills/skill-orchestration/references/meaningfy-building.md` and generated files: `make lint` (`use_case_coverage`, `orchestration_coverage`) and `make validate` (`test_readme_lists_every_skill`) are red for a new skill without them, and each task must leave them green. The README row of 3.8 is therefore done here; 3.8 keeps the CHANGELOG line. Undo: revert the three files · `make validate`.
2026-12-17 · D-15 · `tasks.md`, `design.md` and `proposal.md` hold 32,735 of 32,768 bytes (33 free): stages 2 and 3 add no text to those three files; new text goes under `evidence/`. Decided by recommendation, the owner asked to clear the blocker · `change_budget`, D-12.
