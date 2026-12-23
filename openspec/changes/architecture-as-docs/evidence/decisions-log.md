# Decisions log

## Shaping and planning

2026-12-23 · DEC-1 · re-shaped: from "Markdown on today's MkDocs site, no record tables, no Antora" to "5.x architecture records in `architecture/`, published by Antora" · the owner asked that skillery follow its own 5.x setup and architecture specs (`inputs/seeds/owner-request-2026-12-23-upgrade.md`; `inputs/qa.md`, round 2)
2026-12-23 · EPIC · merged with the owner's upgrade request: appetite LARGE to VERY LARGE; DEC-9 to DEC-16 added; DEC-6 reworded for the Antora layout; withdrawn: the no-gos "No Antora, no architecture record tables" and "No changes to skill content beyond links", and the rabbit-hole "the White files stay as they are" · `inputs/qa.md`, rounds 2 and 3
2026-12-23 · DEC-9 · one EPIC at a size the method splits · owner decision, `inputs/qa.md`, round 2
2026-12-23 · EPIC · corrected after the plan attack, no decision changed: the Modified Capabilities list now names the specs that state what changes (`distribution`, `ai-domain-model`, `catalogue-governance`, `sales-method-ownership`); the command-name success row counts what the lint rule reports (23 files, measured) in place of "about 40"
2026-12-23 · EPIC · corrected after gate run 1, no decision changed: the Success measure's page row counts 99 pages outside `docs/rules/` and `usage-reports/` (103 had included four usage reports that stay Markdown)
2026-12-23 · closing round · answered: D-1 and D-20 (living specs edited in place) accepted; `kramdoc` chosen for the one-off conversion; RISK-1 to RISK-8 accepted with their mitigations; each stage merges to `develop` by its own pull request
2026-12-23 · PLAN · attacked by `plan-attacker`: 16 counterexamples, each folded into `design.md` (D-2, D-4, D-6 to D-10, D-13, D-18 to D-20, the invariants and the error matrix) and `tasks.md` (tasks split to three files; the use case form of `use-case-requirements` with `catalogue.yaml`; CI wiring; `.adoc` lint coverage)
