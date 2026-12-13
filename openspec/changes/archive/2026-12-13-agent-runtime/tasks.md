> Derives from: EPIC `agent-runtime` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md), tables in [`plan-tables.md`](plan-tables.md).

Three stages, one pull request each, numbered 2 to 4 as in the EPIC. Logic is test-first; the tests of
each task are in `plan-tables.md#t-7-tests-and-deltas`. Order: 2 and 3 wait for nothing; 3 before 4.
Each stage start reads T-5 again.

**Re-planned 2026-12-13** (owner: "yes, re-plan AR and DE now"): this EPIC closes after task 4.4.
Tasks 4.5 to 4.10, which waited for `workflow-engine`, moved word for word to the EPIC
[`role-rules`](../role-rules/inputs/seed.md), which starts after `workflow-engine` is archived. What
is left is §5, which waits for nothing.

## 2. Triggers (closes #445, #447, #448)

- [x] 2.1 Stage start: `git fetch`, read the siblings of `plan-tables.md#t-5-siblings-read-2026-12-13-read-again-at-each-stage-start`; confirm no sibling delta modifies a requirement this change modifies; the owner has signed off the scenarios. Then write the stage's scenarios from its deltas, tagged `@manual`, before any code: `tests/features/skill-listing.feature`. **Accept:** one line in the PR body; the feature file traces to its requirements; if `evaluate-catalogue` runs its tasks 2.5 to 4.2, the stage does not start.
- [x] 2.2 `session-retrospective/scripts/agent_audit.py listing`, test-first (`design.md#d-12-one-audit-script-dec-18`). **Accept:** on the newest main session it prints the skills with and without a description and the two totals; the numbers before any edit are in `evidence/listing.md` (proof 2, before).
- [x] 2.3 The lint: `metadata.invocation` for skills only, its three values as a constant and `facets.yaml` unchanged, the two-way check with `disable-model-invocation`, the preload check, the three caps (`design.md#d-1-caps-come-from-the-measured-listing-dec-7`, `design.md#d-2-skill-type-is-metadatainvocation-dec-8`); `trigger_probe_report` leaves procedures out. **Accept:** the lint cases of T-7 are first red, then green on fixtures; on the repository it lists what 2.4 and 2.5 must fix.
- [x] 2.4 `metadata.invocation` in all 55 skills by `plan-tables.md#t-2-the-type-of-each-skill-d-2`; the flag on `rule-steward` and `session-retrospective`; the callers of D-3: `vault-planning` step 3, `docs/environment/vault-assistant.md` (`design.md#d-3-a-hidden-procedure-is-started-by-a-person-so-its-callers-say-so`). **Accept:** the type check is green; no skill, agent or page tells the model to run one of the six procedures.
- [x] 2.5 The descriptions over their cap, cut to it, with their probes (`design.md#d-1-caps-come-from-the-measured-listing-dec-7`). Depends on 2.3. **Accept:** `make lint` green; each changed description has one positive and one near-miss probe; the trigger words of the old text that were dropped are listed in the PR body.
- [x] 2.6 The subcommand `reported` (the stamp) and the nudge in `rules.py`, test-first; `rule-steward` runs `reported` at its step 6; `references/commands.md` (`design.md#d-4-nudge-and-schedule-dec-9`). **Accept:** the `test_rulebook.py` cases of T-7 pass; `load --brief` prints no nudge.
- [x] 2.7 `rule-steward` `report` mode and `references/schedule.md`; the closing line in `spec-stewardship`'s archive procedure (`design.md#d-4-nudge-and-schedule-dec-9`). **Accept:** the schedule page has the cron and the Windows form, says that it applies nothing and how to switch it off; one run by hand writes a note in a test vault.
- [x] 2.8 The three wrappers in `meaningfy-core`, with `bundles.yaml`, Quick Start, provenance, boundary and probes (`design.md#d-5-three-wrappers-replace-superpowers-under-the-same-names-dec-10`). **Accept:** each body is at most 80 lines; a cold reader finds no sentence copied from upstream; `verification-before-completion` names `test-strategy` and states no rule of it.
- [x] 2.9 Every reference of `plan-tables.md#t-3-references-to-superpowers-d-5`. Depends on 2.8. **Accept:** a search for `superpowers:` in `skills/`, `agents/`, `hooks.yaml`, `AGENTS.md`, `README.md`, `docs/environment/` and `.github/` finds only `superpowers:writing-skills` and the two harness names in `guardrails`; every other hit in the repository is in T-3's row "Not changed"; the navigator tests are green and unchanged.
- [x] 2.10 Docs: `setup.md` and `setup-claude.md` (the listing setting, procedures are typed, superpowers optional), README rows, CHANGELOG; `make bundles`, `make skill-inventory`, `make validate`, `make validate-spine`. **Accept:** all green.
- [x] 2.12 The fault that stops delegation (`specs/epic-delivery/spec.md`, owner's decision 2026-12-13 at the stage check: no task owned it): the rule in `epic-delivery`, and `@manual` scenarios in `tests/features/skill-listing.feature` for it and for the five uncovered stage 2 scenarios. **Accept:** each scenario of the stage 2 deltas has a test or a `@manual` scenario; `make lint` green.
- [x] 2.11 Acceptance: one session with the branch's bundles, then `agent_audit.py listing`; `skill-listing.feature` by hand. **Accept:** every `entry` skill of the installed bundles shows its description on a 1,000,000-token model, with the same other plugins as in 2.2 (proof 2, after); the nudge shows with an 8-day-old stamp (proof 3); both in `evidence/acceptance.md`. **Open:** proof 2 fails with superpowers on (16 entry skills name only) and passes with it off; owner's decision 2026-12-13: cut the descriptions further in a follow-up EPIC. **Closed as recorded** by 5.3.

## 3. One inventory per role (closes #449; #446 and #327 in part)

- [x] 3.1 Stage start as 2.1; pull request 442 is merged or the stage rebases on it. Scenarios first: the diagnostics scenario in `implementer.feature` and `code-reviewer.feature`. **Accept:** as 2.1.
- [x] 3.2 `role-inventory.json` with every row of `plan-tables.md#t-1-the-role-inventory`, and the check `role_inventory` in place of `agent_model_matrix`, test-first; delete `model-matrix.json` (`design.md#d-6-the-inventory-and-how-a-role-is-found-dec-12`, `design.md#d-7-the-lint-holds-our-agents-to-their-row-tables-are-rendered-dec-12-dec-13`). **Accept:** every case of `test_repo_lint_budget.py` has its successor; INV-1 holds as a property; an agent with a tool outside its row fails `make lint` (proof 4).
- [x] 3.3 Frontmatter: `effort` in `checker`, `ops-watch`, `implementer`; `get_diagnostics_for_file` in the `tools` of `implementer` and `code-reviewer`; `metadata.role` of `ops-watch`, `proposal-writer`, `sales-agent`; `effort` accepted by the agent lint and described in `agent-template.md` (`design.md#d-7-the-lint-holds-our-agents-to-their-row-tables-are-rendered-dec-12-dec-13`). Depends on 3.2. **Accept:** `make lint` green; no model changed.
- [x] 3.4 Rendering: the activity table inside `activity-tools.md`, `docs/development/agent-roles.md`; `activity_tools_table` reads the file (`design.md#d-7-the-lint-holds-our-agents-to-their-row-tables-are-rendered-dec-12-dec-13`). Depends on 3.2, 3.3. **Accept:** the first rendering differs from today's table only in the diagnostics row; a hand edit fails `make validate`.
- [x] 3.5 Serena diagnostics: the bodies of both agents, the builder card's tool list, the `serena_repl` mark; `[tool.pyright]` in the template (`design.md#d-8-serena-diagnostics-dec-15`). Depends on 3.4. The card is 2,166 bytes today, over its own cap: its sample values are shortened first, no field goes. **Accept:** the template test parses the table; the builder card has at most 2,048 bytes.
- [x] 3.6 Every mention of `model-matrix`: `guardrails/SKILL.md` lines 94 and 192, `team-and-briefs.md` lines 17, 23 and 155, the comment in `mods/navigator/types.d.ts` line 75 (agree it with `workflow-engine` first). In `team-and-briefs.md` also the one line of `design.md#d-13-what-is-taken-from-evidence-scope`. **Accept:** a search for `model-matrix` outside `openspec/` finds only the CHANGELOG; `guardrails` is not larger than before.
- [x] 3.7 The lines the owner may change in the global routing file, as a list in the PR body (`design.md#d-8-serena-diagnostics-dec-15`). **Accept:** each line has old and new text; no file outside the repository is edited.
- [x] 3.8 Docs: `agent-template.md`, `governance.md`, the row for `agent-roles.md` in `docs/development/README.md`, CHANGELOG; `make bundles`, `make skill-inventory`, `make validate`, `make validate-spine`. **Accept:** all green.
- [x] 3.9 Acceptance: `implementer.feature` and `code-reviewer.feature` (diagnostics) by hand. **Accept:** the results are in `evidence/acceptance.md`.

## 4. Enforcement for subagents (closes #441; #327 and #446 in part)

- [x] 4.1 Stage start as 2.1. Scenarios first: `tests/features/role-inventory.feature`, the wrapped poll and `pkill -f` in `implementer.feature`, and *The rules arrive in the brief* replaced in both agent files. Spike, at most one session, with a throw-away hook: what is `agent_type` in a fork; does `dangerouslyDisableSandbox` stand in `tool_input`; is `SubagentStart` text in the subagent's transcript; does `PreToolUse` context reach a subagent's model in Orca (seen headless only), and does it stand in the transcript there (T-6). **Accept:** the answers with the raw hook input in `evidence/spike-hooks.md`, private text removed; a "no" takes, in order, `plan-tables.md#rows`, `design.md#error-matrix`, `plan-tables.md#t-4-what-the-audit-prints-d-12`, or one line in `navigator.md` that a subagent's bypass warning shows in the audit only.
- [x] 4.2 `no-poll-loops`: the argument of `bash -c`, `sh -c` and `zsh -c` is read as a command, and `env`, `nohup` and `sudo` are skipped, test-first (`design.md#invariants`, INV-2; the set is `plan-tables.md#how-a-command-matches`). **Accept:** every shape denied bare is denied wrapped; quoted text of `echo` and `grep` stays allowed.
- [x] 4.3 `rules-first`: the `SubagentStart` hook, test-first; the builder card's Rules line; item 5 of `team-and-briefs.md`; `hooks.yaml` (`design.md#d-11-rules-at-a-subagents-start-dec-16`). Depends on 4.1. **Accept:** the test cases of T-7; the card has at most 2,048 bytes.
- [x] 4.4 `agent_audit.py agents`, test-first; the typed command in `rule-steward`'s report (`design.md#d-12-one-audit-script-dec-18`). **Accept:** on a made transcript every column of `plan-tables.md#t-4-what-the-audit-prints-d-12` has a known count; no prompt text is printed.
Tasks 4.5 to 4.10: moved to [`role-rules`](../role-rules/inputs/seed.md) (re-planned 2026-12-13).

## 5. Close (re-planned 2026-12-13; waits for nothing)

- [x] 5.1 Split: move the parts of the `role-inventory` delta (and of any other delta) that only 4.6 and 4.7 implement into `openspec/changes/role-rules/specs/`; leave in this change only what stages 2 to 4.4 built; move nothing else (`spec-stewardship`). **Accept:** every requirement left in this change's `specs/` has a test or a `@manual` scenario on `develop`; `make validate-spine` green.
- [x] 5.2 Docs for what 4.2 to 4.4 shipped, where missing: `docs/development/hooks.md` (wrapped poll, rules at subagent start), CHANGELOG. **Accept:** `make validate` green.
- [x] 5.3 Task 2.11 closes as recorded (proof 2 fails with superpowers on; the owner's decision: cut further in a follow-up EPIC); proof 3 run by hand if not yet. **Accept:** `evidence/acceptance.md` says so.
- [x] 5.4 Archive (`spec-stewardship`). **Accept:** the change is under `openspec/changes/archive/`; `make validate`, `make validate-spine` green.

## Roadmap

| Stage | Waits for | Who waits for it |
|---|---|---|
| 2 | nothing; the scenarios are signed off (2026-12-13) | `orchestrate-external-skills` when it lands second (DEC-11) |
| 3 | pull request 442, or a rebase | stage 4; `delivery-economy` reads path, schema and role lookup |
| 4, tasks 4.1 to 4.4 | stage 3 | |
| 5, close | nothing | `role-rules` reads the archived design |

Tasks 4.5 to 4.10 and the switch to deny: the EPIC `role-rules`, after `workflow-engine` is archived.

## Verification

- Per stage: `make validate` and `make validate-spine` green;
  `npx --yes @fission-ai/openspec@1.4.1 validate agent-runtime --strict` passes.
- At the end: proofs 2 to 7 of the EPIC each have an entry in `evidence/acceptance.md`.
- Edges: a project agent with no role (test of 4.6); an unattended run with no lead (tests of 2.6 and 4.6).
