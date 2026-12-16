# Q&A record: workflow-contract

Secondary, preserved, never groomed. The owner was away ("ask me nothing, I trust your decisions");
under R-0027 every question was answered by the planner's recommendation, to be validated by the
owner (tasks.md, Open todos). Cross-cutting decisions X-1 to X-10
(`../../economy-rules/inputs/cross-cutting-decisions.md`) are binding and are cited, not re-asked.

## Inputs read (2026-12-15)

- `proposal.md` (SLICED, with "Open for shaping"); `specs/workflow-definitions/spec.md` (stub).
- `../economy-rules/inputs/`: `seeds/token-economy-handbook-2026-12-14.md` (End-to-end workflow,
  Iteration contract, Skillery-wide rules R1 and R2, Where workflows live, What each type adds, CO-2,
  C2, C4, the deterministic linter, LI-6); `seeds/audit-findings-2026-12-14.md` (F-2, F-10, F-12);
  `reaudit-2026-12-15.md` (2.10 and 3.1 open, F-12 partial: code fixed, doc stale);
  `slicing-qa.md`; `cross-cutting-decisions.md`; `../economy-rules/design.md` (SK-4 to SK-7, SK-12,
  R2 in `requirements.yaml`).
- `../lint-contract/design.md` ("The check contract"), `../lint-contract/proposal.md`, `tasks.md`.
- `../agent-contract/proposal.md` (sibling, owns `agent.schema.json`).
- `docs/development/roadmap.md`, `mods.md` (Workflow files), `docs/environment/navigator.md`
  (Keeping the session lean, l.194-212).
- Code: `mods/navigator/lib/workflow.ts` (hand-written validator: `workflowError`, `phaseError`,
  `reviewError`, `parseWorkflow`, `resolveWorkflows`), `types.d.ts` (`Phase`, `Workflow`, `Review`,
  `NavState.offer`), `lib/hygiene.ts` (`offer`, `fresh_offer_at`), `lib/lean.ts` (`eventsOf`,
  `lean`), `lib/repo-reads.ts`, `lib/change.ts`; `tools/repo_lint/lint.py` (`workflow_lead`,
  `workflow_criteria`); `tools/bundle_gen/gen.py` (`MOD_DATA`); the 9 default workflow files (50
  phases) and the 2 repository overrides in `docs/navigator/` (both `extends`, no own phases);
  `skills/guardrails/assets/role-inventory.json` (19 roles); `session-thresholds.json`;
  `requirements-dev.txt`, `.github/workflows/validate.yml` (`pip install pyyaml pytest`).
- GitNexus impact (index 64 commits behind HEAD, indicative): `workflowError` HIGH, `parseWorkflow`
  LOW, `reviewError` LOW, `offer` CRITICAL, `eventsOf` CRITICAL (both sit on every hook path through
  `lean`), `readChange` LOW, `workflow_criteria` UNKNOWN (no resolved caller; it is listed in
  `ALL_CHECKS`).

## Findings that shaped the EPIC

- **The fresh offer at a phase exit already exists** (`fresh_offer_at: [pr-merged, phase-left]`,
  session-navigation requirement "offers a fresh session at a stage merge and a phase exit"); the
  navigator doc still says a stage merge offers none (F-12 doc stale). What is missing is *which*
  session comes next, and a way to say two phases share one session (the handbook's session table
  joins explore..propose and design..revise).
- **`NavState.offer` has no reader** in `mods/navigator` besides its reducer (text search,
  2026-12-15); the offer may never be shown. Recorded as A-1; dropped in round 3 with DEC-12.
- **The criteria precedent** (`workflow-definitions`, "Every workflow phase declares how it succeeds
  and fails"): required in default files by the lint, optional and shape-checked in repository
  overrides by navigator. The new fields follow it, so no override breaks.
- The navigator validator holds cross-field rules JSON Schema cannot state (lens groups equal
  reviewers, gate references exist); they stay navigator's.

## Round 1 (2026-12-15): the proposal's open list

## Q: Where is the schema, and how does navigator, a separate bundle, read it?
- Asked because: proposal "Open for shaping" 1; X-2 fixes the path.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate:
  `skills/guardrails/assets/schemas/workflow.schema.json` (X-2). Navigator does not load it at run
  time: its hand-written validator stays and a test pins it to the schema through a shared case file
  and the key sets — because a run-time JSON Schema engine in TypeScript is a dependency and a
  rework (X-10), and the pin gives the same guarantee; rejected: copying the schema into
  `bundles/meaningfy-navigator/data/` at `make bundles` (nothing would read it), a declared bundle
  dependency on core.
- → DEC-2

## Q: What does `loads` name?
- Asked because: proposal "Open for shaping" 2; cards do not exist yet (`policy-cards`).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: a non-empty list of
  entries, each a skill name or `<skill>/<path>` to a file inside that skill (a reference file now,
  a card later); each resolves to a `skills/` folder or file, or to an external skill declared in
  `dependencies.yaml` — because a short session must read files, not only skills, and one string form
  covers both; rejected: skills only (forces loading whole skills), a separate `cards` key.
- → DEC-3

## Q: What is the `next` trigger vocabulary?
- Asked because: proposal "Open for shaping" 3; Orca reads it later (`orca-binding`).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: a closed enum
  `continue | developer | merge | ci | schedule | webhook | none`; `continue` keeps the next phase in
  the same session (the handbook's session table), `none` ends the workflow; Slack, Linear and mail
  arrive in Orca as `webhook` or `developer`. `next` is a list of `{trigger, phase, when}`; `when` is
  required when the list has more than one entry (the delivery stage loop: another stage, or accept)
  — because one object cannot express the loop and Orca needs the target; rejected: free text, a
  single object.
- → DEC-4

## Q: What does `opponent` name: an agent, a role, or a person?
- Asked because: proposal "Open for shaping" 4; R2; `agent-contract` owns agents.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: exactly one of
  `{"role": <role id of role-inventory.json>}`, `{"human": <who>}` or `{"none_yet": <change id>}`,
  the last naming a change folder or a roadmap id that will fill it (`commercial-opponents`,
  `design-opponents`); the proponent is a role id — because a role maps to agents and a model in one
  place and an agent may play several roles; rejected: agent names (couples workflow files to
  `agent-contract`), free text.
- → DEC-5

## Q: Must repository overrides carry the new fields?
- Asked because: proposal "Open for shaping" 5; "BREAKING unless defaults apply".
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: no. Navigator accepts the
  fields as optional and checks their shape; the lint requires them in the 9 default files only, as
  `criteria` today; an `extends` override inherits the phases — because no project's override breaks
  and Skillery's two overrides own no phases; rejected: required everywhere (breaking).
- → DEC-6

## Round 2 (2026-12-15): form, checks, scope

## Q: Is the goal a new field, or today's `criteria.succeeds`?
- Asked because: the outline lists `goal` and "done condition (today's *succeeds*)"; the handbook
  says "the phase's *succeeds* line is the session's goal".
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: no new field; the goal and
  done condition are `criteria.succeeds`, the next session's goal is its target phase's `succeeds` —
  because 50 extra sentences would drift from the criteria; rejected: a `goal` string per phase and
  per `next`.
- → DEC-7

## Q: How is the model per phase stated?
- Asked because: SK-12, F-10, X-6.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `model` per phase, one of
  `opus | sonnet | haiku`, the model of the session that runs the phase; migration rule: `opus` in a
  `stage: shaping` workflow (X-6), else the proponent role's model in `role-inventory.json` —
  because the session can act on a model; rejected: deriving it silently from the role.
- → DEC-8

## Q: What is the decision policy's form?
- Asked because: SK-6, R1.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: a top-level `decisions`
  object, `escalate`: non-empty list of what waits for the owner (scope change, breaking change, and
  the workflow's irreversible steps, taken from its consent gates and skill prose); everything else
  is decided by recommendation and recorded (R1) — because R1 is the default and only the exceptions
  vary; rejected: a list of what is decided by recommendation.
- → DEC-9

## Q: How do the identical LARGE, VERY LARGE and HUGE review entries collapse (re-audit 2.10)?
- Asked because: outline 3; navigator's appetite list is the `reviews` keys (`appetitesOf`).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `"VERY LARGE": {"same_as":
  "LARGE"}`; `parseWorkflow` expands the alias before validation, so every reader sees six full
  entries; an alias to an alias or to a missing key is an error — because the keys must stay and no
  reader downstream changes; rejected: a range key `LARGE+`.
- → DEC-10

## Q: Does the JSON Schema check need a library?
- Asked because: the lint uses the standard library and PyYAML only (lint-contract D-1).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `jsonschema` (Draft
  2020-12) added to `requirements-dev.txt` and to the CI `pip install` line; without it the check
  gives one blocking finding naming the missing package — because a maintained validator beats an
  in-house subset; rejected: a hand-written subset interpreter. Owner item: external library.
- → DEC-11

## Q: What does navigator do at a phase's done condition?
- Asked because: outline 4; X-10 (no rework of phase detection, plan drift, gates).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: at a phase exit navigator
  adds one note naming each `next` entry (phase, trigger, the target's `succeeds`) and "commit
  handover.md first"; a left phase whose only `next` is `continue` raises no fresh offer. Checking
  that `handover.md` exists is cut (it needs a new change-file read across three modules); the clean
  tree the offer already requires stands for "committed" — because the behaviour stays in one new
  pure module plus one wiring change; rejected: a hand-over file check now.
- → DEC-12

## Q: Which requirement does each new check cite?
- Asked because: LI-2, LI-5, X-4.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `workflow_schema` SY-2
  (lands blocking: the files pass it as they are); `workflow_phase_contract` SK-7 (loads, next);
  `workflow_phase_roles` R2 (proponent, opponent); `workflow_phase_model` SK-12;
  `workflow_decision_policy` SK-6; `workflow_refs_resolve` SK-4 (loads, roles, next targets,
  `none_yet`). The five land advisory and turn blocking after the migration (X-4).
- → DEC-13

## Q: The agent schema split with `agent-contract`?
- Asked because: both schemas live in `skills/guardrails/assets/schemas/` (X-2).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: this EPIC creates the
  folder if it does not yet exist, and `workflow.schema.json` only; `agent-contract` owns
  `agent.schema.json`; both use Draft 2020-12, `$id` the file name, and the `jsonschema` dependency,
  added by whichever lands first; a phase names roles, never agents, so the two schemas do not
  reference each other.
- Lead decision across siblings (2026-12-15, while planning): one JSON Schema mechanism, the
  `jsonschema` package, for both EPICs; `agent-contract` drops its standard-library validator.
  Whichever EPIC lands first adds the dependency and creates `skills/guardrails/assets/schemas/`;
  the other reuses them.
- → DEC-14

## Test scenarios, invariants, risks (by recommendation)

- Scenarios: the spec deltas' `#### Scenario:` blocks; owner sign-off skipped (R-0033), to validate.
- Invariants: design.md `## Invariants` (INV-1 to INV-5; INV-6 cut with DEC-12 in round 3).
- Risks: design.md `## Risks / Trade-offs` (RISK-1 to RISK-6, renumbered in round 3).

## Round 3 (2026-12-15): the plan attack and the lead's decisions

The `plan-attacker` report came back through the lead; the lead decided A and B, and the findings
below were folded by recommendation (owner away), to validate.

## Q: Does `jsonschema` stand against lint-contract D-1 ("standard library and PyYAML only")?
- Asked because: plan attack; `openspec/changes/lint-contract/design.md#d-1`.
- Answer: Lead decision A: `jsonschema` stands; the subset-interpreter fallback is deleted from
  RISK-1; this EPIC amends lint-contract D-1 with the one exception. Owner todo OQ-3.
- → DEC-11 (confirmed), DEC-15

## Q: Does the phase-exit note stay in this EPIC?
- Asked because: attacker findings 2, 3 and 4 (three failure modes of the note, the `sameSession`
  offer input and the `session:next` warning, on CRITICAL `offer` and `eventsOf`); R-0021, X-10.
- Answer: Lead decision B: cut. Navigator keeps only its validator, pinned to the schema and
  accepting the new keys. The next-session note is a post-MVP candidate (`handover.md`), seeded by
  findings 2, 3 and 4. A-1 and its research step are dropped; the `session-navigation` delta is
  removed; stage 4 loses three tasks and its recorded risk.
- → DEC-12 (replaced)

## Q: How do the attack's findings 5 to 12 fold in?
- Answer: by recommendation:
  - 5 `same_as`: expanded after the `extends` merge; the shallow merge replaces `reviews` whole, so
    an override's alias must name an entry of its own (design D-3, new scenario).
  - 6 INV-1: restricted to shape cases; `$defs/override` carries `mode`, `extends` and a name-only
    form (D-1, D-4).
  - 7 fixtures: checks read fixed paths of the tree they check (lint-contract check contract); each
    fixture tree carries a minimal schema or inventory (D-5); no path parameters.
  - 8 `due`: the stage-2 task's commit date plus 14 days, written by that task (A-2).
  - 9 opponent check cites SK-5 (economy-rules D-2); R2 stays its parent rule (DEC-13).
  - 10 no-opponent phases: `release-opponents`, `docs-opponents` as new post-MVP ids; epic-delivery
    `ready` → `{role: gate-reader}`; `review-profiles` rejected as skill-level (DEC-16).
  - 11 `model` from the proponent role unless a phase states an exception; external `loads` resolve
    through `dependencies.yaml` only (DEC-8, DEC-3).
  - 12 `apply` → `apply` is a loop note only (DEC-17).
  - Also: task 1.2 split into the schema (1.2) and the case file with its test (1.3); 1.7 runs from
    the repository root; RISK-2 names `registry.yaml` and `requirements-dev.txt` shared with
    `agent-contract`, `skill-types`, `economy-rules`.
- → DEC-3, DEC-8, DEC-13, DEC-16, DEC-17

## Q: Which opponent for the devops phases with no source (gate run 1, item 5)?
- Asked because: replacing D-6's judgement words with per-file lists left seven devops phases
  (`read`, `triage`, `check`, `dry-run`, `card`, `verify`, `record`) with no reviewer, criteria or
  gate naming one; only `plan` (`safe-change-protocol.md#the-reviewer`) and `apply` (`consent`
  gate) have a source.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: a new post-MVP id
  `devops-opponents`, added to the roadmap by the lead before task 4.1 — because no new method is
  invented here; rejected: `{role: watch}` (it is a proponent of the check, not its opponent).
- → DEC-16 (extended)

## Round 4 (2026-12-15): owner answers

Source: "Owner answers" in `../economy-rules/inputs/cross-cutting-decisions.md` (X-11 to X-19).

## Q: What format is the schema, and is `jsonschema` approved?
- Asked because: X-11 ("YAML-written JSON Schema").
- Answer: Decided by the owner: `skills/guardrails/assets/schemas/workflow.schema.yaml`, JSON
  Schema written in YAML, loaded with PyYAML and validated with `jsonschema`, which CI installs
  (today `.github/workflows/validate.yml` installs only `pyyaml pytest`). The dependency is approved,
  so OQ-3 and OQ-5 close and DEC-15 stands as the owner's.
- → DEC-2, DEC-11, DEC-14, DEC-15

## Q: How does the navigator pin work with a YAML schema?
- Asked because: DEC-2 keeps the schema out of navigator at run time; navigator has no YAML reader.
- Answer: Decided by recommendation, following X-11: only Python reads the YAML.
  `tests/test_workflow_schema.py` asserts a new `tests/fixtures/workflow-schema-keys.json`
  (`{top, phase, triggers, models}`) equals the schema's property sets and enums; navigator's
  `workflow-schema.test.ts` reads only that file and the case file, both JSON. Rejected: a YAML
  parser in navigator (X-10), a generated JSON copy of the schema.
- → DEC-2; design D-4; tasks 1.3, 1.7

## Q: Does anything in this PLAN spend on models (X-12)?
- Answer: No. No task runs scenarios, evals or paid calls, and none is gated on an approval row;
  every check is local (`make`, `pytest`, `node --test`). Recorded in `tasks.md#verification`.
- → none

## Round 5 (2026-12-16): group C merge

Source: the owner's instruction, relayed by the lead on 2026-12-16: merge group C ("lint over the
workflow contract": `workflow-contract`, `dependency-lint`, and the roadmap candidates
`reference-sorting` and `phase-coverage`) into one main EPIC, close the others as deferred, and
leave the main EPIC executable. The owner was not asked further (R-0027: act on the
recommendation and record it); every answer below is by recommendation, to validate (OQ-7).

Checks run on `develop` at `f6274ee9`: `git log` of this change (stage 1 ticked, PR 573 merged);
`tools/repo_lint/registry.yaml` (only `workflow_schema` of this EPIC landed); `requirements-dev.txt`
and `validate.yml` (`jsonschema` present); `bundles/*/.claude-plugin/plugin.json` (0 of 9 carry
`dependencies`); a scratch proxy of the stage-3 `loads` (owner, `expect`, skill gates): 0 entries
outside the workflow's bundle, core and `requires`; `openspec/roadmap.yaml` (`devops-opponents`,
`commercial-opponents`, `design-opponents`, `release-opponents`, `docs-opponents` present);
issue 574 (open, 7 items); `openspec/changes/archive/` (`lint-contract`, `economy-rules`,
`agent-contract`, `skill-types` archived).

## Q: Which EPIC is the main one?
- Asked because: both are LARGE; merged whole they are VERY LARGE (R-0022, R-0021).
- Answer: `workflow-contract`. It is delivering (stage 1 merged), `orca-binding` and eight roadmap
  candidates start after its archive, and the two EPICs were already ordered (dependency-lint
  starts after it). It absorbs only the parts that read the workflow contract or make what a phase
  loads installable. Rejected: `dependency-lint` as main (re-plans a delivering EPIC, strands its
  stages 2 to 4); both whole (VERY LARGE); no merge (against the owner's instruction).
- → DEC-18

## Q: What moves in, and why those parts?
- Answer: (a) the `loads` hard edge, as a reach rule in `workflow_refs_resolve`: SK-4's statement
  ("exists in its bundle or a declared dependency") already covers it, so no new check and no
  graph; it guards the stage-3 migration, measured clean. (b) The rendering of `requires` into
  `plugin.json` (DL DEC-6, D-5, INV-3, RISK-1 to RISK-3, two @manual scenarios): the user-visible
  defect of re-audit 3.4, which would otherwise wait behind a deferred EPIC. Stay deferred: the
  reference graph, the port of legacy `bundle_requirements`, mentions, layers, phase coverage (it
  needs the method work of `phase-coverage` to be useful), the anatomy view.
- → DEC-19

## Q: Where does `none_yet` resolve now that the roadmap page is generated?
- Answer: `openspec/roadmap.yaml` epic ids, the one source; `docs/development/roadmap.md` is its
  rendering and its old anchor `#after-the-mvp-candidates-no-proposal-yet` no longer exists.
- → DEC-20; DEC-16 wording; tasks 2.5, 3.3, 3.4, 3.7

## Q: Does issue 574 enter the PLAN?
- Answer: item 1 only: INV-1 claims schema and navigator agree, and `{name, gates}` breaks it.
  Items 2 to 7 are robustness and messages under the floor; they stay in the issue (R-0012).
- → DEC-21; task 2.7

## Q: Where does the new work sit in the stages?
- Answer: stage 2, the next one: the defect is fixed first, no stage is added, so `orca-binding`
  (starts after this EPIC's archive) waits no extra session. Stage 1 untouched; stage 3 unchanged
  except its roadmap source; stage 4 gains the docs lines.
- → DEC-22; design D-16

## Q: Conflicts between the two EPICs' decisions?
- `jsonschema` (DEC-11, DEC-15) vs DL no-go "No new Python dependency": no conflict on `develop`;
  `jsonschema` was already installed (delivery D-11); DL adds none.
- DEC-3 vs DL DEC-10 (externals): the same source, `dependencies.yaml`; consistent.
- DEC-14 (schemas folder) vs DL: DL writes no schema; consistent.
- DL DEC-2 (hard edges include `loads`) vs DL no-go "No change to `workflow_refs_resolve`": now
  `workflow_refs_resolve` owns the `loads` reach, so on resume DL's `hard_refs_declared` reads
  `delegates` and `preload` only (DL DEC-15).
- Advisory `due`: here A-2 (commit date plus 14 days, promoted inside this EPIC at 4.1); DL DEC-14
  (owner's date, promoted by later EPICs) superseded DL DEC-4's due clause. Different promotion
  owners, so both stand; DL's internal clash is noted in its DEC-15.
- Id collision: design D-9, D-10 and delivery-decisions D-9 to D-14; new design ids start at D-15.
- → DEC-18 to DEC-22; DL DEC-15
