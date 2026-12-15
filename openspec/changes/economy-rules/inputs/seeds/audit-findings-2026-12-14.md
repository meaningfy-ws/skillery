# Skillery audit findings

Dec 14, 2026 · @Eugeniu Costetchi

Audit of the Skillery repository (meaningfy-ws/skillery, commit 3d708af) against the requirements in the Skillery token economy handbook.

## Summary

No bundle is complete yet. The repository is well governed (its own lint passes, with 127 advisory notes), but none of the economy, opponent or iteration requirements is in its schema, and no scenario exists. Devops is closest; consulting and vault-assistant are furthest.

| Bundle | Skills / agents | C1 role and deps | C2 methodologies | C3 agents per iteration | C4 models and limits | C5 unattended | C6 proves itself |
| --- | --- | --- | --- | --- | --- | --- | --- |
| core | 16 / 2 + 4 mods | Partial | Partial | Partial | Partial | Partial | Partial |
| building | 14 / 6 | Partial | Partial | Missing | Partial | Partial | Partial |
| architecture | 5 / 2 | Partial | Partial | Partial | Partial | Missing | Partial |
| consulting | 3 / 0 | Partial | Missing | Missing | Missing | Missing | Partial |
| sales | 7 / 2 | Met | Partial | Partial | Partial | Met | Partial |
| devops | 4 / 3 | Partial | Partial | Met | Partial | Met | Partial |
| legal | 1 / 1 + 1 mod | Partial | Partial | Met | Partial | Partial | Partial |
| navigator | 0 / 0 + 1 mod | Met | n/a | n/a | n/a | Partial | Met |
| vault-assistant | 9 / 0 | Partial | Missing | Missing | Missing | Partial | Partial |

Method: a script read every `SKILL.md`, agent file, workflow file, `bundles.yaml`, `dependencies.yaml` and `tests/trigger_probes.yaml`; the repository's own `python -m tools.repo_lint` was run; the verdicts on methodologies and agents were judged by reading them. Proposed types are a heuristic (a workflow file means methodology, `invocation: reference` means policy, the rest practice) and need confirming.

## Cross-cutting findings

| Id | Finding | Evidence | Requirement |
| --- | --- | --- | --- |
| F-1 | No skill declares a type | 0 of 59; heuristic split: 9 methodology, 9 policy, 41 practice; 15 also ship templates or scripts | SK-1 |
| F-2 | No workflow phase names an opponent, what it loads, or the next session | 0 of 50 phases in 9 workflows; all phases have *succeeds*/*fails* criteria; only `epic-delivery` has a `reviews` block | SK-7, SK-5 |
| F-3 | Review profiles are rare | 3 of 59 skills: `contract-practice`, `executive-communication`, `proposal-writing` | SK-5, R2 |
| F-4 | Lead agents span a whole activity | `team-lead` stops when the change is archived; `epic-planner` at the closing round; `release-manager` and `technical-writer` at the whole deliverable; `devops-engineer` names no stop | BU-5 |
| F-5 | Workers carry MCP tools they rarely need | `implementer` 7 MCP tools, `lawyer` 6, `code-reviewer` 4, `team-lead` 4; each definition loads into every session | BU-5, CO-5 |
| F-6 | Opponents run as general-purpose subagents | `role-inventory.json` declares 10 roles with no agent, among them `attack`, `gate-run-1`, `gate-run-2`, `spec-delta`, `fixer`, `reviewer-merged` (the lint reports it); general-purpose spawns cost about 39k setup against 20k | BU-4, C4 |
| F-7 | Dependencies reach beyond `requires`, in cycles | 39 skills name skills of bundles they do not require (many in *Related*); building requires architecture and architecture names building skills; sales requires consulting and consulting names sales skills; `requires` is not rendered into the installed `plugin.json` | BU-2, SY-4 |
| F-8 | No scenarios; six skills have no trigger probe | No `tests/scenarios/`; no probe for `rule-steward`, `session-retrospective`, `vault-daily`, `vault-promote`, `vault-setup`, `vault-tidy`, although the lint reports full coverage | SK-11, C6 |
| F-9 | Size: 36 skills over the 6 KB lean body target, 5 exempt from the 24 KB budget | Largest: `epic-planning` 14.8 KB, `guardrails` 15.0, `epic-delivery` 14.6 with 41.8 KB of references, `sales-pipeline-custody` 13.5, `vault-conventions` 13.2; `test-strategy` has 86.5 KB of references | SK-3, CO-5 |
| F-10 | Models are named only in agents and `role-inventory.json` | `2 skills mention a model (guardrails, session-retrospective`); methodologies do not say which model runs each phase | SK common 5 |
| F-11 | R1 conflicts in the adversarial reader | `guardrails` `references/adversarial-reader.md`: the owner confirms criteria before drafting (§3); scheduled runs skip the reader (§4); one role per piece (§1) | R1, R2 |
| F-12 | Navigator keeps one session across stages | `docs/environment/navigator.md`, *Keeping the session lean*: no fresh session at a stage merge inside an open EPIC | Iteration contract |

## Per-bundle findings

### core (16 skills, 2 agents, 4 mods)

- **CO-1 Partial.** Requires nothing, but 10 core skills name skills of other bundles (`guardrails` names `epic-delivery`, `sales-pipeline-custody`; `skill-orchestration` names eight). Most are examples or routing; each needs to be soft (*Related*) or removed.
- **CO-2 Missing.** No type field, no `opponent`, `loads` or `next` in the workflow schema.
- **CO-3 Partial.** The lint and mods are in the repository root and core; no scenario runner.
- **CO-5 Partial.** Core SKILL bodies total about 106 KB; `guardrails` 15.0 KB, `test-strategy` 9.8 KB plus 86.5 KB of references (`inventory.md` alone 49 KB).
- **CO-6 Partial.** `technical-writing` owns the documentation methodology inside core; justify it as cross-cutting or move it.
- **R1 and R2.** `guardrails` holds the four-eyes rule (§5) and the adversarial reader, but neither R1 nor the meta principle; F-11 conflicts apply.
- **Agents.** `technical-writer` (lead) stops when the whole document set is written; `adversarial-reader` (delegated) is a good opponent shape.
- **Probes.** `rule-steward` has none.

### building (14 skills, 6 agents)

- **C1.** Requires architecture; names `decision-package` (consulting), `vault-conventions` (vault-assistant), devops skills; core implicit.
- **C2.** Three workflows. Delivery has lead, workers and opponents; shaping's attack and gate runs are general-purpose subagents (F-6); release's opponent is a human four-eyes review of the release PR.
- **C3 Missing.** Lead agents span the activity (F-4).
- **C4.** Models in agents and the role inventory; structural limits in the `reviews` block and `session-thresholds.json`; `epic-delivery` exempt from the 24 KB budget.
- **C5.** Delivery's unattended rule exists; no Orca binding.
- **C6.** No probe for `session-retrospective`; no scenarios.

| Agent | Kind, model | Fit with short iterations | Change |
| --- | --- | --- | --- |
| `team-lead` | Lead, Sonnet | "Stop when the change is archived"; compacts and starts the next stage in the same session; preloads five skills | Goal = one stage merged; loads `epic-delivery` only; `spec-stewardship` in the close session |
| `epic-planner` | Lead, Opus | Seeds to gated PLAN in one session | Two iterations: shape (ends at saved `proposal.md`), plan (ends at the closing round) |
| `implementer` | Delegated, Sonnet, medium | One task, narrow input; refuses to commit | Accept a bundled task list; commit on the stage branch as an Orca worker |
| `checker` | Delegated, Sonnet, low | Good shape | Becomes the narrow verifier: fix diff and accepted findings |
| `code-reviewer` | Delegated, Sonnet | Good shape | Correctness lens absorbs traceability |
| `release-manager` | Lead, Sonnet | Release is one goal | Add goal and done condition per phase |

### architecture (5 skills, 2 agents)

- **C1.** No `requires`, yet `architecture` and `conceptual-modelling` name `epic-planning`, `epic-delivery`, `cosmic-python`, `project-setup` (cycle with building, F-7).
- **C2.** Two workflows with criteria and gates; opponent is evidence (walkthrough, spike) and a human domain expert, no agent attacks an ADR or a model first.
- **C3 Partial.** Both leads stop at an agreed artefact, closer to one goal per session.
- **C5 Missing.** No unattended rule.

### consulting (3 skills, 0 agents)

- **C2 Missing.** No workflow; `decision-package` produces a paid deliverable with no opponent and no review profile.
- **C3 Missing.** No agents.
- **C1.** Names sales skills while sales requires consulting (cycle).
- **C6.** Only bundle with an eval suite folder (`tests/evals/meaningfy-consulting`).

### sales (7 skills, 2 agents)

- **C2 Partial.** Sales workflow is provisional with no gates. `proposal-writing` has a review profile from the recipient's side only; `estimation` has no opponent; no opponent checks margin, risk and delivery feasibility for Meaningfy.
- **C5 Met.** `sales-agent` is scheduled and asks the owner only through decision cards.
- **F-9.** `sales-pipeline-custody` 13.5 KB, exempt from the budget.

### devops (4 skills, 3 agents)

- **Closest to complete.** Nine-phase workflow with a consent gate; `infra-reviewer` is a real opponent agent; `ops-watch` runs scheduled under an unattended-action policy; dedicated tests (`test_devops_*`).
- **Gaps.** Opponent not in the schema; `devops-engineer` names no stop condition; requires consulting but names building skills (`ci-cd-delivery`, `meaningfy-release`, `spec-stewardship`).

### legal (1 skill, 1 agent, 1 mod; not installed in this session)

- **C2 Partial.** Contract workflow provisional, no gates. Its review profile has one reader, opposing counsel; no read per party and none from Meaningfy's own side.
- **C3 Met.** `lawyer` stops when the PR is open; it never sends, signs or registers without confirmation (R1-compliant on irreversible steps). Carries 6 MCP tools.
- **C1.** Names `proposal-writing` and `sales-conversations` without requiring sales.

### navigator (1 mod)

- **Strong engine, heavy test suite** (about 40 test files under `mods/navigator`).
- **Gaps.** Reads no `opponent`, `loads` or `next`; keeps one session across stages (F-12); Claude Code only, so Codex workers run without it.

### vault-assistant (9 skills, 0 agents)

- **C2 Missing.** `vault-project`, `vault-resume` and `vault-capture` form a project lifecycle with no workflow file.
- **C1.** The external Obsidian plugin is named in the description; check it is in `dependencies.yaml`.
- **C6.** Four skills have no probe (`vault-daily`, `vault-promote`, `vault-setup`, `vault-tidy`).

### Opponent coverage (R2) by activity

| Activity | Proponent | Opponent today | Gap |
| --- | --- | --- | --- |
| Code delivery | Implementer | Code reviewer, adversarial tester, checker | Over-covered: three reads of one diff |
| PLAN | Epic planner | Attack step and clarity gate | Opponents run as general-purpose subagents |
| Documentation | Technical writer | Cold reader | None |
| Infrastructure change | Devops engineer | Infra reviewer | Not in the schema |
| Offer and SoW | Proposal writer | Adversarial reader, recipient's view | No opponent for Meaningfy's side: margin, risk, delivery feasibility |
| Estimation | Estimator | None | Opponent that attacks the numbers and the contingency |
| Decision Package | Consultant | None | Opponent from the client board's view |
| Contract | Lawyer | Adversarial reader as opposing counsel | One read per party; Meaningfy's own side |
| Architecture | Architect | Walkthrough and spike | An attack on each ADR |
| Conceptual model | Modeller | Domain expert, a person | An agent opponent before the expert's time is spent |
| Release | Release manager | Human review of the release PR | None needed beyond the schema entry |

## Per-skill checklist

Every skill also lacks the type field (F-1), so the gap "type field only" means nothing else was found. "Over 8 KB" uses the handbook's proposed budget (the repository's lean target is 6 KB). "Undeclared refs" counts skills of other bundles the skill names that its bundle does not require; many are *Related* mentions to sort into hard or soft. "Scenario" applies to skills that produce a deliverable.

| Skill | Bundle | Proposed type | Body KB | Refs KB | Review profile | Probes | Workflow | Main gaps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `architecture` | architecture | methodology | 8.4 | 16.1 | no | 2 | architecting (5 phases) | over 8 KB, phase opponent, loads, next, 5 undeclared refs, scenario |
| `conceptual-modelling` | architecture | methodology | 7.7 | 5.0 | no | 2 | modelling (4 phases) | phase opponent, loads, next, 4 undeclared refs, scenario |
| `formal-reasoning` | architecture | practice + template | 9.0 | 14.2 | no | 3 | - | split template, over 8 KB, review profile, 3 undeclared refs, scenario |
| `linkml-engineering` | architecture | practice | 6.0 | 17.3 | no | 1 | - | review profile, 2 undeclared refs, scenario |
| `modelling-conventions` | architecture | policy | 4.6 | 9.0 | no | 1 | - | 1 undeclared ref |
| `bdd-gherkin` | building | practice | 5.5 | 0.0 | no | 3 | - | review profile, scenario |
| `ci-cd-delivery` | building | practice | 7.3 | 11.8 | no | 2 | - | review profile, 2 undeclared refs, scenario |
| `clarity-gate` | building | practice | 3.8 | 3.6 | no | 2 | - | review profile, scenario |
| `cosmic-python` | building | practice | 7.1 | 17.4 | no | 3 | - | review profile, scenario |
| `epic-delivery` | building | methodology + template | 14.6 | 41.8 | no | 7 | epic-delivery (4 phases) | split template, over 8 KB, phase opponent, loads, next, scenario |
| `epic-planning` | building | methodology | 14.8 | 7.7 | no | 7 | epic-shaping (6 phases) | over 8 KB, phase opponent, loads, next, 1 undeclared ref, scenario |
| `meaningfy-code-review` | building | practice | 10.1 | 0.0 | no | 8 | - | over 8 KB, review profile, scenario |
| `meaningfy-release` | building | methodology | 7.7 | 7.0 | no | 3 | release (6 phases) | phase opponent, loads, next, scenario |
| `project-setup` | building | practice + template | 8.0 | 16.4 | no | 3 | - | split template, review profile, scenario |
| `session-retrospective` | building | practice | 7.6 | 13.6 | no | 0 | - | trigger probe |
| `spec-stewardship` | building | practice | 5.4 | 0.0 | no | 1 | - | review profile, scenario |
| `stage-check` | building | policy | 2.7 | 0.0 | no | 1 | - | type field only |
| `test-suite-care` | building | practice | 6.5 | 10.6 | no | 2 | - | review profile, scenario |
| `ui-testing` | building | practice | 4.7 | 4.6 | no | 3 | - | review profile, scenario |
| `decision-package` | consulting | practice | 7.7 | 9.1 | no | 3 | - | review profile, 3 undeclared refs, scenario |
| `executive-communication` | consulting | practice | 10.0 | 3.4 | yes | 4 | - | over 8 KB, 6 undeclared refs, scenario |
| `semantic-consulting-coach` | consulting | practice | 8.3 | 23.6 | no | 4 | - | over 8 KB, 4 undeclared refs |
| `corpus-repository` | core | practice | 4.7 | 0.0 | no | 1 | - | 1 undeclared ref |
| `explanatory-writing` | core | practice | 6.0 | 7.7 | no | 3 | - | review profile, 2 undeclared refs, scenario |
| `guardrails` | core | policy | 15.0 | 9.4 | no | 8 | - | over 8 KB, 6 undeclared refs |
| `meaningfy-git-workflow` | core | practice | 6.8 | 1.4 | no | 3 | - | 3 undeclared refs |
| `meaningfy-voice` | core | policy | 2.4 | 5.9 | no | 3 | - | 3 undeclared refs |
| `rule-learner` | core | practice | 8.5 | 7.8 | no | 5 | - | over 8 KB, review profile, 2 undeclared refs, scenario |
| `rule-steward` | core | practice | 8.4 | 8.1 | no | 0 | - | over 8 KB, trigger probe, 2 undeclared refs |
| `rulebook` | core | practice + template | 6.8 | 17.6 | no | 2 | - | split template, 3 undeclared refs |
| `skill-orchestration` | core | practice | 6.9 | 11.5 | no | 3 | - | 8 undeclared refs |
| `skillery-feedback` | core | practice | 5.1 | 1.8 | no | 2 | - | 1 undeclared ref |
| `systematic-debugging` | core | practice | 3.4 | 0.0 | no | 1 | - | 1 undeclared ref |
| `technical-writing` | core | methodology | 6.7 | 1.3 | no | 5 | documentation (5 phases) | phase opponent, loads, next, 4 undeclared refs, scenario |
| `test-driven-development` | core | practice | 3.7 | 0.0 | no | 1 | - | 3 undeclared refs |
| `test-strategy` | core | practice | 9.8 | 86.5 | no | 6 | - | over 8 KB, 5 undeclared refs |
| `verification-before-completion` | core | practice | 3.4 | 0.0 | no | 1 | - | 1 undeclared ref |
| `writing-antipatterns` | core | policy | 8.5 | 14.4 | no | 2 | - | over 8 KB, 5 undeclared refs |
| `infrastructure-operations` | devops | methodology + template | 7.5 | 24.7 | no | 1 | devops (9 phases) | split template, phase opponent, loads, next, 4 undeclared refs, scenario |
| `infrastructure-security` | devops | policy + template | 6.7 | 16.9 | no | 1 | - | split template, 2 undeclared refs |
| `service-reliability` | devops | practice + template | 5.5 | 19.0 | no | 1 | - | split template, review profile, 1 undeclared ref, scenario |
| `stack-operations` | devops | practice + template | 6.3 | 18.2 | no | 1 | - | split template, review profile, 3 undeclared refs, scenario |
| `contract-practice` | legal | methodology | 9.1 | 0.0 | yes | 1 | contract (7 phases) | over 8 KB, phase opponent, loads, next, 2 undeclared refs, scenario |
| `estimation` | sales | practice | 5.1 | 2.0 | no | 2 | - | review profile, 1 undeclared ref, scenario |
| `proposal-writing` | sales | practice | 7.3 | 1.9 | yes | 4 | - | 1 undeclared ref, scenario |
| `sales-accounts` | sales | policy + template | 9.5 | 13.7 | no | 1 | - | split template, over 8 KB, review profile, scenario |
| `sales-conversations` | sales | practice + template | 6.5 | 17.9 | no | 2 | - | split template, review profile, scenario |
| `sales-operations` | sales | methodology + template | 7.0 | 17.5 | no | 1 | sales (4 phases) | split template, phase opponent, loads, next, 1 undeclared ref, scenario |
| `sales-pipeline-custody` | sales | policy | 13.5 | 22.6 | no | 1 | - | over 8 KB |
| `sales-qualification` | sales | practice + template | 8.5 | 14.0 | no | 1 | - | split template, over 8 KB, review profile, scenario |
| `vault-capture` | vault-assistant | practice | 4.2 | 0.0 | no | 4 | - | review profile, scenario |
| `vault-conventions` | vault-assistant | policy | 13.2 | 8.0 | no | 2 | - | over 8 KB, 1 undeclared ref |
| `vault-daily` | vault-assistant | practice | 6.9 | 1.4 | no | 0 | - | review profile, trigger probe, scenario |
| `vault-planning` | vault-assistant | practice | 6.6 | 2.4 | no | 1 | - | review profile, scenario |
| `vault-project` | vault-assistant | practice | 4.8 | 0.0 | no | 4 | - | review profile, 1 undeclared ref, scenario |
| `vault-promote` | vault-assistant | practice | 3.4 | 0.0 | no | 0 | - | trigger probe |
| `vault-resume` | vault-assistant | practice | 2.9 | 0.0 | no | 1 | - | type field only |
| `vault-setup` | vault-assistant | practice + template | 7.2 | 13.8 | no | 0 | - | split template, trigger probe, 1 undeclared ref |
| `vault-tidy` | vault-assistant | practice | 4.6 | 0.0 | no | 0 | - | trigger probe |

## Change list, ordered by payoff

The first two groups carry most of the token savings; the rest make the requirements checkable.

### 1. Session span and the coding methodology (building, core, navigator)

- [ ] `epic-delivery` *Sessions*: replace "one session runs an EPIC from its first stage to its archive" with one session per stage, resumed from `handover.md`; the merge ends the session.
- [ ] `guardrails` §6: remove "a stage merge is a compaction, not a fresh session"; a merged PR is a task boundary; end the turn instead of waiting (`idle_reset_minutes` 60 exceeds the cache lifetime).
- [ ] Navigator: offer a fresh session at a stage merge and at a phase exit (F-12).
- [ ] `team-lead` agent: goal = one stage merged; load `epic-delivery` only; `spec-stewardship` in the close session.
- [ ] `epic-planner` agent: two iterations, shape then plan.
- [ ] `epic-delivery` *The team*: the lead reads reports and `diff --stat` only; drop the spot-check and the light-chore exception.
- [ ] `epic-delivery` *Authority*: default merge policy `merge-on:` `local-gates, CI advisory (owner, 2026-12-14);` full gates once per stage, quiet, verdict and exact failures only. Planned as the EPIC stage-sessions.

### 2. Fewer fresh contexts per stage (building)

- [ ] `stage-loop.md` Build: one builder takes a stage's small tasks in sequence; builders commit on the stage branch; `implementer` accepts a task list.
- [ ] `stage-loop.md` Prepare and Build: drop both per-stage `impact` runs; `epic-planning` step 6 pastes its impact lines into `tasks.md`.
- [ ] `stage-loop.md` Decide and fix: one fixer per stage.
- [ ] `stage-loop.md` Check: replace the full checker with a narrow verifier of fixes and accepted findings at MEDIUM and up; `checker` and `stage-check` become that verifier; `meaningfy-code-review`'s correctness lens absorbs traceability.
- [ ] `stage-loop.md`: remove the tester sort; `team-and-briefs.md` tester brief writes only missing tests, in the feature file.
- [ ] Docs stage: cold reader and docs gate, no code review set.
- [ ] `epic-planning` steps 7–8: attack and gate run 1 on Sonnet with agents of their own (F-6), not general-purpose subagents.
- [ ] Worker diet: `implementer`, `code-reviewer`, `team-lead`, `lawyer` load only the MCP servers they use (F-5).
- [ ] `test-strategy`: `references/inventory.md` (49 KB) is never loaded in delivery; builders read only `references/software.md`.
- [ ] `epic-delivery.workflow.json`: collapse the identical LARGE, VERY LARGE and HUGE review entries into one.

### 3. Schema and lint (core, navigator)

- [ ] Workflow schema: add `opponent`, `loads` and `next` per phase; navigator reads them; lint requires them (F-2).
- [ ] Frontmatter: add `type: methodology | practice | policy | template`; lint checks it (F-1).
- [ ] Lint: every deliverable-producing practice has a `## Review profile` (F-3).
- [ ] Render `requires` into each `plugin.json`; declare core explicitly; lint hard references against `requires` and `dependencies.yaml` (F-7).
- [ ] Add `tests/scenarios/` and a runner with Langfuse tracing; one scenario per methodology to start (F-8).
- [ ] Probes for the six skills without one.

### 4. Opponents and decision policy (core, sales, consulting, legal, architecture)

- [ ] `guardrails`: add the meta principle, R1 and R2; fix the three adversarial-reader conflicts (F-11).
- [ ] `estimation`, `decision-package`: review profiles and opponents.
- [ ] `proposal-writing`: add Meaningfy's-side opponent (margin, risk, delivery feasibility).
- [ ] `contract-practice`: one read per party and one for Meaningfy's side; gates for the contract workflow.
- [ ] `architecture`: an attack on each ADR before Accepted; `conceptual-modelling`: an agent opponent before the domain expert.

### 5. Splits and size

- [ ] Split mixed skills: templates of `epic-delivery`, `project-setup`, `rulebook`, the devops and sales skills move to template skills or scripts (15 skills).
- [ ] Bring the largest bodies down: `guardrails`, `epic-planning`, `epic-delivery`, `sales-pipeline-custody`, `vault-conventions`.
- [ ] Core: decide whether `technical-writing`'s documentation methodology stays in core (CO-6).

### 6. Missing methodologies and agents

- [ ] Consulting: a Decision Package workflow with lead and opponent.
- [ ] Vault-assistant: a project-lifecycle workflow for `vault-project`, `vault-resume`, `vault-capture`.
- [ ] Devops: a stop condition for `devops-engineer`.
