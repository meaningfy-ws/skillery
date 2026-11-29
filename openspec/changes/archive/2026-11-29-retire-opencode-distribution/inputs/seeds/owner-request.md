<!-- Secondary input: the owner's seed, verbatim. Never deleted or groomed. -->

# Seed: retire the opencode dimension (2026-11-29)

> I think the opencli dimension is a burden to this repo, can you investigate how can we exclude
> open cli burden, we keep compatibility to maximum, but we do not explicitly bottoms for dual
> system. Let's retire this until future notice.
>
> Shape a new epic to do that. Why because we want skills development to be lighter and faster.

Context: rule P-0007 (2026-11-22, from skillery-performance-improvement DEC-10) already dropped
opencode *parity*, but kept every opencode gate in `make validate`. This seed retires the gates too.

## Intake survey (2026-11-29, branch feat/390-epic-delivery-test-gates at 7f5ee28)

129 tracked files mention opencode outside `openspec/changes/archive/`.

- Code: `tools/skillery-opencode.mjs`, `tools/opencode-bundle-lib.mjs`, `tools/opencode-plugin.mjs`,
  `tools/opencode-agent-map.json`, `tools/opencode-catalogue.json` (generated), empty
  `tools/opencode_gen/`, `.opencode-version`, `package.json` (bin, files, script, engines).
- Tests: `tests/opencode-bundle-installer.test.mjs` (538 lines, node); opencode cases in
  `tests/test_repo_lint_negative.py`, `tests/test_skill_inventory.py`, `tests/test_bundle_gen.py`,
  `tests/test_external_skills_adversarial.py`, `tests/test_rulebook.py`.
- CI: `opencode-installer` job and the catalogue in the drift `git diff` of `validate.yml`.
- Generation and lint: `tools/bundle_gen/gen.py` (catalogue, agent map), `tools/repo_lint/lint.py`
  (`opencode_status`/`opencode_install` required in `dependencies.yaml`, agent `type` checked against
  `agentModes` of the agent map, `.opencode` skip dir), `tools/skill_inventory.py` (three opencode
  tables), `Makefile` (`opencode-report`), `hooks.yaml` (dual-CLI intents).
- Specs: `openspec/specs/dual-cli-distribution` (16 requirements), `openspec/specs/dual-cli-generation`
  (11); mentions in `rules-first-routing`.
- Docs: `docs/environment/dual-cli/` (9 pages), `docs/development/{README,creating-skills,
  agent-template,mods,governance,releasing,hook-bindings}.md`, `docs/environment/{setup,vault-assistant}.md`,
  `README.md`, `AGENTS.md`, `CLAUDE.md`.
- Skills: `vault-setup` (opencode permission assets and references), and passing mentions in
  `guardrails`, `project-setup` (AGENTS.md template), `rulebook`, `rule-steward`, `skillery-feedback`,
  `test-strategy`, `epic-delivery` (workflow json).
- External deps: `dependencies.yaml` carries `opencode_status` and `opencode_install` per entry.
