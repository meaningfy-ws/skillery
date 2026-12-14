> Derives from: EPIC `role-rules` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md).

Two stages and a close, one pull request each. Logic is test-first. Each task changes at most three
files besides generated ones (`task_max_files`; per task in [T-3](plan-tables.md#t-3-task-size))
and carries one behaviour. The old numbers are kept in brackets: `AR` for `agent-runtime` stage 4,
`DE` for `delivery-economy` stage 3. Every stage ends with `make validate` and `make validate-spine`
green and `npx --yes @fission-ai/openspec@1.4.1 validate role-rules --strict` passing.

## 1. Spawn, bypass and kill rules (closes #441; #327 and #446 in part)

- [x] 1.1 Stage start (AR 4.5): `git fetch`; the sibling check of `design.md#d-13-siblings`; E-1 to E-5 checked again on the archived engine, each with a file and a line, in `evidence/engine-check.md` (`design.md#context`). **Accept:** every need has a file and a line; one line in the PR body names the sibling edits found, or none.
- [x] 1.2 `lib/role-rules.ts`: `roleOf` and the command match, test-first in `lib/role-rules.test.ts` (`design.md#d-3-role-of-a-call`, `design.md#d-4-how-a-command-matches`). **Accept:** every row of `tests/fixtures/role-lookup.json` passes; the match cases `-f` in `-9f`, `pytest --testmon` after `uv run`, and a quoted word that never matches pass.
- [x] 1.3 `effective(input)` and the `inventory-notes` rule, test-first (`design.md#d-2-the-inventory-the-rules-receive`). **Accept:** the role-inventory scenarios *A repository replaces a list* and *A repository tries to change a mode* are test cases; a broken or missing shipped file gives the built-in kill entry and a note.
- [x] 1.4 The `denied-commands` rule, test-first (`design.md#d-5-the-four-rules-in-this-order`). **Accept:** the scenarios of *Denied commands apply to subagents only* and *A subagent does not kill processes by pattern* (wrapped kill, broken inventory) are test cases; with a broken shipped file the deny text holds the inventory note; a kill nested past `shell.ts`'s depth is denied; INV-1, INV-2 and INV-3 hold as properties.
- [x] 1.5 The `spawn-model` rule, test-first (`design.md#d-5-the-four-rules-in-this-order`). **Accept:** the three scenarios of *A spawn names an agent with a model, or passes one* and the T-6 rows (no `subagent_type`, `model: inherit`) are test cases; with `modes["spawn-model"] = "deny"` the same spawns are denied.
  - [x] Todo (D-21): a real fork spawn carries `subagent_type: "fork"`; the CLI's `Agent` tool documents it as the way to fork, so the fork test stands.
- [x] 1.6 The `sandbox-bypass` rule, test-first (`design.md#d-5-the-four-rules-in-this-order`). **Accept:** both scenarios of *The sandbox bypass stays inside the role's command families*, a `harmless` command that writes a file, and an `unlisted` caller are test cases.
- [x] 1.7 The replay, `evidence/role-rules-replay.mjs` and `.md`; family corrections in `role-inventory.json`, then `make skill-inventory` (`design.md#d-6-the-replay-before-the-rules-are-on`). Depends on 1.2 to 1.6. **Accept:** the evidence holds counts per rule and per agent type, and no text beyond first words; each correction has its count; `make lint` green.
- [x] 1.8 The inventory ships with the mod: `MOD_DATA` in `tools/bundle_gen/gen.py`, a case in `tests/test_bundle_gen.py`; then `make bundles` (`design.md#d-2-the-inventory-the-rules-receive`). **Accept:** `bundles/meaningfy-navigator/data/role-inventory.json` exists; the test names it.
- [x] 1.9 `readRoleInput(pluginRoot, repoRoot)` in `hook-io.ts` gives `{shipped, repo}`, test-first in `hook.test.ts` (`design.md#d-2-the-inventory-the-rules-receive`). **Accept:** the test reads `data/` first, this repository's path second, a repository file at the session root, and gives `{ok: false}` for a broken file and `null` for none.
- [x] 1.10 The list handed to the engine and its texts shown: `hook.ts` imports `ROLE_RULES` from `role-rules.ts`, passes `readRoleInput` with the session root, and `answer()` joins role warnings and notes after a deny text and notes into `additionalContext` otherwise; end-to-end in `hook-spawns.test.ts`, perf in `hook-perf.test.ts` (`design.md#d-1-where-the-code-goes-dec-4`). Depends on 1.4 to 1.6, 1.9. **Accept:** through the real hook entry, with no active workflow, a spawn of `general-purpose` with no model warns, a builder's `pkill -f` is denied, the lead's runs, in loose mode the builder's is a warning, and a broken inventory's note reaches the model on a deny and on an allow; `hook-perf.test.ts` green with the inventory and a repository file in its fixture.
- [x] 1.11 The engine's leftovers: `guard.ts` drops its empty `ROLE_RULES`, `hook-io.ts` drops `readInventory` when nothing reads it, `boundary.test.ts` adds `role-rules` to `FORBIDDEN` (`design.md#d-1-where-the-code-goes-dec-4`). Depends on 1.10. **Accept:** `boundary.test.ts` green and fails when a core file imports `role-rules.ts` (tried once, then undone).
- [x] 1.12 Rule ids in `lib/strict.ts` and `hooks.yaml` (`design.md#d-7-rule-ids`). **Accept:** `make mods` green, `mod_bindings_match` included.
- [x] 1.13 `guardrails` *Subagent dispatch*: the fork's reason, one sentence paid by a cut in the section (`design.md#d-10-texts-de-d-8-d-10-dec-7`). **Accept:** *A fork states its reason* is answered by the text; the skill's byte size does not grow; the waiting text is unchanged; `make lint` green.
- [x] 1.14 `agent_audit.py`: the last line counts only `spawn-model` and `sandbox-bypass` markers, test-first in `tests/test_session_retrospective.py` (`design.md#d-14-the-audit-counts-what-can-switch-ar-d-10`). **Accept:** a transcript with inventory notes on every call and one spawn warning gives `warnings 1 of …`.
- [x] 1.15 Docs: `docs/environment/navigator.md` (the four rules, the repository file, what does not work without the bundle, outside git, the unknown kill form) and `docs/development/mods.md` (AR 4.8, `design.md#d-5-the-four-rules-in-this-order`, [T-1](plan-tables.md#t-1-error-matrix)). **Accept:** `make lint` green; a cold read finds each of the five points.
- [x] 1.16 Docs: `docs/development/hooks.md` (the three ids of `design.md#d-7-rule-ids`), CHANGELOG; `make bundles`, `make skill-inventory`, `make validate`, `make validate-spine` (AR 4.8). **Accept:** all green.
- [x] 1.17 Drafts: the issue for the switch to deny with its measure (`agent-runtime` D-10: warnings under 5 % of at least 20 spawns of one delivered EPIC, counted as `design.md#d-14-the-audit-counts-what-can-switch-ar-d-10`), and closing notes for #327, #441 and #446, in `evidence/drafts.md` (AR 4.9). **Accept:** the drafts are in `evidence/`; nothing is posted before the owner's yes.
- [x] 1.18 Acceptance (AR 4.10): `role-inventory.feature` and `tests/features/agents/implementer.feature` (wrapped poll, `pkill -f`, rules at start) by `design.md#d-12-acceptance-by-hand-dec-8`; `agent_audit.py agents` over this stage's sessions. **Accept:** results in `evidence/acceptance.md`, each scenario with how it was run; an Opus run outside its role is explained or fixed.
  - [ ] Todo (follow-up, outside this EPIC): `rules-first` prints its block into the lead's session at `SessionStart`, against the `role-inventory` scenario line "the lead's transcript does not hold that block" (`evidence/acceptance.md` §4); settle which is right in a skillery issue.
  - [ ] Todo: a model run showing the role rule's own `spawn-model` warn, due after the next release (`evidence/acceptance.md` §4).
  - [ ] Todo: run the two `implementer.feature` scenarios not run in 1.18, "The rules cannot be given at its start" and "reads the diagnostics" (`evidence/acceptance.md` §2).

## 2. Test control (closes #367)

- [ ] 2.1 Stage start (DE 3.1): `git fetch`; the sibling check of `design.md#d-13-siblings`; read how stage 1's rules tell a builder from the lead on `develop`. **Accept:** one line in the PR body; a mechanism that cannot hold the list stops the stage.
- [ ] 2.2 `no-poll-loops`: the three `tail` shapes, the message, the `hooks.yaml` intent, test-first (DE 3.2, `design.md#d-9-the-wait-hooks-tail-shapes-de-d-9`). **Accept:** every example of `wait-hook.feature` is a test case; each denied shape is denied under every wrapper but `timeout` (INV-1); `make mods` green.
- [ ] 2.3 Builder denials as entries in `role-inventory.json`, tests in `role-rules.test.ts`; then `make skill-inventory` (DE 3.3, `design.md#d-8-builder-denials-are-entries-de-d-10`). **Accept:** each command of the list is denied for a builder with its message and runs for the lead; `make test-changed` runs for both; a repository list `[]` lifts them.
- [ ] 2.4 `test-strategy` `references/software.md`: the three rules and the queue name (DE 3.4, `design.md#d-10-texts-de-d-8-d-10-dec-7`). **Accept:** `tests/test_test_strategy.py` green; the three scenarios of the `test-strategy` delta are answered by the text.
- [ ] 2.5 `epic-delivery` `references/stage-loop.md`: seed order in Prepare and the T1 line (DE 3.4, `design.md#d-10-texts-de-d-8-d-10-dec-7`). **Accept:** `make lint` green; the scenarios *A stage with builders*, *A stage with no builder*, *No seed target* and *No hook in the session* are answered by the text; `guardrails`' waiting text unchanged.
- [ ] 2.6 `builder-brief.md`: the Guards line and the Stop line (DEC-7, `design.md#d-10-texts-de-d-8-d-10-dec-7`). **Accept:** the card has at most 2,048 bytes and every field it had; *A builder makes no progress* is answered by the text.
- [ ] 2.7 `project-setup`: lane variables and `-include test-control.mk` in `Makefile.tmpl`, `.testmondata*` in `dot-gitignore`, test-first in `tests/test_project_setup_templates.py` (DE 3.5, `design.md#d-11-the-queue-profile-de-d-11`). **Accept:** INV-4: every lane's `make -n` without the flag equals the recorded output.
- [ ] 2.8 `scaffold.sh --test-queue` refuses a doc-only repository with exit 2, test-first (DE 3.5, `design.md#d-11-the-queue-profile-de-d-11`). **Accept:** *A doc-only repository asks for the queue* is a test case.
- [ ] 2.9 `assets/templates/test-queue/test-control.mk`; `scaffold.sh --test-queue` writes it with the newest tag pinned, test-first (DE 3.5, `design.md#d-11-the-queue-profile-de-d-11`). Depends on 2.7, 2.8. **Accept:** the tag is read first (RISK-6); *A project opts in*, *A project does not opt in* and *CI never queues* are test cases.
- [ ] 2.10 `project-setup`: the lane-check test template and its copy in `scaffold.sh`, test-first (DE 3.6, `design.md#d-11-the-queue-profile-de-d-11`). Depends on 2.9. **Accept:** it fails on a lane without `--dist loadgroup` and on one that selects quarantined tests, naming the lane; `project-setup` within its prose budget with no new exception.
- [ ] 2.11 Docs: `references/testing-setup.md` one line paid by a cut, CHANGELOG; `make bundles`, `make skill-inventory`, `make validate`, `make validate-spine` (DE 3.7, `design.md#d-11-the-queue-profile-de-d-11`). **Accept:** all green.
- [ ] 2.12 Acceptance (DE 3.8): `test-queue-for-parallel-sessions.feature` with two opted-in scaffolds on one machine; `builder-heavy-lanes.feature` by `design.md#d-12-acceptance-by-hand-dec-8`; `delivery-baseline.feature` recorded as not run (DEC-6), with a todo line in `../review-restructure/tasks.md`. **Accept:** results in `evidence/acceptance.md`; the todo is on `develop`.

## 3. Close

- [ ] 3.1 Archive by `spec-stewardship`: deltas synced, `handover.md` filled, `evidence/docs-owed.md`. **Accept:** the change is under `openspec/changes/archive/`; `make validate` and `make validate-spine` green.

## Roadmap

| Stage | Waits for | Who waits for it |
|---|---|---|
| 1 | the PLAN merged; `workflow-engine` archived (done) | stage 2 |
| 2 | stage 1 merged | the close |
| 3, close | stage 2 merged | the switch to deny (its own pull request, after one delivered EPIC's audit) |

Order inside stage 1: 1.1, 1.2, 1.3, then 1.4 to 1.6 (one file pair, one after another), 1.7, 1.8,
1.9, 1.10, 1.11, 1.12, then 1.13 and 1.14 in any order, 1.15 to 1.17, 1.18. Inside stage 2: 2.1,
then 2.2, 2.3, 2.4 to 2.6 and 2.7 to 2.10 in any order across groups, 2.11, 2.12.

## Verification

Per stage the gates above; at the end each scenario of the five deltas has a test or an entry in
`evidence/acceptance.md`; the clarity gate log is `evidence/clarity-gate.md`.
