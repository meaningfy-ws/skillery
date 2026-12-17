# Seeds: epic-portfolio-review

**Secondary input, never groomed.** The EPIC (`../proposal.md`) supersedes this file. Seeds are
referenced in place, not copied.

## The seed and failure case

| Source | What it gave |
|---|---|
| [`session-2026-12-16.md`](session-2026-12-16.md) | The owner's requests, the 14-step trace, clusters A to E, the ten stale claims, the overlap taxonomy, the lessons and the sketched skill (input, not decision) |
| Commit `f6274ee9` (`develop`, 2026-12-16) | The state of `openspec/` before the review's corrections: every stale claim of the seed is present in it, so it is the source of the frozen fixture (DEC-9) |

## Sources read while shaping

| Source | What it gave |
|---|---|
| `AGENTS.md`, `docs/development/README.md` | Change path (new skill = EPIC), failure-first, proportionate tests, Definition of Done |
| `docs/development/governance.md` | Placement rule 2: an agent is kept only as a named worker, runtime type or pin (DEC-3) |
| `docs/development/creating-skills.md` § *Activity skills* | One activity skill hosts one workflow; the three edits a workflow takes (DEC-2) |
| `docs/development/agent-template.md` § *Workers*, `docs/development/workflows.md` § *Workflow files* | Each workflow has exactly one lead whose primary skill is the host (DEC-2, DEC-3) |
| `tools/repo_lint/lint.py` `workflow_lead` | The check behind that rule: a workflow hosted by a skill no lead has as primary skill fails |
| `openspec/specs/skill-types/spec.md` | A methodology without a workflow file is allowed (`rulebook`, `rule-steward`, `session-retrospective`) (DEC-2) |
| `openspec/specs/agent-contract/spec.md` | A lead's `Goal` names phase ids of its primary skill's workflow (DEC-3) |
| `facets.yaml` | The four skill types; methodology = "when, in what order, with which goal and opponent" |
| `agents/epic-planner.md` | Two session kinds; refuses handing the shaping to another agent and being a subagent (DEC-3, DEC-4) |
| `skills/epic-planning/SKILL.md` (16.8 KB) | The initiative shaping session; fresh session per EPIC from the hand-over note; near its size cap (DEC-1) |
| `skills/spec-stewardship/SKILL.md` | Owns archive, delta merge, grooming `specs/`, *The roadmap*; no capability spec of its own (DEC-1) |
| `skills/epic-planning/assets/workflows/epic-shaping.workflow.json` | Phases `explore`, `variants`, `decide`, `propose`, `design`, `revise`; migrated by `workflow-contract` task 3.1 (DEC-2) |
| `openspec/changes/workflow-contract/` | Schema defined (stage 1 delivered); phase fields and migrations in stages 2 and 3, open (DEC-2, DEC-14) |
| `tools/roadmap/derive.py`, `pyproject.toml` | `skillery_roadmap` is installable; `position()` is the one owner of the position rule (DEC-7) |
| `openspec/roadmap.yaml` | Groups (`tickets`, `deferred-epics`), initiatives, `starts_after` (DEC-6, DEC-14) |
| `tests/scenarios/README.md` | The scenario layout; runs need the owner's dated approval row (DEC-10) |
| `git log` of `8179cb04`, `201ac9a5`, `6c68f77a`, `1ed56ff5` | The commit evidence for PF-2 and PF-6 and the out-of-scope process breach |
