<!-- STATUS 2026-12-15: SLICED, not shaped (roadmap: docs/development/roadmap.md). Shape it in a
     fresh session from "Open for shaping". Seeds: ../economy-rules/inputs/. -->

# EPIC: skill-types — every skill has exactly one type

**Starts after:** `lint-contract` archived

Shares `facets.yaml`, `tools/repo_lint/` and the lint fixtures with `workflow-contract` and
`agent-contract`: all three start, the second and third to land rebase.

Golden-thread parents: the handbook's "Skill types: four classes" and "Skill requirements by type"
(decision 2026-12-14), SK-1, audit F-1 (`../economy-rules/inputs/seeds/`).

## Appetite

**LARGE** (provisional). All 59 skills migrate a frontmatter field; the facet model, the inventory and
the lint follow. No skill is split here.

## Why

A skill's type decides how it is loaded: a methodology by the coordinator, one phase at a time; a
practice by one worker; a policy pasted as a card or enforced by a hook; a template copied by a
script. With no type field (0 of 59), nothing can load a skill the cheap way, and the layer rule of
`dependency-lint` has nothing to check.

## Solution outline

Outcome: each skill declares one of `methodology | practice | policy | template`, the lint checks
it, and every skill that mixes types is listed for splitting.

1. `type:` in every `SKILL.md`, replacing `invocation` and `posture` in `facets.yaml` (decision
   2026-12-14).
2. The classification, starting from the audit's heuristic split (9 methodology, 9 policy, 41
   practice), confirmed by the owner once as a table.
3. Lint, type layer, minimal: exactly one type; a methodology owns a workflow file.
4. An advisory list of the 15 mixed skills, the input of `template-split` and `policy-cards`.

## Key decisions

- **DEC-1** Four types only; enforcement merges into policy and governance into methodology
  (handbook, 2026-12-14).

## Rabbit-holes

- Splitting mixed skills while typing them: the split is `template-split`'s and `policy-cards`'.

## No-gos

- No skill split, no body rewrite, no card or review profile.
- No change to agents' `type: lead` (that is the agent kind).

## Open for shaping

- What `agent-runtime` (archived 2026-12-13, its DEC-6) already did when it "typed the skills": the
  re-audit found no `type:` field, so check whether it typed them in another form to reuse.
- What reads `invocation` and `posture` today (`facets.yaml`, `tools/repo_lint/lint.py`, the
  inventory) and whether anything outside the repo depends on them.
- The primary type of a mixed skill while it waits for its split.
- Whether `type` also becomes a seventh facet in `facets.yaml` or replaces two of the six.

---

## What Changes

- 59 `SKILL.md` frontmatters; `facets.yaml`; `tools/skill_inventory.py`; `tools/repo_lint/`;
  `docs/skill-inventory.md` regenerated. **BREAKING** for anything reading `invocation`/`posture`.

## Capabilities

### New Capabilities

- `skill-types`: the four types and the frontmatter field.

### Modified Capabilities

- `catalogue-model` (facets), if it holds the facet list.

## Impact

All bundles' skills; Skillery tooling.
