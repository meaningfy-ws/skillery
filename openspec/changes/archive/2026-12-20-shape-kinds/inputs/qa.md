# Shaping record: shape-kinds (2026-12-19)

Secondary input, never groomed. Shaped by a planner subagent, which cannot ask the owner: round 1
goes to the main session, which asks the owner and returns the answers.

## Input set

- `seeds/handover-modelling-architecture.md`: Summary table rows MA 8 and MA 9, "Work shapes",
  "Work packages" rows 8 and 9, "Order", "Risks". Its companion coding handover is not available.
- `seeds/session-brief.md`: the main session's triage, accepted by the owner.
- Method: `skills/epic-planning/SKILL.md` and its four references; `skills/clarity-gate/SKILL.md`;
  `AGENTS.md`; `docs/development/README.md` (failure-first, probes, §9); `docs/development/creating-skills.md`
  (budgets); `skill-budget.yaml`.
- Templates and schema: `skills/project-setup/assets/openspec-schema/meaningfy/` (`schema.yaml`,
  `templates/proposal.md`, `templates/design.md`); `openspec/config.yaml`.
- Code: `tools/bundle_gen/gen.py` (`SCHEMA_COPY`), `tests/test_bundle_gen.py`
  (`test_schema_copy_is_written_and_gated`), `tools/repo_lint/checks/plan_shape.py`,
  `tools/repo_lint/registry.yaml`; OpenSpec 1.4.1 (`openspec/openspec-version.txt`):
  `dist/core/artifact-graph/types.js`, `dist/core/parsers/change-parser.js`,
  `dist/core/project-config.js`, `dist/core/artifact-graph/instruction-loader.js`.
- Consumers of "the EPIC's success measure": `skills/test-strategy/references/inventory.md`
  (CHK-26, CHK-66), `skills/test-strategy/references/shaping.md`,
  `skills/epic-delivery/references/verification-validation.md`, `skills/epic-delivery/references/stage-loop.md`
  (line 250, the demo), `docs/development/README.md` line 110.
- Living spec `openspec/specs/epic-shape/spec.md` (requirement headings).
- Sibling initiative, untracked, worktree `.worktrees/coding-contracts` (branch
  `feature/coding-contracts`): proposals `assurance-profile`, `integrity-guard`, `contracts-in-code`,
  `rules-to-checks`.
- Form example: `openspec/changes/archive/2026-12-17-scenario-runner/inputs/qa.md`,
  `openspec/changes/archive/2026-11-22-tester-after-riskiest-task/proposal.md`.

## Facts found while reading (they correct or complete the brief)

- **F-1 Which schema copy is the source.** `skills/project-setup/assets/openspec-schema/meaningfy/`
  is the source; `openspec/schemas/meaningfy/` is a generated copy written by `make bundles`
  (`gen.py` `SCHEMA_COPY`), and the lint reports a hand edit of it as "stale copy". Today the two are
  identical (`diff -r`). So edits go to the project-setup copy only, then `make bundles`.
- **F-2 The schema cannot require a section.** OpenSpec 1.4.1's schema format allows per artifact
  only `id`, `generates`, `description`, `template`, `instruction`, `requires`. `config.yaml` `rules`
  are text injected into the authoring prompt, not checked. The validator hard-codes only `## Why`
  and `## What Changes` for a proposal. So `openspec validate --strict` cannot reject a proposal with
  no Kind; the handover's MA 9 "Done when" is unreachable as written; a `repo_lint` check is the way.
- **F-3 Assurance tier.** Nothing on this branch defines one. The sibling initiative, untracked in
  `.worktrees/coding-contracts`, shapes `assurance-profile` (tiers Script, Standard, Critical in
  `quality-profile.toml`, a new skill) and `integrity-guard` (starts after `assurance-profile`; a
  finding is lifted by a decision line in `design.md` or the log). Neither is delivered or merged.
- **F-4 Prose budget.** Body plus references, frontmatter excluded: `epic-planning` 24,574 of
  24,576 bytes (2 left); `architecture` 24,566 (10 left); `conceptual-modelling` 12,872 (11,704
  left); `clarity-gate` 7,060. Neither of the first two is listed under `over_budget`.
- **F-5 More overlaps than the brief names.** `integrity-guard` (sibling initiative) edits
  `epic-planning/SKILL.md` (Quick Start, step 8, closing round item 2); `contracts-in-code` edits both
  `templates/design.md` copies (invariant row gains Kind and Home) and `references/invariants.md`.
- **F-6 The gap is already being worked around.** `integrity-guard` and `rules-to-checks` each add an
  ad hoc `## Success measures` section (plural), outside the template.
- **F-7 Success measure and demo have consumers.** CHK-26 (acceptance demo against "the EPIC's
  success measure"), CHK-66, `verification-validation.md` and `stage-loop.md` all read a section the
  template does not have.

## Round 1 (sent 2026-12-19, answered the same day)

Answers marked "owner" are the owner's own. Answers marked "main session default, shown to the
owner" are the planner's recommendation, taken by the main session and shown to the owner, who did
not object; they are not owner answers.

## Q0: Appetite
- Asked because: the planner's recommendation needs confirming.
- Answer: MEDIUM (main session default, shown to the owner).

## Q1: How the kind content fits two skills that are full
- Asked because: F-4. Every byte added to `epic-planning` or `architecture` must be cut elsewhere in
  the same skill, or the skill is listed as over budget; three EPICs edit `epic-planning`.
- Answer: option A. Every byte added to a skill is offset by a cut in the same skill; no
  `over_budget` exemption; the rule holds for all three EPICs of the initiative (main session
  default, shown to the owner).
- → DEC-6

## Q2: What the PLAN's three opening sections mean now
- Asked because: F-3. `Assurance tier` and `Protected changes` have no definition and no reader on
  this branch until `assurance-profile` and `integrity-guard` are delivered.
- Answer (owner): add `Records touched` only. `Assurance tier` and `Protected changes` are left to
  the coding initiative (`assurance-profile`, `integrity-guard`), which defines their meaning and
  their reader. Make that a no-go here.
- → DEC-5

## Q3: What the lint checks, and what happens to open changes
- Asked because: F-2. A lint is the only way to fail a missing section; open changes would fail on
  the day it lands, and `plan_shape` allows no exemption list.
- Answer: option A. The lint fails a missing or unknown kind only; the readiness check judges
  Success measure and Demo; each open change on this branch gets a one-line kind when this EPIC
  lands. The nine changes in `.worktrees/coding-contracts` are not edited: named in Risks as work
  their owner does on rebase (main session default, shown to the owner).
- → DEC-3, RISK-2

## Q4: The failure case for `architecture` and `conceptual-modelling`
- Asked because: failure-first (`docs/development/README.md` §3, §9). `epic-planning` line 191 and
  F-6, F-7 are recorded failures for the template; the kind content of the two other skills rests
  only on the handover's MA 8 "Closes" cell.
- Answer: option A, the handover's MA 8 "Closes" cell ("Architecture, modelling and development
  work share one template") (main session default, shown to the owner).
- → DEC-4

## Q5: Risks from outside the EPIC
- Asked because: the risk question of step 2.
- Answer: option A. `shape-kinds` lands first among the EPICs that edit `epic-planning/SKILL.md`;
  the others rebase and offset their own bytes; the OpenSpec-upgrade risk is accepted (main session
  default, shown to the owner).
- → RISK-1, RISK-3

## Q6: Facts that must stay true (invariants)
- Asked because: the invariants question of step 2.
- Answer: option A. INV-1 (the kind names are stated once, in the plan-shapes table) and INV-3
  (every active proposal names a known kind) as rows; INV-2 (the generated schema copy equals its
  source) cited as already enforced. The proposed scenarios are accepted (main session default,
  shown to the owner).
- → INV-1, INV-2 (design numbering; the round's INV-3)

## Closing round (2026-12-20)

## Q: Room for a kind line in `roadmap-dates` (7 bytes of change budget left)
- Asked because: plan attack 4; a kind line breaks its `change_budget`.
- Answer (owner): option A, cut its history clause "`branch-discipline` was merged into
  `roadmap-lead`." in task 2.1; no meaning is lost.
- → D-6

Cross-check facts (main session): `model-behaviour` and `live-conversation` carry `## Kind` general,
so task 2.2 only checks them. The re-index of 2026-12-20 exited 0 but the index stays stale:
`impact` on `plan_shape.py` is UNKNOWN; a text search finds `lint.py`, `registry.yaml`,
`tests/test_plan_shape.py`.

## Later facts from the main session (2026-12-19)

- `interviewing-skill` is renamed `live-conversation`; it cuts copies from `epic-planning` steps 2
  and 8, `seed-intake.md` and the three lead agents, and lands after this EPIC.
- `model-behaviour` (SMALL) edits the elicit step of `conceptual-modelling/SKILL.md` and adds one
  line to `epic-planning/references/invariants.md`; it lands after this EPIC.
- Owner's standing rules for the gate: 8.8 or more is accepted; scenarios are not signed off by the
  owner (the skip is recorded in `evidence/clarity-gate.md`).
