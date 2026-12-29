# Survey: where develop names a vault skill or the bundle

Secondary input. Read on develop at `6784e568` (after 5.5.2) on 2026-12-29, by a search for the nine
skill names, `vault-assistant` and `vaultsmith`. Left out of the search: the nine `skills/vault-*`
folders, `bundles/` (generated) and `openspec/changes/archive/` (history, 140 files, never edited).

`vaultsmith` is named nowhere on develop outside the archive: `dependencies.yaml` has no entry.

The column **When** applies the rule of DEC-2: **now** is this EPIC, **removal** is
`remove-vault-assistant`, **sales** goes with the move of the sales plugin (issue 833), **never** is
left as it is.

## Skills of other bundles (issues 831, 832, 833)

| File | What it says | When |
|---|---|---|
| `skills/rulebook/SKILL.md` | Related: "when the vault-assistant bundle is installed", `vault-conventions`, `vault-setup` | now |
| `skills/rule-learner/SKILL.md` | Related: the same condition, `vault-capture`, `vault-conventions` | now |
| `skills/rule-learner/references/recognition-cues.md` | names `vault-capture` | now, covered by its skill's sentence |
| `skills/rule-steward/SKILL.md` | the Promote row "needs the vault-assistant bundle"; Related: the same condition, `vault-planning`, `vault-conventions` | now |
| `skills/rule-steward/references/schedule.md` | a folder convention of `vault-conventions` | now, covered by its skill's sentence |
| `skills/meaningfy-voice/SKILL.md` | Related: `vault-daily` | now |
| `skills/skill-orchestration/SKILL.md` | a pointer to `references/vault-assistant.md` "the rows for that bundle" | now |
| `skills/skill-orchestration/references/vault-assistant.md` | "Rows for vault-assistant": three rows, nine skills | now |
| `skills/epic-planning/SKILL.md` | "a team's `work-shape` note (`vault-conventions`)" | now |
| `skills/test-strategy/references/generic-writing.md` | five rows of checks owned by vault skills (CHK-99, 100, 106, 107, 144) | removal: the checks are here while the skills are |
| `skills/test-strategy/references/inventory.md` | the same five checks, each with a path under `skills/vault-*` | removal |
| `skills/guardrails/assets/role-inventory.json` | the bundle in the list of bundles | removal |
| `skills/sales-operations/SKILL.md`, `references/run-types.md` | the table check and memory etiquette of `vault-conventions` | sales |
| `skills/sales-pipeline-custody/references/write-rules.md` | recall only, "as `vault-conventions` sets" | sales |
| `skills/sales-qualification/references/research-checklist.md` | recall only (`vault-conventions`) | sales |

Issue 831 names 11 files. Two of them wait for the removal (the two `test-strategy` references) and
one is a list of bundles (`role-inventory.json`). Issue 830 names `test-strategy` in `used_by`; it
names a vault skill only as the owner of a check, so it is left out of `used_by` (DEC-3).

## The places the issues do not name (the assessment on issue 688)

| Place | What it says | When |
|---|---|---|
| `README.md` | the bundle's row with the nine skills; "a workflow bundle such as `vault-assistant`" | now: one line that the bundle is leaving; removal: the row |
| `docs/.../bundles/vault-assistant/index.adoc`, `vault-assistant.adoc` | the bundle's two pages | now: a hand-written section on the move; removal: the pages |
| `docs/.../nav.adoc`, `pages/index.adoc`, `bundles/index.adoc` | navigation, the bundle list and its diagram | removal |
| `docs/.../environment/setup.adoc` | four mentions: the morning note, the bundle in the install table, its count of skills, its prerequisites | removal |
| `docs/.../development/external-dependencies.adoc` | generated from `dependencies.yaml` | now, by the generator |
| `docs/.../development/index.adoc`, `workflows.adoc`, `use-case-gap-map.adoc` | the bundle's page in a table; "(`vault-assistant`), unrelated to these workflow files"; three rows of vault skills | removal |
| `docs/.../bundles/glossary.adoc` | two links into `skills/vault-conventions/SKILL.md` | removal: the links break only then |
| `docs/.../bundles/meaningfy-core/rules.adoc` | `vault-planning review week`, `vault-setup`, a link to the bundle's page and one into `vault-conventions` | removal, for the same reason |
| `docs/.../bundles/meaningfy-sales/sales-agent.adoc` | a link to the bundle's page; the scheduler pattern of `vault-setup` | removal for the link, since the page it points to goes; the rest is sales |
| `docs/.../use-cases/index.adoc` | three rows "the `vault-…` skill of `vault-assistant`" | removal |
| `docs/.../environment/opencode-retired.adoc` | a past fact about `vault-setup` | never |
| `.github/workflows/plugin-eval.yml` | the bundle among six options | removal |
| `.github/ISSUE_TEMPLATE/request.yml` | the bundle among the options of "which bundle" | removal |
| `architecture/use-cases/vault-work`, `planning-across-horizons`, `quick-companion-on-the-go`, `secretary`, `life-coach-and-personal-growth` (`spec.md`, `catalogue.yaml`) | the use cases the nine skills realise | removal, which first decides what becomes of these use cases |
| `openspec/specs/vault-conventions`, `vault-curation`, `vault-daily`, `vault-planning`, `vault-project-lifecycle`, `vault-setup`, `vault-work` | the seven specs of the bundle | removal |
| `openspec/specs/planning-across-horizons`, `quick-companion-on-the-go`, `secretary`, `life-coach-and-personal-growth` | the use-case specs | removal |
| `openspec/specs/distribution`, `catalogue-governance`, `user-documentation`, `skill-listing-budget` | requirements and scenarios that name the bundle or a vault skill | removal, by spec delta |
| ADR-0036 (the vault carries the person), ADR-0037 (company memory read-only) | both come from the change `2026-09-15-add-vault-assistant`; ADR-0036 names `vault-daily` | removal: their status changes when the skills leave |
| `architecture/.../examples/components.csv` | row C-8, the bundle as a component | removal |
| `architecture/.../catalogue-map.adoc`, `docs/development/roadmap.html` | generated | by their generators, in both EPICs |
| `openspec/roadmap.yaml` | two deferred rows, `add-vault-local-config` and `vault-lifecycle-method`, and the note of 2026-12-17 | now (DEC-7) |
| `bundles.yaml`, `.claude-plugin/marketplace.json` | the bundle's entry | now: the description says it is leaving; removal: the entry |
| `dependencies.yaml` | `obsidian-skills`, "used by every `vault-*` skill" | removal |
| `tests/trigger_probes.yaml` | 21 lines: the probes of the nine skills | removal |
| `tests/ownership.yaml`, `tests/features/skill-listing.feature` | an owner `vault-conventions`; two scenarios traced to the spec `vault-planning` | removal |
| `tests/test_rulebook.py` | three tests read the bundle from `bundles.yaml` or the README; one compares the templates of `rulebook` with `skills/vault-conventions/references/kinds.md` and the templates of `vault-setup` | now where the test keeps what it proves without the bundle; removal for the comparison, which loses its other side |
| `tests/test_repo_lint_negative.py` | four vault skills in a list of names | removal |
| `tools/skill_inventory.py` | one sentence of a generated text naming the bundle | removal |
| `tests/scenarios/.../epic-portfolio-review/.../history.json`, `docs/development/usage-reports/inventory-lps-desktop-2026-11.md` | recorded data | never |
| `CHANGELOG.md` | 18 past mentions | never; each EPIC adds its own line |

## Two facts that bear on the wait

- The nine skills here differ from those of tag `v4.1.3`, from which issue 688 says they were copied:
  13 lines added and 22 removed over the nine `SKILL.md` files, in the facets and in two descriptions.
- The marketplace is `meaningfy-skillery`; one release is pinned with `#vX.Y.Z` (`README.md`); a
  bundle is uninstalled with `claude plugin uninstall <bundle>@meaningfy-skillery` (`setup.adoc`).
