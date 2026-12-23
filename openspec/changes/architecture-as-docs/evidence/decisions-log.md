# Decisions log

## Delivery decisions

2026-12-23 · D-21 · stage 0 merges by the shaping pull request #941 (EPIC, PLAN, baseline cold read), so the plan is on `develop` before stage 1 · undo: revert the merge commit
2026-12-23 · D-22 · one lead session runs the stages back to back, over `epic-delivery`'s one session per stage (P-0015, the owner's instruction) · undo: end the session at any stage merge and resume from `handover.md`
2026-12-23 · D-23 · one task per builder brief, no small-task bundles (P-0011 over `epic-delivery`'s bundle) · undo: bundle the `small` tasks
2026-12-23 · D-24 · merge policy `local-gates`, `partial` (P-0009): `gh pr merge --admin` without waiting for CI, which overrides the older rule "merge only on green CI" (#415) · undo: say `merge-on: ci`

2026-12-23 · D-25 · **owner's answer** (amends D-2): a split of a long list sentence may also repeat the words before the list, plus the few words needed to keep the rule the same (a count, a missing `SHALL`); each case is a `reworded` row with both texts, read by the owner in stage 1's pull request
2026-12-23 · D-26 · the stage 1 shortening tasks are committed as batches, not one commit per task, because parallel builders share one table · undo: none needed

## Shaping and planning

2026-12-23 · DEC-1 · re-shaped: from "Markdown on today's MkDocs site, no record tables, no Antora" to "5.x architecture records in `architecture/`, published by Antora" · the owner asked that skillery follow its own 5.x setup and architecture specs (`inputs/seeds/owner-request-2026-12-23-upgrade.md`; `inputs/qa.md`, round 2)
2026-12-23 · EPIC · merged with the owner's upgrade request: appetite LARGE to VERY LARGE; DEC-9 to DEC-16 added; DEC-6 reworded for the Antora layout; withdrawn: the no-gos "No Antora, no architecture record tables" and "No changes to skill content beyond links", and the rabbit-hole "the White files stay as they are" · `inputs/qa.md`, rounds 2 and 3
2026-12-23 · DEC-9 · one EPIC at a size the method splits · owner decision, `inputs/qa.md`, round 2
2026-12-23 · EPIC · corrected after the plan attack, no decision changed: the Modified Capabilities list now names the specs that state what changes (`distribution`, `ai-domain-model`, `catalogue-governance`, `sales-method-ownership`); the command-name success row counts what the lint rule reports (23 files, measured) in place of "about 40"
2026-12-23 · EPIC · corrected after gate run 1, no decision changed: the Success measure's page row counts 99 pages outside `docs/rules/` and `usage-reports/` (103 had included four usage reports that stay Markdown)
2026-12-23 · PLAN · revised after four planning spikes (`evidence/planning-spikes.md`), no decision changed: `openspec update` 2.4.2 changes no tracked file and creates `.agents/` (task 2.1 ignores it); Antora fails on a broken page link and passes a broken anchor, so the anchor check moves to the lint (task 5.15, the `documentation-site` delta, one scenario), open to the owner to drop instead; `version: ~` is written unquoted (task 5.1); both site layouts are recorded (task 5.12 no longer records them); every changed symbol is used only in its own file and its tests
2026-12-23 · PLAN · revised after three more spikes by subagents (spikes 5 to 7): D-2 re-decided by the owner, a sentence over 500 characters on its own (23 in 16 specs) is split at a clause boundary and logged as `reworded`, and `SHALL` sentences never move into scenarios; the owner keeps the anchor check in the lint; Antora refuses a linked worktree, so `build-docs` builds a temporary copy and the release job a clone (D-9, 5.10, 5.12); `kramdoc` runs in a container with a step before and after it, rehearsed on all 99 pages (D-11, 5.2); new task 5.0; 1.31 runs before 1.30
2026-12-23 · closing round · answered: D-1 and D-20 (living specs edited in place) accepted; `kramdoc` chosen for the one-off conversion; RISK-1 to RISK-8 accepted with their mitigations; each stage merges to `develop` by its own pull request
2026-12-23 · PLAN · attacked by `plan-attacker`: 16 counterexamples, each folded into `design.md` (D-2, D-4, D-6 to D-10, D-13, D-18 to D-20, the invariants and the error matrix) and `tasks.md` (tasks split to three files; the use case form of `use-case-requirements` with `catalogue.yaml`; CI wiring; `.adoc` lint coverage)
