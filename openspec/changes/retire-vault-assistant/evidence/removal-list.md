# Removal list: the seed of `remove-vault-assistant`

Base commit: `6aaccc6a` on `feature/retire-vault-assistant`, 2026-12-29 (tasks 3.1 to 3.4 in).
The dry run of `design.md` D-7 deleted the nine `skills/vault-*` folders and the entry
`vault-assistant` of `bundles.yaml` on a scratch branch that was never pushed and is deleted.

Result: `make bundles` and `make skill-inventory` passed. `make -k validate` failed in two targets,
`lint` (37 problems, 28 distinct lines) and `test` (5 failed, 7864 passed, no collection error). `check-own-code`, `mods`,
`build-docs`, `check-records` and `check-specs` passed. They do not see the places marked `survey`:
a link to a skill file on GitHub, a leftover page or a leftover spec fails no check.

## Places

| Place | What fails or is left | Found by |
|---|---|---|
| `architecture/use-cases/vault-work/catalogue.yaml` | `served_by` names all nine skills | `lint`: `use_case_catalogue`, "is not in skills/", 9 lines |
| `architecture/use-cases/planning-across-horizons/catalogue.yaml` | `served_by` names `vault-daily`, `vault-planning` | `lint`: `use_case_catalogue`, 2 lines |
| `architecture/use-cases/quick-companion-on-the-go/catalogue.yaml` | `served_by` names `vault-capture` | `lint`: `use_case_catalogue`, 1 line |
| `skills/skill-orchestration/references/vault-assistant.md` | the file is named after a bundle that is gone, and its three rows name the nine skills; its pointer line in `skills/skill-orchestration/SKILL.md` goes or changes with it (DEC-5) | `lint`: `orchestration_coverage`, "is not a bundle", 1 line; "is not a skill or agent", 9 lines |
| `tests/trigger_probes.yaml` | the probes that expect `vault-capture`, `vault-conventions`, `vault-planning`, `vault-project`, `vault-resume`; the survey counts 21 lines for the nine skills | `lint`: `probe_coverage`, "probe expects unknown skill", 14 lines, 5 distinct |
| `skills/guardrails/assets/role-inventory.json` | `bundles` lists `vault-assistant` | `lint`: `role_inventory`, "differs from bundles.yaml", 1 line; `test`: `tests/test_repo_lint_budget.py::test_the_real_catalogue_holds_to_the_real_inventory` |
| `tests/test_repo_lint.py::test_cli_returns_zero` | the lint of the repository returns 1; it passes when the lint lines above are gone | `test`: "assert 1 == 0" |
| `tests/test_repo_lint_negative.py::test_real_hidden_set_is_the_six_procedures` | the expected set names `vault-setup`, `vault-daily`, `vault-promote`, `vault-tidy` | `test`: "Extra items in the right set" |
| `tests/test_rulebook.py::test_templates_carry_the_required_properties[playbook]` | reads `skills/vault-conventions/references/kinds.md` and, after it, `skills/vault-setup/assets/templates/<kind>.md`, a comparison that goes; see fact 4 | `test`: `FileNotFoundError` |
| `tests/test_rulebook.py::test_templates_carry_the_required_properties[rule]` | the same | `test`: `FileNotFoundError` |
| `skills/test-strategy/references/generic-writing.md` | five rows of checks owned by vault skills (CHK-99, 100, 106, 107, 144) | `survey` |
| `skills/test-strategy/references/inventory.md` | the same five checks, each with a path under `skills/vault-*` | `survey` |
| `skills/rule-learner/references/recognition-cues.md` | names `vault-capture` | `design.md` D-3 |
| `skills/rule-steward/references/schedule.md` | cites a folder convention of `vault-conventions` | `design.md` D-3 |
| `README.md` | the bundle's row (the generator removes it); by hand: "a workflow bundle such as `vault-assistant`", the deprecation in the bullet *Vault keepers*, and the counts of skills and bundles in *What's inside* (line 39) and in the tree (line 257), which no check reads | `survey`; `design.md` D-4; the review of stage 3 |
| `docs/modules/ROOT/pages/bundles/vault-assistant/index.adoc`, `vault-assistant.adoc` | both pages stay after the generators; the section on the move becomes the migration note, in the past tense (DEC-6) | `survey`; `design.md` D-4 |
| `docs/modules/ROOT/nav.adoc`, `pages/index.adoc`, `pages/bundles/index.adoc` | the navigation, the bundle list and its diagram; the generators change all three, so read what is left by hand | `survey` |
| `docs/modules/ROOT/pages/environment/setup.adoc` | four mentions: the morning note, the install table, its count of skills, its prerequisites | `survey` |
| `docs/modules/ROOT/pages/development/index.adoc`, `workflows.adoc`, `use-case-gap-map.adoc` | the bundle's page in a table; "(`vault-assistant`), unrelated to these workflow files"; three rows of vault skills, and the row of `add-vault-local-config` | `survey`; `design.md` D-5 |
| `docs/modules/ROOT/pages/bundles/glossary.adoc` | two links into `skills/vault-conventions/SKILL.md` | `survey` |
| `docs/modules/ROOT/pages/bundles/meaningfy-core/rules.adoc` | `vault-planning review week`, `vault-setup`, a link to the bundle's page and one into `vault-conventions` | `survey` |
| `docs/modules/ROOT/pages/bundles/meaningfy-sales/sales-agent.adoc` | the link to the bundle's page; the rest goes with the move of sales | `survey` |
| `docs/modules/ROOT/pages/use-cases/index.adoc` | three rows "the `vault-…` skill of `vault-assistant`" | `survey` |
| `.github/workflows/plugin-eval.yml` | the bundle among six options | `survey` |
| `.github/ISSUE_TEMPLATE/request.yml` | the bundle among the options of "which bundle" | `survey` |
| `architecture/use-cases/vault-work`, `planning-across-horizons`, `quick-companion-on-the-go`, `secretary`, `life-coach-and-personal-growth` | the use cases the nine skills realise: first decide what becomes of them. `vault-work` also names `add-vault-local-config`, which left the roadmap, in `catalogue.yaml` and four lines of `spec.md`. The row UC-W1 of `architecture/modules/architecture/examples/use-cases.csv` follows that decision | `survey`; `design.md` D-5; the review of stage 3 |
| `openspec/specs/vault-conventions`, `vault-curation`, `vault-daily`, `vault-planning`, `vault-project-lifecycle`, `vault-setup`, `vault-work` | the seven specs of the bundle; `vault-work` also names `add-vault-local-config` | `survey`; `design.md` D-5 |
| `openspec/specs/planning-across-horizons`, `quick-companion-on-the-go`, `secretary`, `life-coach-and-personal-growth` | the use-case specs | `survey` |
| `openspec/specs/distribution`, `catalogue-governance`, `user-documentation`, `skill-listing-budget` | requirements and scenarios that name the bundle or a vault skill: a spec delta | `survey` |
| ADR-0036, ADR-0037 | their status; ADR-0036 names `vault-daily` | `survey` |
| `architecture/modules/architecture/examples/components.csv` | row C-8, the bundle as a component | `survey` |
| `bundles.yaml`, `.claude-plugin/marketplace.json` | the bundle's entry; the second follows by the generator | `survey` |
| `dependencies.yaml` | `obsidian-skills`, "used by every `vault-*` skill"; the pin of `vaultsmith` rises to the release the removal follows (DEC-3), and its install commands and the five fallback sentences, with the paragraph before them in `meaningfy-voice` and `skill-orchestration` on the skills that only the person can start (D-24), are checked against that release (RISK-1, RISK-7) | `survey`; `proposal.md` DEC-3 |
| `tests/ownership.yaml`, `tests/features/skill-listing.feature` | an owner `vault-conventions`; two scenarios traced to the spec `vault-planning` | `survey` |
| `tools/skill_inventory.py` | one sentence of a generated text names the bundle | `survey` |

Not in the list, by the survey: the sales skills, which name `vault-conventions` without a fallback
(RISK-5, issue 833), and recorded data, which is never edited.

## Facts for the removal

From `inputs/vaultsmith-facts.md`, with its numbers.

| # | Fact | What the removal does |
|---|---|---|
| 1 | The table check is no longer in `vault-conventions` in vaultsmith. It is rule `VS-TABLE-001` of the command `vault check`, advisory only; it covers the separator row and uneven columns, not blank lines or escaped pipes. `sales-operations` and CHK-107 of `test-strategy` refer to the old place. | CHK-107; `sales-operations` goes with the move of sales |
| 4 | The note kinds `rule` and `playbook` belong to each vault's own model. `test_templates_carry_the_required_properties` stays in skillery for good and compares the templates of `rulebook` with a fixed list of property names. The list on 2026-12-29: `rule`: id, type, strength, status, scope, when, do, because, source, added, kind, private; `playbook`: activity, kind, private. The vaultsmith lead says when it changes. | changes the other side of the test to the list |
| 5 | What skillery may cite of vaultsmith: the command `vault check`, its rule ids `VS-…`, the schema `vaultsmith_base` 1.0.0, and the pages `user-guide/checking-a-vault.adoc` and `operate/extending-the-schema.adoc`. Which of these release 0.1.0 already has is not known: nothing may state that they work in 0.1.0. | the second half of issue 831 |
