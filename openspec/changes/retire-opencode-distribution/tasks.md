> Derives from: EPIC `retire-opencode-distribution` (proposal.md); design: design.md.

## 0. Before the first edit (lead)

- [x] 0.1 Record `evidence/p1-before.txt` (design.md#d-6), and run GitNexus `impact` upstream on
  `render`, `agent_frontmatter`, `_agent_map` and `render_dependencies`, plus a `git grep` for each
  path to be deleted (RISK-3). A HIGH or CRITICAL result goes to the developer before the briefs.

## 1. Stage 1 — tooling (one builder; the generator, lint and inventory share tests)

- [x] 1.1 `gen.py`: add the `MODEL_ALIASES` and `AGENT_TYPES` constants; delete `AGENT_MAP`,
  `_agent_map` and `CATALOGUE`; `render()` returns two values; update `write`, `gate_errors`,
  `_version_errors` and `__main__.py`'s docstring (design.md#d-1, #d-2). Spec: *Agent vocabulary is
  checked*, *Generation traces to a single source*, *Single version source*.
- [x] 1.2 `lint.py`: `_agent_modes` and `agent_model_matrix` read the constants; drop the `.opencode`
  skip dir; drop `opencode_status` and `opencode_install` from `_DEP_REQUIRED` and their status-keyword
  check (design.md#d-1). Remove or neutralise every other opencode mention in the file, because the
  P3 allow-list hides them: the comments and docstrings at lines 30, 66, 384, 669, 1369, 1585 and
  1596 (1596 goes with the activity-tools column in 2.3). Spec: *Agent vocabulary is checked*, *External dependencies are registered
  once*.
- [x] 1.3 `skill_inventory.py`: drop the opencode columns and the `external-skills-opencode` table.
  In the same task, delete the `external-skills-opencode` GENERATED block from
  `docs/environment/dual-cli/setup-opencode.md`. The file itself goes in 2.1, so stage 1 breaks
  no link. This leaves no marker for a removed table (design.md#stages, error matrix).
  `dependencies.yaml`: drop `opencode_status` and `opencode_install` from every entry. That
  removes every opencode mention except the MCP `notes` at line 97 (`` `command[]` in
  `opencode.json` mcp ``), which becomes the Claude `.mcp.json` shape. Then confirm with
  `grep -n -iE 'opencode|both CLIs' dependencies.yaml` that nothing is left. Run
  `make skill-inventory`. Spec: *External dependencies are registered once*.
- [x] 1.4 Delete `tools/skillery-opencode.mjs`, `tools/opencode-bundle-lib.mjs`,
  `tools/opencode-plugin.mjs`, `tools/opencode-agent-map.json`, `tools/opencode-catalogue.json`,
  `tools/opencode_gen/`, `.opencode-version` and `tests/opencode-bundle-installer.test.mjs`. Strip
  `package.json` to `name`, `version`, `private`, `type`, `engines`, `license`, `repository` and
  `devDependencies`, and set its description to the mods' dev manifest (DEC-7). Update
  `package-lock.json` with `npm install --package-lock-only` (design.md#stages).
- [x] 1.5 `Makefile` (drop `opencode-report` and fix the `bundles` comment); `validate.yml` (drop
  the `opencode-installer` job and the catalogue from the drift diff); `releases.yml` comment;
  `.gitignore` (drop the `.opencode/` entry); `bundles.yaml` header comment;
  `tools/bundle_gen/__init__.py` docstring; `.github/ISSUE_TEMPLATE/defect.yml` (line 22)
  (design.md#stages).
- [x] 1.6 Rewrite the tests in design.md#tests, except the rulebook, activity-tools and P3 rows,
  which belong to stage 2.
- [x] 1.7 Stage check: P1 diff empty (design.md#d-6; `@manual` scenario 1 of
  `tests/features/claude-only-distribution.feature`); `make bundles` leaves no diff;
  `make validate` green.

## 2. Stage 2 — spine, docs, skills, rule (builders by file set; P3 last)

- [ ] 2.0 Write the MODIFIED or REMOVED deltas for the eight live specs in design.md#d-4b, under
  `specs/<name>/spec.md`. Re-check the list with the D-3 pattern, and run
  `openspec validate retire-opencode-distribution --strict`.
- [ ] 2.1 Docs moves (design.md#d-5) and `docs/environment/opencode-retired.md` (what was removed,
  why, the revival release = the last tag before this change, revival is an EPIC). Fix every
  inbound link and `skill_inventory.py`'s setup-page list. Spec: *Claude install runbook*,
  *MCP setup is documented, never committed*, *opencode is retired*.
- [ ] 2.2 Bindings and development docs: `AGENTS.md` (replace *Dual-CLI distribution* and
  *Dual-CLI authoring rules* with one short *Claude Code target* section: DEC-2 habits, link to
  `opencode-retired.md`), `CLAUDE.md`, `README.md`, `docs/development/{README,creating-skills,
  agent-template,mods,governance,releasing,hook-bindings,hooks,agent-skills-spec}.md`,
  `docs/development/catalogue-architecture.{md,puml,svg}` (`.puml` and `.svg` edited together
  by hand), `docs/environment/{setup,vault-assistant,openspec-setup-guide,devops-agents,
  global-prompt,langfuse-deployment-spec,langfuse-setup,navigator,rules,sales-agent}.md`,
  `hooks.yaml` (intents and `provenance` → `distribution`) (design.md#stages). Spec:
  *Single-home authoring rule*, *Hook intent inventory*. Split 2.2 between two builders by file set if it runs long.
- [ ] 2.3 Skills sweep: delete or neutralise each opencode sentence in `vault-setup` (and delete
  `assets/permissions/opencode*.json` and `references/permissions-opencode.md`), `guardrails`
  (drop the `activity-tools.md` opencode column, its lint docstring and its test), `project-setup`
  (including `AGENTS.md.tmpl`), `rulebook` (the `rules.py` opencode routing path and its
  `test_rulebook.py` cases), `rule-steward`, `skillery-feedback`, `test-strategy`, `epic-delivery`
  (workflow json), `rule-learner` (`SKILL.md:39`, "both CLIs"), and the `mods/no-poll-loops` and
  `mods/no-shell-edits` header comments (design.md#stages; the P3 pattern of design.md#d-3 finds
  the rest). Spec: *Skill bodies are CLI-agnostic*.
- [ ] 2.4 Supersede P-0007 through `rule-learner` and `rules.py` (DEC-6); write the CHANGELOG
  *Unreleased → Removed* entry naming the revival release (DEC-3) (design.md#stages).
- [ ] 2.5 Add `lint.opencode_retired` with its allow-list and its tests (design.md#d-3), wired into
  the lint run, and delete `test_no_table_renders_for_a_retired_name` in
  `tests/test_skill_inventory.py`, which names the retired table (stage-1 review L5-3). Spec:
  *opencode is retired*.
- [ ] 2.6 Stage check: `make skill-inventory`, `make bundles`; P1 (stage-2 form, `@manual`
  scenario 2); P3 green, and the reviewed `git grep -n -iE 'opencode|dual[- ]cli|both CLIs'` of
  `lint.py` and its test file (design.md#d-3, `@manual` scenario 3);
  `make validate` and `make validate-spine` green; `openspec validate retire-opencode-distribution
  --strict` green.

## Roadmap

- [x] 0.1 · [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7 · [ ] 2.0 · [ ] 2.1
  · [ ] 2.2 · [ ] 2.3 · [ ] 2.4 · [ ] 2.5 · [ ] 2.6

## Archive notes (for `spec-stewardship`)

- Delete the emptied `openspec/specs/dual-cli-distribution/` and `openspec/specs/dual-cli-generation/`.
- Rewrite the *Purpose* of `openspec/specs/rules-first-routing/spec.md` without its opencode
  sentence: a delta cannot change a Purpose (design.md#d-4).
- The same for the *Purpose* of `external-dependency-register` (line 4, "dual-CLI compatibility
  tables") and `subagent-dispatch` (line 4, "on both CLIs"), found by task 2.0.

## Verification

P1 to P4 (proposal.md), `make validate`, `make validate-spine`, and
`openspec validate retire-opencode-distribution --strict`.
