<!-- STATUS 2026-12-15: SHAPED and PLAN derived (owner away; decisions by recommendation, to validate).
     Plan attack and gate run 1 not run (LARGE: the lead dispatches them). Roadmap:
     docs/development/roadmap.md. Q&A: inputs/qa.md. -->

# EPIC: skill-types — every skill has exactly one type

**Starts after:** `lint-contract` archived

Shares `facets.yaml`, `tools/repo_lint/` and the lint fixtures with `workflow-contract` and
`agent-contract`: all three start, the second and third to land rebase.

Golden-thread parents: the handbook's "Skill types: four classes" and "Skill requirements by type"
(decision 2026-12-14), SK-1, audit F-1 (`../economy-rules/inputs/seeds/`), the cross-cutting
decisions X-1, X-4, X-5, X-8 (`../economy-rules/inputs/cross-cutting-decisions.md`), and the check
contract of `lint-contract` (`../lint-contract/design.md#the-check-contract`).

## Appetite

**LARGE.** All 59 skills and 18 agents migrate their frontmatter; the facet model, the catalogue
map, two lint checks and four living specs follow. No skill is split here.

## Why

A skill's type decides how it is loaded: a methodology by the coordinator, one phase at a time; a
practice by one worker; a policy pasted as a card or enforced by a hook; a template copied by a
script. With no type field (0 of 59), nothing can load a skill the cheap way, and the layer rule of
`dependency-lint` has nothing to check.

`agent-runtime` (archived 2026-12-13) already typed every skill, as `metadata.invocation` (`entry`,
`reference`, `procedure`; its DEC-8, D-2): how a skill is started, not how it is loaded. Its
`reference` set is exactly the audit's nine policies, and `procedure` is already carried by
`disable-model-invocation: true`. So `type` can take over without losing what `invocation` does
(DEC-2), and `posture` gives way to it as the handbook decided (X-5).

## Solution outline

Outcome: each skill declares one of `methodology | practice | policy | template`, the lint checks
it, and every skill that mixes types is listed for splitting.

1. `metadata.type` in every `SKILL.md`, a skill-only facet in `facets.yaml`; `invocation` and
   `posture` retire from skills and agents (X-5, DEC-2, DEC-3).
2. The classification, starting from the audit's heuristic split, with the six governance skills as
   methodologies (DEC-1); counts in `design.md#d-2-classification-t-1-dec-5-dec-6`, names per bundle
   in `tasks.md` 2.1 to 2.5, for the owner to confirm once (DEC-5).
3. Lint, type layer, minimal: exactly one type; a skill that owns a workflow file is a methodology;
   no retired key left (DEC-8). The listing caps follow the type instead of `invocation` (DEC-9).
4. An advisory work list in the generated catalogue map: the 13 mixed skills (the input of
   `template-split` and `policy-cards`) and the methodologies with no workflow file yet (DEC-6,
   DEC-7).

## Key decisions

All but DEC-1 are by recommendation (owner away, 2026-12-15), to validate; the reasoning is in
`inputs/qa.md`.

- **DEC-1** Four types only; enforcement merges into policy and governance into methodology
  (handbook, 2026-12-14).
- **DEC-2** (by recommendation) Reuse `agent-runtime`'s typing instead of redoing it: `procedure` is
  `disable-model-invocation: true` alone, `reference` becomes `policy`, `entry` becomes `methodology`
  or `practice`; `metadata.invocation` retires. Rejected: keeping `invocation` beside `type`.
- **DEC-3** (by recommendation) `type` replaces `posture`, not a seventh shared facet: `facets.yaml`
  gains a `skill_facets:` block holding `type`, read for skills only; agents keep the five shared
  facets and their own top-level `type:` (`lead`, `delegated`...). Rejected: a facet every agent must
  declare; a top-level skill key outside the Agent Skills keys.
- **DEC-4** (by recommendation) The four types are defined once, in `requirements.yaml`
  (economy-rules); `facets.yaml` repeats the four names with a one-line explanation, and a test pins
  the two lists equal. Rejected: the lint reading the vocabulary from `requirements.yaml`.
- **DEC-5** (by recommendation) Classification: the audit's split (a workflow file means
  methodology, `invocation: reference` means policy, the rest practice), plus the six governance
  skills as methodologies under DEC-1 (named in `tasks.md` 2.1, 2.2). Rejected: typing the governance six by today's
  loading (practice), which overrides DEC-1.
- **DEC-6** (by recommendation) A mixed skill keeps its primary type, the one the audit lists first;
  "mixed" is a skill not typed `template` that holds a `templates/` folder (13 skills, the 13 the
  audit table marks). Rejected: guessing the audit's "15", which its own table does not show.
- **DEC-7** (by recommendation) The work list is a generated section of `docs/skill-inventory.md`,
  not a lint check: it is work for later EPICs, not an SK-1 breach, and an advisory check would need a
  due date only the owner can set. Rejected: an advisory check.
- **DEC-8** (by recommendation) One check, `skill_type_declared` (SK-1), on the check contract; it
  lands advisory before the migration and turns blocking once the catalogue passes it (X-4). The reverse rule
  (a methodology owns a workflow) is listed, not checked, until the governance six have workflows.
- **DEC-9** (by recommendation) `skill_invocation` is deleted; `description_caps` moves onto the
  contract with the cap by type (policy and template 200, methodology and practice 320, hidden skills
  uncapped), per `lint-contract` DEC-2. Rejected: a legacy check left reading a retired key.
- **DEC-10** (by recommendation) The posture rule of `catalogue-governance` becomes a type rule: a
  fix names the skill's type and stays inside what that type holds. Rejected: keeping R/C/P in prose
  with no field behind it.

## Rabbit-holes

- Splitting mixed skills while typing them: the split is `template-split`'s and `policy-cards`'.
- Writing workflow files for the governance six: a later EPIC (`design.md#open-questions`).
- Reworking the listing caps' numbers: the caps move, their values stay (DEC-9).

## No-gos

- No skill split, no body rewrite, no card or review profile.
- No change to agents' `type: lead` (that is the agent kind).
- No change to a description, and no new `disable-model-invocation` flag.
- No advisory check with a due date the owner has not given (DEC-7), except a check that turns
  blocking within this EPIC: `skill_type_declared` is advisory from 1.4 to 3.1, so its `due` is a
  delivery milestone set by the stage, not an owner commitment (lead decision after gate run 1,
  2026-12-15; this exception supersedes the no-go for such checks; DEC-13 in `design.md`).

---

## What Changes

- 59 `SKILL.md` frontmatters (`type` in, `invocation` and `posture` out); 18 agent files (`posture`
  out); `facets.yaml`; `tools/skill_inventory.py`; `tools/repo_lint/lint.py` and
  `tools/repo_lint/checks/`, `registry.yaml`, fixtures; `docs/skill-inventory.md` regenerated;
  `docs/development/README.md`, `creating-skills.md`, the two templates, the class view;
  `CHANGELOG.md`. **BREAKING** for anything reading `metadata.invocation` or `metadata.posture`.

## Capabilities

### New Capabilities

- `skill-types`: the type field, its check and the work list.

### Modified Capabilities

- `catalogue-model`: five shared facets and the skill-only `type`.
- `skill-listing-budget`: procedures by the flag, caps by type.
- `catalogue-governance`: a skill fix names its type.

## Impact

All bundles' skills and agents; Skillery tooling; `dependency-lint`, `template-split` and
`policy-cards` read the type.
