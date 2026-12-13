# Seed: agent runtime, "Agents do the right thing" (change id `agent-runtime`)

**Secondary input, never groomed.** Seeded 2026-12-11 from the lead's briefing to the shaper, after
the owner accepted the four stages as a direction. The primary truth will be `proposal.md`. The
owner's ordering: highest impact first; this EPIC comes before `delivery-economy` (shaped in a
parallel session), whose builder briefs and hooks will use the role inventory this EPIC produces.

## Intent (the owner, via the lead)

Make the agents do the right thing at run time: the right skills fire, the right tools and models
are used per role, subagents obey the rules and guards, and nothing that observes without helping
stays in the catalogue.

## The four stages proposed by the lead (accepted as a direction, open to questions)

1. **Retire the `meaningfy-navigator` bundle.** Owner decided to retire it. Reach, as the lead
   listed it: `mods/navigator`; its `bundles.yaml` entry (`meaningfy-navigator`, `mods: [navigator]`);
   the `*.workflow.json` files only the navigator reads; about 12 skill-text mentions (epic-delivery
   `stage-loop.md` band and accept and `fixer_max_red_runs`, guardrails, spec-stewardship,
   test-strategy cross-cutting and shaping, CHK-137, CHK-141, CHK-142); `hooks.yaml` entries;
   `tools/repo_lint`, `tools/bundle_gen`, about 6 tests, `tests/features/navigator-follows-the-work.feature`,
   `docs/environment/navigator.md`, `docs/development/mods.md`. OPEN, owner not yet answered: which
   navigator duties move into stage 4. The lead recommends moving the strict-spawn guard and the
   archive check (CHK-137), and dropping the band, the phase-gate warnings and the workflow files.
   Removing a bundle is breaking for installers (CHANGELOG, version bump per `meaningfy-release`).
2. **Triggers.** #445 (descriptions overflow the listing budget; overlaps the active change
   `evaluate-catalogue` batch A; the lead proposes moving #445 here and letting `evaluate-catalogue`
   measure after), #447 (`rule-steward` never triggers), #448 (bring superpowers TDD, debugging and
   verification into skillery; drop its start-up hook).
3. **One machine-readable inventory per role.** #327 (backbone: tools per activity and role, hooks
   enforce the hard rows), #446 (model and effort per role; no spawn inherits Opus), #449 (routing
   names the LSP that no agent can call; route to Serena; scaffold `[tool.pyright]`).
4. **Enforcement for subagents.** #441 (rules reach subagents only by brief; guard hooks miss
   wrappers).

## What the issues say (read in full on 2026-12-11; each is an OPEN issue)

- **#445 (defect, 3.25.0).** About half of the 55 skillery skills had no use in a week; many were
  listed name-only, with no description. Descriptions run 353 to 1,053 characters, about 34,000
  characters in skillery alone. ASSUMED, not checked: the skill listing has a size budget past which
  skills show name-only. Proposals: a skill `type` in frontmatter metadata (entry at 250 characters
  or fewer with the triggers first; reference with a one-line description; procedure with
  `disable-model-invocation: true`); a CI check that the sum of descriptions stays under the budget
  and each entry skill under its cap; maybe `context: fork` with a `model:` for heavy procedure
  skills; move "Boundary & Related Skills" text out of descriptions. First step: confirm the budget
  in the Claude Code docs. Related: #410.
- **#447 (defect).** `rule-steward` had 0 uses; it fires only from the weekly vault review
  (`vault-planning`, also 0 uses); nothing schedules either. Proposals: ship a ready `/schedule` or
  cron definition and mark it `disable-model-invocation: true`; a one-line nudge when `rulebook load`
  finds the last steward report older than 7 days; decouple it from `vault-planning`; the same
  nudge for `session-retrospective` after an archive. Related: #441, #388.
- **#448 (request).** superpowers' `SessionStart` hook injects `using-superpowers` ("even a 1 %
  chance ... you MUST invoke it") and contradicts the global routing's economy rule. 3 of 15
  superpowers skills were used in the week (`systematic-debugging`, `test-driven-development`, one
  `brainstorming`). Preferred: bring `test-driven-development`, `systematic-debugging` and
  `verification-before-completion` into skillery (licence permitting, or thin wrappers) and drop
  superpowers from the recommended install. Alternative: keep it installed and document the
  override. Claude Code cannot disable one plugin's hook without disabling the plugin. Bundle:
  meaningfy-core and the recommended-install docs. Related: #210.
- **#327 (request, status of 2026-11-22).** Delivered: the `quiet-tools` mod (warns on shell reads);
  `no-shell-edits` and `no-poll-loops`; `implementer` and `code-reviewer` name their tools exactly;
  `make lint` holds every agent's `model:` to `skills/guardrails/assets/model-matrix.json`. Open:
  (1) the data file and the rendered table, (2) the role lint of `tools:`, (3) mods reading one data
  file, (4) gating the sandbox bypass, (6) the per-subagent write and bypass count, (7) Serena names
  checked (`activity-tools.md` still names `serena_repl`). Decisions owed: (a) the bypass gate denies
  or warns; (b) the role lint covers project agents or skillery's only; (c) appetite (MEDIUM
  suggested for 1, 2, 3, 7; 4 and 6 as a second stage). Related: #446, #449, #186.
- **#446 (request).** The Opus main thread carried about 70 % of a week's cost; Opus made 36 % of
  subagent calls and 61 % of subagent cost; Haiku 12 calls. Probable cause: spawns that name no
  skillery agent (`general-purpose`, `Explore`, forks) inherit the lead's model; no agent sets
  `effort:`. Proposals: every spawn names a skillery agent or passes `model`; a fork only when the
  full context is needed; a model and effort row per role in `guardrails`; `effort:` in agent
  frontmatter; the lead delegates mechanical runs; a cost-by-model query in `session-retrospective`.
  Natural home: two columns of #327's data file.
- **#449 (defect).** The global routing names the LSP; 0 `LSP` calls, about 170 Serena calls in a
  week; no skillery agent holds `LSP`; pyright had no venv block in the two repositories checked.
  Owner decided: Serena; the LSP plugins are uninstalled. Proposals: replace the LSP clause in the
  global routing; `project-setup` scaffolds `[tool.pyright]`; give `implementer` and `code-reviewer`
  `mcp__serena__get_diagnostics_for_file` (only `team-lead` has it).
- **#441 (defect).** From 890 subagent transcripts: hooks reach subagents; `AGENTS.md` and
  `CLAUDE.md` reach every building and general-purpose agent; each agent's own skill preloads. Fails:
  rules reach a subagent only if the lead pastes them (briefs carrying rules: implementer 65 %,
  code-reviewer 62 %, general-purpose 30 %, checker 20 %); `no-poll-loops` is bypassed inside
  `bash -c` and `timeout`; guards that exist only as brief text were broken (a full test lane run by
  hand 70 times by 51 implementers; `pkill -f` 8 times). Proposals: a `SubagentStart` hook (or the
  agent definitions) injects `rules.py load --activity <a> --brief`; `no-poll-loops` matches inside
  wrappers; PreToolUse hooks for builder roles block `pkill -f`/`killall` and the lanes a repository
  names as lead-only (a per-repository list, as #360 proposes); optionally the audit script as a
  `rule-steward` check.

## Repository facts read for the questions

- `bundles.yaml` has the bundle `meaningfy-navigator` (`skills: []`, `agents: []`, `mods: [navigator]`);
  `bundles/meaningfy-navigator/` and `.claude-plugin/marketplace.json` are generated by `make bundles`.
- `hooks.yaml` has four navigator ids: `navigator-strict-commit`, `-archive`, `-spawn`, `-reminder`
  (provenance epic-delivery, spec-stewardship, guardrails, epic-delivery).
- Workflow files: 9 under `skills/*/assets/workflows/` (modelling, architecting, sales, epic-shaping,
  release, documentation, devops, contract, epic-delivery) and 2 under `docs/navigator/`
  (epic-delivery, documentation). The lead named five skills; `sales-operations`, `contract-practice`,
  `technical-writing` and `epic-delivery` also carry one. `tools/repo_lint/lint.py`,
  `tools/bundle_gen/gen.py` and `docs/development/workflows.md` read them.
- Living specs about the navigator: `session-navigation`, `workflow-definitions`, `drift-detection`;
  mentions in `catalogue-governance`, `epic-delivery`, `subagent-dispatch`, `distribution`,
  `catalogue-architecture`, `epic-shape` and others.
- `skills/guardrails/assets/model-matrix.json` already maps 13 roles to a model; agents under
  `agents/` pin `model:` (opus for lead and author roles, sonnet for builder, reviewers, checker,
  ops-watch, proposal-writer, sales-agent, adversarial-reader). `skills/guardrails/references/activity-tools.md`
  is the prose table; the living spec `activity-tools` holds its requirements. Mods present:
  `lawyer-refusals`, `navigator`, `no-poll-loops`, `no-shell-edits`, `quiet-tools`, `rules-first`.
- Active changes in `openspec/changes/` (not archive): `evaluate-catalogue`, `orchestrate-external-skills`,
  `generic-task-test-profiles`, `commercial-portfolio`, `example-spine-roundtrip`.
  `evaluate-catalogue` batch A rewrites long descriptions on Haiku, starts after D and R2 are
  delivered. `orchestrate-external-skills` adds an orchestrator skill (24 KB budget, DEC-11) and says
  "no change to the navigator".
- Catalogue version 3.25.0 (`VERSION`).

## Not in this seed

The seed is not a design. How the data file is shaped, the hook mechanics and the measurement
method belong to the PLAN.
