# Seeds: phase-opponents

**Secondary input, never groomed.** The EPIC (`../proposal.md`) supersedes this file. The seeds are
referenced in place, not copied: each is committed and either archived or in a live change.

## The candidates merged or closed (`openspec/roadmap.yaml`, initiative `token-economy-next`, 2026-12-16)

| Id | Appetite | Summary (verbatim) | Fate |
|---|---|---|---|
| `release-opponents` | SMALL | An opponent for each release-workflow phase (SK-5); named by `workflow-contract` DEC-16. | merged (DEC-1) |
| `docs-opponents` | SMALL | An opponent for the documentation phases other than the cold read (SK-5); `workflow-contract` DEC-16. | merged (DEC-1) |
| `devops-opponents` | SMALL | An opponent for each devops-workflow phase (SK-5); `workflow-contract` DEC-16. | merged (DEC-1) |
| `design-opponents` | MEDIUM | An attack on each ADR; an agent opponent before the domain expert. | merged (DEC-1) |
| `commercial-opponents` | LARGE | Opponents for estimation, Meaningfy's side of proposals, contract reads per party; sales and contract gates. | deferred (DEC-9) |
| `decision-package-method` | MEDIUM | A consulting workflow with lead and opponent. | deferred (DEC-9) |
| `review-profiles` | LARGE | A `## Review profile` in every producing practice, and its check (R2, SK-5). | stays separate, not a prerequisite (DEC-10) |

## Sources read

| Source | What it gave |
|---|---|
| `openspec/changes/workflow-contract/proposal.md` | DEC-5 (opponent `{role}`, `{human}`, `{none_yet}`), DEC-13, DEC-16, Rabbit-holes, No-gos |
| `openspec/changes/workflow-contract/design.md` D-5, D-6 | `none_yet` resolves to a change folder or a roadmap id; the migration rules |
| `openspec/changes/workflow-contract/tasks.md` 3.1 to 3.9, 4.1, OQ-6 | the per-phase opponent lists and the 23 placeholders |
| `openspec/changes/workflow-contract/inputs/qa.md` (finding 10, devops question) | why `none_yet` ids were minted; `{role: watch}` rejected for `check` |
| `openspec/changes/workflow-contract/handover.md` | stage 2 next; RISK-6 (`devops-opponents` before task 4.1) |
| `openspec/changes/workflow-contract/specs/workflow-definitions/spec.md` | the phase contract requirements this delta builds on |
| `../../archive/2026-12-15-economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md` | R2; "Opponent" in *Agents*; *What each type adds* (methodology vs practice rows) |
| `../../archive/2026-12-15-economy-rules/inputs/seeds/audit-findings-2026-12-14.md` | F-2, F-3, F-6; *Opponent coverage (R2) by activity*; change list group 4 |
| `../../archive/2026-12-15-economy-rules/inputs/reaudit-2026-12-15.md` | items 3.1, 3.3, 4.2-4.5 OPEN |
| `../../archive/2026-12-15-economy-rules/inputs/qa.md`, `cross-cutting-decisions.md`, `slicing-qa.md` | X-ids; profiles may name several roles ("adding roles is `commercial-opponents`' scope") |
| `skills/guardrails/assets/requirements.yaml` | R2 and SK-5 statements |
| `skills/guardrails/assets/role-inventory.json` | the roles and their agents and tools |
| `skills/guardrails/references/adversarial-reader.md` | §1 (four kinds leave the company), §2, §3 (the brief) |
| `openspec/specs/subagent-dispatch/spec.md` | *The reader runs on what leaves the company*, its changelog scenario |
| `agents/adversarial-reader.md`, `agents/infra-reviewer.md`, `agents/plan-attacker.md` (description) | the reusable opponents and their inputs |
| `docs/development/governance.md` rule 2; `docs/development/agent-template.md` *Workers*, *Tests*, *Candidate roles* | the no-go on per-phase agents |
| the five workflow files (`release`, `documentation`, `devops`, `architecting`, `modelling`) | phase ids, criteria, gates |
| `skills/meaningfy-release/SKILL.md` (step 4, four-eyes), `skills/technical-writing/SKILL.md` (*The cold reader*) | existing human and reader checks |
| `openspec/changes/commercial-portfolio/proposal.md` DEC-14, DEC-15 | the deferral and the pricing basis |
| `CHANGELOG.md` 4.1.0; `openspec/roadmap.yaml` issues `changelog-session-highlight`, `navigator-doc-stage-merge`; commit 201ac9a5 | the recorded failures FC-2 and FC-3 |
