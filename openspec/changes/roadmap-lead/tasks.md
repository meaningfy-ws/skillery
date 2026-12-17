> Derives from: EPIC `roadmap-lead` (`proposal.md` DEC-1 to DEC-15; `design.md` D-1 to D-8, INV-1 to INV-3). `<gw>` is `skills/meaningfy-git-workflow`, `<ed>` is `skills/epic-delivery`, `BD` is `branch-discipline`'s PLAN at `9ffea2a1` (`git show 9ffea2a1:openspec/changes/branch-discipline/tasks.md`), whose task text a brief may paste. Each task is test-first. `make validate` stays green after every task. After a skill edit, run `make bundles` and `make skill-inventory`; after a tasks.md edit, run `make roadmap`. Impact: GitNexus is stale for these files, so the callers below come from a text search; every other symbol is new.

## 1. Stage 1: the spike and the standard

- [x] 1.1 Run the spike · D-1 · DEC-13
  Files: `openspec/changes/roadmap-lead/evidence/spike.md`
  Steps: the owner sets the Worktree Location. In skillery, the lead runs L-1 to L-5 with one scratch automation, whose prompt is "reply ok and stop" and whose precheck exits 0 once, then 1. Afterwards it removes every scratch automation and worktree.
  Keep: no session does work. Done when: each L row reads verified or refuted, with its command and Orca's version. Impact: none.
- [x] 1.2 Write the branch lifecycle · D-2 · DEC-9
  Files: `<gw>/references/branch-lifecycle.md`
  Steps: as `BD` 1.2, plus the section "One writer per worktree" (claim kinds, `--task`).
  Keep: each rule carries its id. Done when: `make lint` is green. Impact: none.
- [x] 1.3 Fix the branch prefixes · D-2 · DEC-9
  Files: `<gw>/SKILL.md`
  Steps: as `BD` 1.3.
  Keep: `description` unchanged. Done when: `make skill-inventory` shows no diff. Impact: none.

## 2. Stage 2: the census and the claim

- [x] 2.1 Read the repository state · D-2 · DEC-9 · small 70
  Files: `<gw>/scripts/branch_state.py`, `tests/test_branch_state.py`
  Steps: as `BD` 2.1.
  Keep: no write to git. Done when: the examples pass against a bare remote. Impact: new symbols only.
- [x] 2.2 Classify duplicates, prefixes, archived and orphans · D-2 · DEC-9 · small 70
  Files: `<gw>/scripts/census.py`, `tests/test_branch_census.py`
  Steps: as `BD` 2.2, with the properties for `BD` INV-1 and INV-2.
  Keep: `foo` never reads `foo-bar`. Done when: both properties pass. Impact: new symbols only.
- [x] 2.3 Report unpushed, dirty and merged task branches · D-2 · small 50
  Files: `<gw>/scripts/census.py`, `tests/test_branch_census.py`
  Steps: as `BD` 2.3.
  Keep: exit 0 with findings. Done when: `--summary`, exit 2 and the stale-remote line are tested. Impact: new symbols only.
- [x] 2.4 Add `make branches` · D-2
  Files: `Makefile`
  Steps: as `BD` 2.4.
  Keep: `.PHONY`. Done when: `make branches` exits 0 here. Impact: none.
- [x] 2.5 Print the census line at session start · D-2 · small 20
  Files: `<ed>/scripts/stage-feed.py`, `hooks.yaml`, `tests/test_stage_feed.py`
  Steps: as `BD` 2.5.
  Keep: stdout as today on a census error, exit 0. Done when: the tests pass. Impact: `feed` is called by `main` and `tests/test_stage_feed.py`.
- [x] 2.6 Take, release and show a worktree claim · D-2 · DEC-7 · small 80
  Files: `<gw>/scripts/worktree_claim.py`, `tests/test_worktree_claim.py`
  Steps: as `BD` 2.6, plus `--task` and `show --json`. For kinds `plan` and `stage`, a dead holder is taken over only over a clean tree, whatever the holder string; this is the INV-4 property.
  Keep: no lease. Done when: the property and the two-process example pass. Impact: new symbols only.
- [x] 2.7 Show claims and stale claims in the census · D-2 · small 15
  Files: `<gw>/scripts/census.py`, `tests/test_branch_census.py`
  Steps: as `BD` 2.7.
  Keep: `CLAIMED` lines are not counted. Done when: the tests pass. Impact: new symbols only.

## 3. Stage 3: the queue

- [x] 3.1 Derive the startable items · D-3 · DEC-5 · small 60
  Files: `tools/roadmap/queue.py`, `tests/test_roadmap_queue.py`
  Steps: the INV-1 property first, then examples for a delivered dependency (no `ready`), the `close` item and a deferred gated EPIC.
  Keep: `derive.py` unchanged. Done when: the property passes. Impact: new symbols only; reads `derive._positions`.
- [x] 3.2 Add `next` to the command line · D-3 · DEC-5 · small 25
  Files: `tools/roadmap/cli.py`, `tests/test_roadmap_cli.py`
  Steps: text and `--json` output, exit codes 0, 1 and 2, `--repo`.
  Keep: every existing argv works. Done when: the existing and new cli tests pass. Impact: `run` is called by `__main__`, `skillery-roadmap` and `tests/test_roadmap_cli.py`.

## 4. Stage 4: the lead's loop

- [x] 4.1 Precheck the base and run the queue · D-4 · DEC-12 · small 50
  Files: `<ed>/scripts/lead-precheck.py`, `tests/test_lead_precheck.py`
  Steps: steps 1, 2, 5 and 6 of D-4 (attempts log under `flock`, `--peek`, UTC day), with a bare remote and a stub `gh`; the red base and the exit 2 paths.
  Keep: nothing written to the repo. Done when: the INV-2 internal-path examples pass. Impact: new symbols only.
- [x] 4.2 Find the eligible plan PRs · D-5 · DEC-8 · small 40
  Files: `<ed>/scripts/lead-precheck.py`, `tests/test_lead_precheck.py`
  Steps: one example per D-5 check (INV-3), each read on the fetched PR head (`pull/<n>/head`), reusing `derive._gate_score`.
  Keep: no gate run in the precheck. Done when: the INV-3 examples pass. Impact: new symbols only.
- [x] 4.3 Build the live set and apply the caps · D-4 · DEC-7 · DEC-12 · small 60
  Files: `<ed>/scripts/lead-precheck.py`, `tests/test_lead_precheck.py`
  Steps: one example per INV-2 path, including two open stage-1 PRs against `--max-live 2`.
  Keep: the precheck never claims. Done when: the INV-2 examples pass. Impact: new symbols only.
- [x] 4.4 Write the lead's loop · D-5 · D-6 · DEC-3 · DEC-11
  Files: `<ed>/references/roadmap-lead.md`, `<ed>/SKILL.md`
  Steps: D-6 (claim before the update, release before the merge, the stop as a draft, the owner's three Prompts) and the session's part of D-5, with one pointer from `SKILL.md`.
  Keep: no stage-loop step changes; `description` unchanged. Done when: `make lint` is green. Impact: none.
- [x] 4.5 Claim at Prepare, release at shaping end, log the closing round · D-2 · D-5 · DEC-7
  Files: `<ed>/references/stage-loop.md`, `skills/epic-planning/SKILL.md`
  Steps: Prepare takes the claim first. The shaping end releases it, then opens the PR as a draft. Once the owner answers the closing round, it adds a line with `closing round · answered` to `evidence/decisions-log.md`. Each rule is cited from `<gw>`.
  Keep: `description` unchanged. Done when: `make lint` is green. Impact: none.

- [x] 4.6 Refuse a stage merge with an open question · D-6 · DEC-12 · small 10
  Files: `<ed>/scripts/merge-ready.sh`, `tests/test_merge_ready.py`
  Steps: a note whose `## Open` is not `none` at the head is refused, naming it (INV-3).
  Keep: the existing tests pass. Done when: the new test passes. Impact: `merge-ready.sh` is called by the stage loop's docs and `tests/test_merge_ready.py`.

## 5. Stage 5: the close

- [x] 5.1 Plan the close-out and refuse unsafe ones · D-8 · small 80
  Files: `<gw>/scripts/closeout.py`, `tests/test_branch_closeout.py`
  Steps: as `BD` 3.1, with the property for `BD` INV-3.
  Keep: nothing is deleted on any refusal. Done when: the property and the race example pass. Impact: new symbols only.
- [x] 5.2 Run the close-out · D-8 · small 40
  Files: `<gw>/scripts/closeout.py`, `tests/test_branch_closeout.py`
  Steps: as `BD` 3.2.
  Keep: idempotent. Done when: the second run finds nothing. Impact: new symbols only.
- [x] 5.3 Move the acceptance report into the close · D-8 · DEC-10
  Files: `<ed>/references/stage-loop.md`, `<ed>/references/verification-validation.md`
  Steps: replace "After the last build stage … accept, docs and archive follow in the same session" with D-8: the report's sections, the close PR, and the `accept` and `reject` replies.
  Keep: the demo rule stays in `verification-validation.md`. Done when: `make lint` is green. Impact: none.
- [x] 5.4 Cite the branch mechanics in the close · D-2 · DEC-9
  Files: `<ed>/SKILL.md`, `<ed>/references/stage-loop.md`
  Steps: as `BD` 3.3.
  Keep: `grep` finds no location, prefix or deletion rule in `<ed>`. Done when: `make lint` is green. Impact: none.
- [x] 5.5 Brief parallel builders on task branches · D-2 · DEC-9
  Files: `<ed>/references/team-and-briefs.md`, `<ed>/references/stage-loop.md`
  Steps: as `BD` 3.4.
  Keep: rules by citation. Done when: `make lint` is green. Impact: none.

## 6. Stage 6: the merge driver, the setup and the back-merge

- [x] 6.1 Keep the current pages, regenerate before the merge commit · D-2 · small 30
  Files: `<gw>/scripts/roadmap-merge-driver.sh`, `<gw>/scripts/roadmap-merge-hook.sh`, `tests/test_roadmap_merge.py`
  Steps: as `BD` 4.1 (`BD` INV-4), with the three hooks of D-25 (`evidence/decisions-log.md`).
  Keep: a generator error aborts the commit. Done when: the three examples pass. Impact: new symbols only.
- [x] 6.2 Set up a worktree · D-2 · small 40
  Files: `<gw>/scripts/worktree-setup.sh`, `tests/test_worktree_setup.py`
  Steps: as `BD` 4.2.
  Keep: never over a foreign hook. Done when: a second run changes nothing. Impact: new symbols only.
- [x] 6.3 Add `make worktree-setup` and the merge attributes · D-2
  Files: `Makefile`, `.gitattributes`, `tests/test_worktree_setup.py`
  Steps: as `BD` 4.3.
  Keep: `make roadmap` runs in a fresh worktree. Done when: the scenarios pass. Impact: none.
- [x] 6.4 Back-merge a hotfix the same day · D-2
  Files: `skills/meaningfy-release/SKILL.md`
  Steps: as `BD` 5.1.
  Keep: `description` unchanged. Done when: `make lint` is green. Impact: none.

## 7. Stage 7: the binding and the acceptance demo

- [x] 7.1 Render the "Roadmap lead" automations · D-7 · DEC-6 · small 40
  Files: `<ed>/scripts/lead-automation.py`, `tests/test_lead_automation.py`
  Steps: the argv is pinned whole for each trigger, in the form spike L-2 and L-3 recorded, plus the cap flags and a usage error.
  Keep: it prints and never runs. Done when: the tests pass. Impact: new symbols only.
- [x] 7.2 Rewrite the bot's page · D-7 · DEC-11 · DEC-14
  Files: `docs/environment/orca-bot.md`
  Steps: two automations ("Roadmap lead", "Fix failed CI"). Install order: render and create the new ones, then delete "Next stage after merge" and "Plan shaped EPICs". New `SOUL.md` lines point to `roadmap-lead.md` and `<gw>`, and drop "Leading an initiative". Add the Worktree Location setting and the repo's setup command, `make worktree-setup` (D-30).
  Keep: no agent edits the bot. Done when: `make lint` is green, and the prompt states no branch or queue rule. Impact: none.
- [x] 7.3 Write the acceptance scenarios · D-6 · D-8
  Files: `tests/features/roadmap-lead.feature`
  Steps: `@manual` scenarios:
  - a ready plan PR merges and stage 1 starts;
  - a red plan PR goes back to draft;
  - a stall resumes at the tick;
  - a deferred EPIC never starts;
  - a stop leaves a draft PR, and `answer <id>` resumes it;
  - the session start shows the census line.
  Keep: one behaviour each. Done when: `make validate` is green. Impact: none.
- [x] 7.4 Settle P-0012 through `rulebook` · D-1 · DEC-13
  Files: `docs/rules/` P-0012
  Steps: as `BD` 5.4, on the result of L-1.
  Keep: the worktree is named `<id>`. Done when: `rules.py lint` is clean. Impact: none.
- [x] 7.5 Run the demo and close · D-8 · DEC-3
  Files: `CHANGELOG.md`, `docs/skill-inventory.md`, `openspec/changes/roadmap-lead/evidence/acceptance-report.md`
  Steps: after the owner installs 7.2, run the 7.3 scenarios and record each with its date and versions.
  Keep: the lead never accepts. Done when: `make validate` and `make validate-spine` are green and the close PR is open. Impact: none.

## Roadmap

- [ ] 1.1 · [ ] 1.2 · [ ] 1.3 · [ ] 2.1 · [ ] 2.2 · [ ] 2.3 · [ ] 2.4 · [ ] 2.5 · [ ] 2.6 · [ ] 2.7 · [ ] 3.1 · [ ] 3.2 · [ ] 4.1 · [ ] 4.2 · [ ] 4.3 · [ ] 4.4 · [ ] 4.5 · [ ] 4.6 · [ ] 5.1 · [ ] 5.2 · [ ] 5.3 · [ ] 5.4 · [ ] 5.5 · [ ] 6.1 · [ ] 6.2 · [ ] 6.3 · [ ] 6.4 · [ ] 7.1 · [ ] 7.2 · [ ] 7.3 · [ ] 7.4 · [ ] 7.5

## Verification

`make validate` and `make validate-spine` after each task; the gate log in `evidence/clarity-gate.md`; the `@manual` scenarios of 7.3 as the acceptance demo (7.5).
