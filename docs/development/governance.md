# Skill-Repo Governance (Portable Meta-Method)

How to organise **any** Meaningfy prompt/skill/agent repository as a governed catalog. This is
the reusable method behind this repository — apply it when reorganising other repos.

## The six artifact types

Every artifact is exactly one of these, and that decides its home:

| Type | Audience | Loaded | Home | Rule |
|------|----------|--------|------|------|
| **Skill** | Agents | On demand | `skills/` | Reusable knowledge; single source of *authority* per fact; two kinds, [activity and know-how](creating-skills.md#activity-skills) |
| **Agent** | Harness | Isolated context | `agents/` | Thin wrapper — see [`agent-template.md`](agent-template.md); a named agent is a worker ([§ *Workers*](agent-template.md#workers)) |
| **Doc** | Humans | Never auto-loaded | `docs/` | Written for people; narrates & points, never restates skill rules |
| **Binding** | Harness (every session) | Always | root agentic files (`AGENTS.md`, `CLAUDE.md`) + `project-setup`'s agentic templates | Mandates & routes to skills; never carries the standard |
| **Mod** | People, in the session (Claude Code) | Every session it is installed in | `mods/` | Observes session events, displays state, runs commands a person could type or denies a command; carries no method — reads rules, thresholds and phases from skill assets |
| **Quality check** | Tools, in a project's `make` targets and in skillery's tests | Run by `make`, never loaded | `quality/` | An executable check (a rule file or a configuration) and no rule text; the rule lives in the owning skill and the check's message cites it — see [`quality.md`](quality.md) |

Authoring governance (`docs/development/`, incl. `docs/development/skill-template.md`) and distribution
(`bundles.yaml`, rendered to `.claude-plugin/` and `bundles/`) sit alongside as supporting infrastructure. The durable
spec **spine** (`docs/development/` + `openspec/`) is projected into project repos by the
`project-setup` skill. Each non-core bundle declares `meaningfy-core` and the bundles it `requires`
in its rendered manifest, so installing it installs them (spec `catalogue-governance`; the
workflow reach rule is in [`workflows.md`](workflows.md#workflow-files)).

## Placement rules

1. **Knowledge → a skill.** If two skills could own a fact, the more specific one owns it; the
   other points by name. External skills (stream-coding, superpowers for contributors, …) are **referenced, not
   vendored**; an adopted copy carries a provenance note and a review, as set out in
   [principle 4 of the development method](README.md#2-principles).
2. **An agent carries no knowledge.** Keep an agent only when it is a named worker others dispatch,
   needs a declared runtime type, or needs a model pin or a tool denial that must hold
   (a tool restriction holds as a denial, `disallowedTools`). Refusals a tool
   restriction can enforce are enforced, not written — see
   [`agent-template.md`](agent-template.md#deterministic-before-prose).
3. **A doc narrates and points.** Single source of *authority* + marked derivations (e.g. a human
   "coding prompt" document whose operational twin is a skill — say which is operational).
4. **A binding routes and mandates.** It is thin and always-on; it never restates the standard.
5. **A mod observes and points.** No rule text, threshold or phase list is written into a mod; a
   number or a list it needs is a data file in the owning skill's `assets/`, which the mod reads.
6. **A requirement has an id in the catalogue.** The meta principle, R1, R2 and the skill, bundle,
   core, system, check and linter requirements are listed once, with their ids, in
   [`requirements.yaml`](../../skills/guardrails/assets/requirements.yaml); a doc or a check cites
   the id and never restates the rule ([`token-economy.md`](token-economy.md)).

## Agents

The agent authoring standard is [`agent-template.md`](agent-template.md), checked by
`agent_conformance` in `tools/repo_lint`. The model, effort, role and tool ceiling of each agent
come from the role inventory (`skills/guardrails/assets/role-inventory.json`), checked by
`role_inventory`; `make skill-inventory` renders the activity table and
[`agent-roles.md`](agent-roles.md) from it.

## Validation as guardrail

A repo this method produces validates itself (see `tools/repo_lint`). The checks are the
`ALL_CHECKS` list in `tools/repo_lint/lint.py`: among them `bundles.yaml`↔dirs consistency,
strict-YAML frontmatter with `name`==dir, declared facets, no broken navigational links, skill
size, rendered bundle files in sync with `bundles.yaml` (`bundle_gates`), agents conforming to
[`agent-template.md`](agent-template.md) (`agent_conformance`) and a complete documentation
register (`doc_register_complete`). Run it in CI. The validator is the reusable guardrail — adopt it alongside this spec.

### Adding a check

A check is a function in `tools/repo_lint/checks/<module>.py`, `(repo: Path) -> CheckResult`, that
reads the working tree only, declared by one row in `tools/repo_lint/registry.yaml`:

- `id` (the function's name), `function` (`module:name`), `requirement` (an id of
  `skills/guardrails/assets/requirements.yaml`), `level` (`blocking` or `advisory`; advisory also
  `owner` and `due`, `YYYY-MM-DD`). A new check lands advisory unless the catalogue passes it.
- A fixture pair `tests/lint_fixtures/<id>.yaml`: a `pass` tree and a `fail` tree with one `expect`
  per planted defect; `tests/test_lint_fixtures.py` runs it, so a row needs no new test code.
- Each finding has `file`, `line`, `message` and a `fix`; each skipped file is an `Exempt`.

Spec: `openspec/specs/lint-contract/spec.md` after archive;
[`design.md`](../../openspec/changes/archive/2026-12-15-lint-contract/design.md#the-check-contract) until then.

## Beyond verification

`make validate` is **verification** (built right). For a prompt corpus, add **validation** (right
thing built): a trigger-precision probe set (do skills fire when intended, without colliding with
external neighbours?) and an end-to-end bootstrap walk on a scratch repo. Prefer **noun/artifact-
anchored** skill descriptions for any skill that sits near an external one, to keep triggers crisp.

## Known limits

- The validator cannot detect drift in **external** skills (renamed/removed upstream) — keep a
  documented mandatory-dependency list and check it on adoption.
- Semantic de-duplication is assisted-manual (a candidate report + a single-authority sign-off
  matrix), not fully automated.
